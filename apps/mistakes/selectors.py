"""Read assembly for the mistakes notebook page and ``GET /api/v1/mistakes/``.

Active/resolved querysets are built (and filtered) *before* slicing: a sliced
queryset cannot be filtered. Unknown ``status`` values are ignored.
"""
from django.db.models import Count, Q

from . import services
from .models import ErrorStatus

_ACTIVE_STATUSES = frozenset(
    {ErrorStatus.OPEN, ErrorStatus.PRACTICING, ErrorStatus.AWAITING_DELAYED_CHECK}
)
_CLOSED_STATUSES = (ErrorStatus.RESOLVED, ErrorStatus.ARCHIVED, ErrorStatus.IGNORED)


def mistakes_data(user, status=None):
    if status not in frozenset(ErrorStatus.values):
        status = None

    active_all = services.active_errors(user)
    counts = active_all.aggregate(
        open=Count("id", filter=Q(status=ErrorStatus.OPEN)),
        practicing=Count("id", filter=Q(status=ErrorStatus.PRACTICING)),
        awaiting=Count("id", filter=Q(status=ErrorStatus.AWAITING_DELAYED_CHECK)),
    )
    active = list(active_all.select_related("attempt__presentation").order_by("status", "-last_seen_at"))
    for error in active:
        answer = error.user_answer or {}
        if not answer.get("value") and answer.get("type") == "option" and error.attempt_id:
            rendered = error.attempt.presentation.rendered or {}
            for item in rendered.get("items", []):
                if str(item.get("option_id")) == str(answer.get("option_id")):
                    error.display_answer = item.get("de") or item.get("fa") or item.get("meaning_fa") or ""
                    break
            else:
                error.display_answer = ""
        else:
            error.display_answer = answer.get("value", "")
    resolved_qs = services.ErrorInstance.objects.filter(
        user=user, status__in=_CLOSED_STATUSES
    ).order_by("-resolved_at", "-updated_at")
    if status in _CLOSED_STATUSES:
        active = []
        resolved_qs = resolved_qs.filter(status=status)
    elif status in _ACTIVE_STATUSES:
        active = [e for e in active if e.status == status]
        resolved_qs = resolved_qs.none()
    return {
        "active": active,
        "resolved": resolved_qs[:20],
        "status": status or "",
        "counts": {
            "open": counts["open"],
            "practicing": counts["practicing"],
            "awaiting": counts["awaiting"],
            "resolved": services.ErrorInstance.objects.filter(user=user, status=ErrorStatus.RESOLVED).count(),
        },
    }
