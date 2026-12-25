"""Read assembly for the review queue page and ``GET /api/v1/reviews/``.

No writes and no GET side effects. Items keep the ``card`` object for the
page template; serializers must drop it (and it never carries answer keys).
"""
from django.db.models import Count, Q
from django.utils import timezone

from . import services
from .models import GRAMMAR_SKILLS, ReviewCard, ReviewCardState, ReviewDirection, ReviewEvent

_DIRECTIONS = frozenset(ReviewDirection.values)


def review_queue_data(user, direction=None):
    # Untrusted query param: unknown values are ignored, never an error.
    direction = direction if direction in _DIRECTIONS else None

    now = timezone.now()
    due = services.due_cards(user, now=now)
    if direction is not None:
        due = due.filter(direction=direction)
    # One row per target (directions merged), capped for a short session.
    seen = set(); cards = []
    for card in due:
        key = (card.target_type, str(card.target_id))
        if key in seen: continue
        seen.add(key); cards.append(card)
        if len(cards) >= 15: break
    details = services.review_target_details(cards)
    items = [
        {
            "card": card,
            "id": str(card.id),
            "direction": card.direction,
            "direction_label": card.get_direction_display(),
            "meaning_fa": details.get(card.id, {}).get("meaning_fa", ""),
            "base_form": details.get(card.id, {}).get("base_form", ""),
            "article": details.get(card.id, {}).get("article", ""),
            "plural_form": details.get(card.id, {}).get("plural_form", ""),
            "topic": details.get(card.id, {}).get("topic", "") or card.skill,
        }
        for card in cards
    ]
    due_now = Q(due_at__lte=now) & ~Q(state=ReviewCardState.SUSPENDED)
    counts = ReviewCard.objects.filter(user=user).exclude(skill__in=GRAMMAR_SKILLS).aggregate(
        total=Count("id", filter=due_now),
        recognition=Count("id", filter=due_now & Q(direction=ReviewDirection.RECOGNITION)),
        production=Count("id", filter=due_now & Q(direction=ReviewDirection.PRODUCTION)),
        milestones=Count("id", filter=Q(suspended_reason="delayed_check_complete")),
    )
    return {
        "items": items,
        "total_due": counts["total"],
        "session_size": min(counts["total"], 15),
        "recognition_count": counts["recognition"],
        "production_count": counts["production"],
        "direction": direction or "",
        "retention_checks": list(ReviewEvent.objects.filter(
            card__user=user, card__skill__in=["retention_7d", "retention_30d"],
        ).select_related("card").order_by("-reviewed_at")[:12]) if counts["milestones"] else [],
    }
