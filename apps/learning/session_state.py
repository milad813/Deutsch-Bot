"""Session lookups, shared activity metadata and service errors."""
from apps.learning.models import ActivityKind, LearningSession, Presentation, SessionActivity, SessionMode, SessionState


class ServiceError(Exception):
    status = 400
    code = "service_error"

    def __init__(self, message_fa: str, code: str | None = None):
        super().__init__(message_fa)
        self.message_fa = message_fa
        self.code = code or self.code


class NotFoundError(ServiceError):
    status = 404
    code = "not_found"


class ConflictError(ServiceError):
    status = 409
    code = "conflict"


class InvalidError(ServiceError):
    status = 422
    code = "invalid"


def existing_open_session(user, *, lesson=None):
    """The open session to resume — lesson mode keyed per lesson, flow modes
    keyed per user. select_for_update so two starts serialize."""
    qs = LearningSession.objects.filter(
        user=user, state__in=[SessionState.ACTIVE, SessionState.PAUSED]
    )
    if lesson is not None:
        qs = qs.filter(mode=SessionMode.LESSON, lesson=lesson)
    else:
        qs = qs.filter(mode__in=[SessionMode.REVIEW, SessionMode.REMEDIATION])
    return qs.select_for_update().first()


def get_session_or_404(user, session_id) -> LearningSession:
    session = (
        LearningSession.objects.filter(pk=session_id)
        .select_related("lesson__unit", "current_activity", "exam_run")
        .first()
    )
    if session is None or session.user_id != user.id:
        # Ownership probes must not distinguish "exists but not yours" (AC24).
        raise NotFoundError("جلسه پیدا نشد.")
    return session


def locked_session(user, session_id) -> LearningSession:
    # Row lock on the session only — Postgres forbids FOR UPDATE on the
    # nullable side of an outer join, so related rows are fetched lazily.
    session = LearningSession.objects.select_for_update().filter(pk=session_id).first()
    if session is None or session.user_id != user.id:
        raise NotFoundError("جلسه پیدا نشد.")
    return session


def open_presentation(activity: SessionActivity) -> Presentation | None:
    return activity.presentations.filter(is_open=True).first()


def exercise_title(revision) -> str:
    prompt = revision.prompt or {}
    return prompt.get("title_fa") or revision.exercise.get_kind_display()


def activity_title(activity: SessionActivity) -> str:
    if activity.kind in {ActivityKind.EXERCISE, ActivityKind.ASSESSMENT_ITEM} and activity.revision:
        return exercise_title(activity.revision)
    payload = activity.payload or {}
    if activity.kind == ActivityKind.REVIEW_WARMUP_ITEM:
        target = payload.get("target", {})
        return target.get("base_form", payload.get("card_id", ""))
    return payload.get("title_fa") or payload.get("surface") or ""
