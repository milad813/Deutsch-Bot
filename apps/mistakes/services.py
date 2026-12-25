"""Mistakes notebook services (spec 13).

Called from ``learning.services.submit_attempt`` inside the same transaction
as the attempt: wrong/partial/revealed answers open or refresh an error,
independent correct answers feed the (versioned) resolution policy. An
immediate correct answer after an error is practice data only — it never
resolves (AC07). Resolution needs two independent successes on separate days
with at least one ≥24h after remediation started (AC08).
"""
from datetime import timedelta

from django.conf import settings
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.exercises.models import ExerciseRevision
from apps.learning.models import ResultCategory

from .models import (
    ErrorCluster,
    ErrorInstance,
    ErrorStatus,
    ErrorType,
    HelpType,
)

_POLICY = settings.MISTAKE_RESOLUTION_POLICY

_CLUSTER_TITLES_FA = {
    ErrorType.MEANING: "اشتباه در معنی واژه",
    ErrorType.ARTICLE: "اشتباه در آرتیکل (der/die/das)",
    ErrorType.SPELLING: "اشتباه املایی",
    ErrorType.WORD_ORDER: "ترتیب کلمات در جمله",
    ErrorType.MORPHOLOGY: "صرف و ساخت واژه",
    ErrorType.READING: "درک مطلب خواندن",
}


def classify_error_type(dimensions, result: str) -> str:
    """Pick the most specific failed dimension; meaning is the fallback.

    Grading emits statuses correct/wrong/missing/soft_error — wrong and
    missing both mark the dimension as the cause (spec 13: spelling and
    article stay separate from meaning and filterable)."""
    failed = {d["key"] for d in dimensions or [] if d.get("status") in {"wrong", "missing"}}
    for key in (ErrorType.SPELLING, ErrorType.ARTICLE, ErrorType.WORD_ORDER, ErrorType.MORPHOLOGY):
        if key in failed:
            return key
    if result == ResultCategory.INCORRECT and "meaning" in failed:
        return ErrorType.MEANING
    # partial correctness without a named failed dimension still has a cause
    if result == ResultCategory.INCORRECT:
        return ErrorType.MEANING
    return ErrorType.MEANING


def _help_type(help_flags: dict) -> str:
    flags = help_flags or {}
    if flags.get("revealed"):
        return HelpType.REVEAL
    if flags.get("hint") or flags.get("options_shown") or flags.get("transcript_shown"):
        return HelpType.HINT
    return HelpType.NONE


@transaction.atomic
def record_error(
    user,
    *,
    source_key: str,
    skill: str,
    now,
    attempt=None,
    session=None,
    revision: ExerciseRevision | None = None,
    target_type: str = "",
    target_id=None,
    error_type: str = ErrorType.MEANING,
    user_answer: dict | None = None,
    reference_answer: str = "",
    note_fa: str = "",
    title_fa: str = "",
    help_flags: dict | None = None,
) -> ErrorInstance:
    """Open a new error or refresh the open one for the same source.

    A fresh occurrence invalidates earlier remediation evidence (spec 12.4):
    the row reopens and the success ledger of the old attempt is kept in
    history but no longer counts toward the current policy window.
    """
    existing = ErrorInstance.objects.select_for_update().filter(
        user=user, source_key=source_key, status__in=[ErrorStatus.OPEN, ErrorStatus.PRACTICING, ErrorStatus.AWAITING_DELAYED_CHECK]
    ).first()
    cluster = ErrorCluster.objects.get_or_create(
        user=user,
        error_type=error_type,
        skill=skill,
        defaults={"title_fa": _CLUSTER_TITLES_FA.get(error_type, error_type)},
    )[0]
    if existing is not None:
        existing.status = ErrorStatus.OPEN
        existing.times_seen += 1
        existing.last_seen_at = now
        existing.help_type = _help_type(help_flags)
        existing.remediation_started_at = None
        existing.last_independent_success_at = None
        existing.independent_success_dates = []
        existing.cluster = cluster
        # the newest occurrence is the evidence the learner sees and remediates
        existing.attempt = attempt or existing.attempt
        existing.session = session or existing.session
        existing.revision = revision or existing.revision
        existing.target_type = target_type or existing.target_type
        existing.target_id = target_id or existing.target_id
        existing.error_type = error_type
        existing.user_answer = user_answer or existing.user_answer
        existing.reference_answer = reference_answer or existing.reference_answer
        existing.note_fa = note_fa or existing.note_fa
        existing.title_fa = title_fa or existing.title_fa
        existing.next_check_at = None
        existing.save(
            update_fields=[
                "status", "times_seen", "last_seen_at", "help_type",
                "remediation_started_at", "last_independent_success_at",
                "independent_success_dates", "cluster", "attempt", "session",
                "revision", "target_type", "target_id", "error_type",
                "user_answer", "reference_answer", "note_fa", "title_fa",
                "next_check_at", "updated_at",
            ]
        )
        return existing

    return ErrorInstance.objects.create(
        user=user,
        cluster=cluster,
        attempt=attempt,
        session=session,
        source_key=source_key[:260],
        revision=revision,
        target_type=target_type,
        target_id=target_id,
        skill=skill,
        error_type=error_type,
        help_type=_help_type(help_flags),
        title_fa=title_fa,
        user_answer=user_answer or {},
        reference_answer=reference_answer,
        note_fa=note_fa,
        status=ErrorStatus.OPEN,
        first_seen_at=now,
        last_seen_at=now,
        policy_version=_POLICY["version"],
    )


@transaction.atomic
def record_success(user, *, source_key: str, now) -> bool:
    """Register an independent success for the error with this source.

    Success #1 only starts remediation (practicing) — even if it comes one
    second after the error (AC07). Success #2 resolves only when the policy's
    delay and separate-day conditions hold; otherwise the error waits
    (awaiting_delayed_check). Returns True when the error got resolved.
    """
    error = (
        ErrorInstance.objects.select_for_update()
        .filter(user=user, source_key=source_key)
        .exclude(status__in=[ErrorStatus.RESOLVED, ErrorStatus.ARCHIVED, ErrorStatus.IGNORED])
        .first()
    )
    if error is None:
        return False

    local_date = timezone.localdate(now)
    dates = list(error.independent_success_dates)
    if dates and str(local_date) in dates:
        # repeats of the same target within the day never inflate the ledger
        return False

    dates.append(str(local_date))
    error.independent_success_dates = dates
    error.last_independent_success_at = now

    if error.status == ErrorStatus.OPEN or error.remediation_started_at is None:
        error.status = ErrorStatus.PRACTICING
        error.remediation_started_at = now
        error.save(
            update_fields=[
                "status", "remediation_started_at", "independent_success_dates",
                "last_independent_success_at", "updated_at",
            ]
        )
        return False

    min_successes = _POLICY["min_successes"]
    hours_ok = now - error.remediation_started_at >= timedelta(hours=_POLICY["min_hours_after_start"])
    days = set(dates)
    if len(dates) >= min_successes and hours_ok and len(days) >= min_successes:
        error.status = ErrorStatus.RESOLVED
        error.resolved_at = now
        error.save(
            update_fields=[
                "status", "resolved_at", "independent_success_dates",
                "last_independent_success_at", "updated_at",
            ]
        )
        return True

    error.status = ErrorStatus.AWAITING_DELAYED_CHECK
    error.next_check_at = now + timedelta(hours=_POLICY.get("recheck_hours", 24))
    error.save(
        update_fields=[
            "status", "independent_success_dates", "last_independent_success_at",
            "next_check_at", "updated_at",
        ]
    )
    return False


@transaction.atomic
def report_label(user, error_id, note: str = "") -> ErrorInstance | None:
    """Learner says the label is wrong; row stays, never auto-resolves (spec 13)."""
    error = ErrorInstance.objects.filter(pk=error_id, user=user).first()
    if error is None:
        return None
    error.label_reported = True
    error.label_report_note = note[:300]
    error.save(update_fields=["label_reported", "label_report_note", "updated_at"])
    return error


@transaction.atomic
def archive(user, error_id, *, ignored: bool = False) -> ErrorInstance | None:
    error = ErrorInstance.objects.filter(pk=error_id, user=user).first()
    if error is None:
        return None
    error.status = ErrorStatus.IGNORED if ignored else ErrorStatus.ARCHIVED
    error.save(update_fields=["status", "updated_at"])
    return error


def active_errors(user):
    return ErrorInstance.objects.filter(
        user=user, status__in=[ErrorStatus.OPEN, ErrorStatus.PRACTICING, ErrorStatus.AWAITING_DELAYED_CHECK]
    )


def due_count(user, *, now=None) -> int:
    from django.db.models import Q

    now = now or timezone.now()
    return active_errors(user).filter(Q(next_check_at__isnull=True) | Q(next_check_at__lte=now)).count()


def remediation_due(user, *, limit: int = 5, now=None):
    """Open errors whose remediation check is due, oldest first."""
    from django.db.models import Q

    now = now or timezone.now()
    return list(
        active_errors(user).filter(Q(next_check_at__isnull=True) | Q(next_check_at__lte=now)).order_by("last_seen_at")[:limit]
    )


@transaction.atomic
def start_remediation_session(user, *, limit: int = 5, error_id=None):
    """A remediation session re-presents authored failed items or review cards.

    Suspended/unpublished revisions are skipped, never silently degraded
    (spec 22.1). Returns (session, created); if nothing is presentable,
    (None, False) is returned — no fake session.
    """
    from apps.learning import services as learning_services
    from apps.learning.models import (
        ActivityKind,
        ActivityState,
        LearningSession,
        SessionActivity,
        SessionMode,
        SessionState,
    )

    from apps.reviews.models import ReviewCard

    # One open flow session per user — repeated clicks resume it even when
    # its original errors are no longer presentable.
    existing = learning_services.existing_open_session(user)
    if existing is not None:
        return existing, False

    errors = remediation_due(user, limit=limit)
    if error_id:
        errors = [e for e in active_errors(user).filter(pk=error_id)] or errors[:1]
    rows = []
    for error in errors:
        revision = error.revision
        if revision is not None:
            if revision.is_suspended or not revision.is_published:
                continue
            rows.append((error, revision, None, None))
            continue

        card = error.attempt.activity.card if error.attempt_id else None
        if card is None and error.target_type and error.target_id:
            direction = error.source_key.rsplit(":", 1)[-1]
            card = ReviewCard.objects.filter(
                user=user,
                target_type=error.target_type,
                target_id=error.target_id,
                direction=direction,
            ).first()
        if card is None:
            continue
        payload = learning_services.review_remediation_payload(card)
        if payload is None:
            continue
        rows.append((error, None, card, payload))
    if not rows:
        return None, False

    now = timezone.now()
    try:
        with transaction.atomic():
            session = LearningSession.objects.create(
                user=user,
                mode=SessionMode.REMEDIATION,
                state=SessionState.ACTIVE,
                time_budget_minutes=5,
                started_at=now,
                last_active_at=now,
            )
    except IntegrityError:
        existing = learning_services.existing_open_session(user)
        if existing is None:
            raise
        return existing, False
    for order, (error, revision, card, payload) in enumerate(rows):
        if revision is not None:
            SessionActivity.objects.create(
                session=session,
                order=order,
                kind=ActivityKind.EXERCISE,
                exercise=revision.exercise,
                revision=revision,
                payload={"schema_version": 1, "title_fa": error.title_fa, "remediation": True},
            )
        else:
            SessionActivity.objects.create(
                session=session,
                order=order,
                kind=ActivityKind.REVIEW_WARMUP_ITEM,
                card=card,
                payload=payload,
            )

    session.current_activity = SessionActivity.objects.get(session=session, order=0)
    session.save(update_fields=["current_activity", "updated_at"])
    return session, True
