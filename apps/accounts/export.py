"""Personal data export (spec 21.1) — only the requesting user's rows."""
from django.utils import timezone

from apps.learning.models import ActivityEvent, Attempt, GoetheSampleResult, LearningSession
from apps.mistakes.models import ErrorCluster, ErrorInstance
from apps.reviews.models import ReviewCard, ReviewEvent
from apps.speaking.models import SpeakingAttempt


def build_export(user) -> dict:
    sessions = list(
        LearningSession.objects.filter(user=user)
        .order_by("created_at")
        .values(
            "id", "lesson__slug", "mode", "state", "time_budget_minutes",
            "started_at", "last_active_at", "completed_at", "created_at",
        )
    )
    attempts = []
    rows = (
        Attempt.objects.filter(user=user)
        .select_related("session", "activity", "evaluation")
        .order_by("received_at")
    )
    for attempt in rows:
        evaluation = getattr(attempt, "evaluation", None)
        attempts.append(
            {
                "id": attempt.id,
                "session_id": attempt.session_id,
                "activity_order": attempt.activity.order,
                "activity_kind": attempt.activity.kind,
                "answer": attempt.answer,
                "help_flags": attempt.help_flags,
                "submitted_at": attempt.submitted_at,
                "evaluation": None
                if evaluation is None
                else {
                    "result": evaluation.result,
                    "dimensions": evaluation.dimensions,
                    "feedback": evaluation.feedback,
                    "evaluator": evaluation.evaluator,
                    "policy_version": evaluation.policy_version,
                    "evaluated_at": evaluation.evaluated_at,
                },
            }
        )
    mistakes = list(
        ErrorInstance.objects.filter(user=user)
        .order_by("first_seen_at")
        .values(
            "id", "cluster_id", "source_key", "skill", "error_type", "help_type",
            "title_fa", "user_answer", "reference_answer", "note_fa", "status",
            "times_seen", "first_seen_at", "last_seen_at", "resolved_at",
            "label_reported", "label_report_note",
        )
    )
    clusters = list(
        ErrorCluster.objects.filter(user=user).values("id", "error_type", "skill", "title_fa", "created_at")
    )
    cards = list(
        ReviewCard.objects.filter(user=user)
        .order_by("created_at")
        .values(
            "id", "target_type", "target_id", "direction", "skill", "state",
            "due_at", "last_result", "algorithm", "algorithm_version",
            "fsrs_state", "suspended_reason", "created_at", "updated_at",
        )
    )
    events = list(
        ReviewEvent.objects.filter(card__user=user)
        .order_by("reviewed_at")
        .values("id", "card_id", "result", "algorithm", "reviewed_at", "due_before", "due_after", "state_after")
    )
    activity_events = list(
        ActivityEvent.objects.filter(user=user)
        .order_by("created_at")
        .values("id", "session_id", "activity_id", "kind", "event_type", "payload", "created_at")
    )
    speaking = list(
        SpeakingAttempt.objects.filter(user=user)
        .order_by("created_at")
        .values("id", "task__slug", "task__title_fa", "asset_id", "note", "self_rating", "checklist", "created_at")
    )
    goethe_sample = GoetheSampleResult.objects.filter(user=user).values(
        "listening", "reading", "writing", "speaking", "everyday_tasks", "updated_at",
    ).first()
    consents = list(
        user.consents.values("kind", "granted", "source", "created_at", "revoked_at")
    )
    return {
        "schema_version": 1,
        "exported_at": timezone.now(),
        "profile": {
            "username": user.username,
            "display_name": user.display_name,
            "role": user.role,
            "timezone": user.timezone,
            "daily_goal_minutes": user.daily_goal_minutes,
            "daily_goal_new_words": user.daily_goal_new_words,
            "tts_autoplay": user.tts_autoplay,
            "tts_voice_name": user.tts_voice_name,
            "tts_rate": user.tts_rate,
            "date_joined": user.date_joined,
        },
        "sessions": sessions,
        "attempts": attempts,
        "mistakes": mistakes,
        "error_clusters": clusters,
        "review_cards": cards,
        "review_events": events,
        "activity_events": activity_events,
        "speaking_attempts": speaking,
        "goethe_sample": goethe_sample,
        "consents": consents,
    }
