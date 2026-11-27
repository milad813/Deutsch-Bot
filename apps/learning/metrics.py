"""Real learner metrics (spec 16.2) — computed from the attempt/event ledger.

Every number here is reconstructible from the ledger (attempts, evaluations,
activity events). Where the data does not support a metric, the function
returns ``None`` and the UI must show «دادهٔ کافی نداریم» — never a fake 0
(AC40).
"""
from datetime import timedelta

from django.db.models import Count
from django.utils import timezone

from apps.learning.models import (
    ActivityEvent,
    ActivityKind,
    Attempt,
    AttemptEvaluation,
    LearningSession,
    ResultCategory,
    SessionActivity,
    SessionState,
)

_CORRECT = {ResultCategory.CORRECT_INDEPENDENT, ResultCategory.CORRECT_ASSISTED}
_EXCLUDED_FROM_ACCURACY = {ResultCategory.SKIPPED, ResultCategory.UNAVAILABLE, ResultCategory.INVALID_CONTENT}
_PRACTICE_KINDS = {ActivityKind.EXERCISE, ActivityKind.ASSESSMENT_ITEM, ActivityKind.REVIEW_WARMUP_ITEM}


def _user_evaluations(user):
    return AttemptEvaluation.objects.filter(attempt__user=user)


def activity_dates(user, *, days=180):
    """Local (Asia/Tehran) dates with real learning activity: graded attempts
    or observation events. Opening pages and login do NOT count (spec 16.2)."""
    since = timezone.now() - timedelta(days=days)
    attempt_dates = (
        Attempt.objects.filter(user=user, submitted_at__gte=since)
        .values_list("submitted_at", flat=True)
    )
    event_dates = ActivityEvent.objects.filter(
        user=user, kind=ActivityEvent.KIND_OBSERVATION, created_at__gte=since
    ).values_list("created_at", flat=True)
    dates = {timezone.localdate(d) for d in attempt_dates}
    dates |= {timezone.localdate(d) for d in event_dates}
    return dates


def streak(user, *, dates=None) -> int:
    """Consecutive local days ending today or yesterday. Today with no
    activity yet does not break yesterday's streak. ``dates`` may be a
    precomputed set (callers that also need ``streak_active_today``)."""
    dates = activity_dates(user) if dates is None else dates
    if not dates:
        return 0
    today = timezone.localdate()
    if today not in dates:
        today -= timedelta(days=1)
    count = 0
    while today in dates:
        count += 1
        today -= timedelta(days=1)
    return count


def streak_active_today(user, *, dates=None) -> bool:
    dates = activity_dates(user) if dates is None else dates
    return timezone.localdate() in dates


def today_activity(user) -> dict:
    today = timezone.localdate()
    dates = activity_dates(user)
    return {"active": today in dates, "goal_minutes": user.daily_goal_minutes}


def accuracy(user) -> dict | None:
    """first_attempt_accuracy vs all_attempt_accuracy (spec 16.2), over graded
    practice attempts (skipped/unavailable excluded from the denominator)."""
    evals = list(
        _user_evaluations(user)
        .filter(attempt__activity__kind__in=_PRACTICE_KINDS)
        .exclude(result__in=_EXCLUDED_FROM_ACCURACY)
        .values("result", "attempt__activity_id", "attempt__received_at")
    )
    if not evals:
        return None
    first_per_activity = {}
    for row in sorted(evals, key=lambda r: r["attempt__received_at"]):
        first_per_activity.setdefault(row["attempt__activity_id"], row)
    first = list(first_per_activity.values())

    def _ratio(rows, successes):
        total = len(rows)
        return {"total": total, "successes": successes, "percent": round(100 * successes / total)}

    first_indep = sum(1 for r in first if r["result"] == ResultCategory.CORRECT_INDEPENDENT)
    all_indep = sum(1 for r in evals if r["result"] == ResultCategory.CORRECT_INDEPENDENT)
    return {
        "first_attempt": _ratio(first, first_indep),
        "all_attempts": _ratio(evals, all_indep),
    }


def result_breakdown(user) -> dict | None:
    """Independent vs assisted separated; skipped/unavailable separated from
    wrong (spec 16.2)."""
    counts = {}
    rows = (
        _user_evaluations(user)
        .filter(attempt__activity__kind__in=_PRACTICE_KINDS)
        .values("result")
        .annotate(n=Count("id"))
    )
    if not rows:
        return None
    for row in rows:
        counts[row["result"]] = row["n"]
    return {
        "correct_independent": counts.get(ResultCategory.CORRECT_INDEPENDENT, 0),
        "correct_assisted": counts.get(ResultCategory.CORRECT_ASSISTED, 0),
        "partially_correct": counts.get(ResultCategory.PARTIALLY_CORRECT, 0),
        "incorrect": counts.get(ResultCategory.INCORRECT, 0),
        "revealed": counts.get(ResultCategory.REVEALED, 0),
        "skipped": counts.get(ResultCategory.SKIPPED, 0),
        "unavailable": counts.get(ResultCategory.UNAVAILABLE, 0),
    }


def seen_words(user) -> int:
    """Distinct vocabulary actually shown in sessions — labeled seen, never
    auto-learned (spec 16.2)."""
    lexemes = (
        SessionActivity.objects.filter(
            session__user=user, kind=ActivityKind.VOCAB_INTRO, lexeme__isnull=False
        )
        .values("lexeme_id")
        .distinct()
        .count()
    )
    phrases = (
        SessionActivity.objects.filter(
            session__user=user, kind=ActivityKind.VOCAB_INTRO, phrase__isnull=False
        )
        .values("phrase_id")
        .distinct()
        .count()
    )
    return lexemes + phrases


def weekly_activity(user, *, days: int = 7) -> list[dict]:
    """Per-day real counts for the last N local days (text table + accessible
    tooltip, spec 16.2) — attempts, observations, finished sessions.
    Three grouped queries total, not three per day."""
    from django.db.models.functions import TruncDate

    today = timezone.localdate()
    week_start = today - timedelta(days=days - 1)
    week_start_dt = timezone.make_aware(timezone.datetime(week_start.year, week_start.month, week_start.day))

    def counts_by_day(qs, field):
        return {
            row["day"]: row["n"]
            for row in qs.annotate(day=TruncDate(field)).values("day").annotate(n=Count("id"))
        }

    attempts = counts_by_day(
        Attempt.objects.filter(user=user, submitted_at__gte=week_start_dt), "submitted_at"
    )
    observations = counts_by_day(
        ActivityEvent.objects.filter(
            user=user, kind=ActivityEvent.KIND_OBSERVATION, created_at__gte=week_start_dt
        ),
        "created_at",
    )
    finished = counts_by_day(
        LearningSession.objects.filter(
            user=user, state=SessionState.COMPLETED, completed_at__gte=week_start_dt
        ),
        "completed_at",
    )
    out = []
    for offset in range(days - 1, -1, -1):
        day = today - timedelta(days=offset)
        out.append(
            {
                "date": day,
                "attempts": attempts.get(day, 0),
                "observations": observations.get(day, 0),
                "sessions": finished.get(day, 0),
            }
        )
    return out


def weekly_stats(user, *, days: int = 7) -> dict:
    """Real totals for the last N local days (spec 16.2).

    Accuracy counts independent successes over graded practice attempts;
    skipped/unavailable/invalid rows stay out of the denominator.
    """
    today = timezone.localdate()
    week_start = today - timedelta(days=days - 1)
    week_start_dt = timezone.make_aware(
        timezone.datetime(week_start.year, week_start.month, week_start.day)
    )
    rows = list(
        _user_evaluations(user)
        .filter(
            attempt__activity__kind__in=_PRACTICE_KINDS,
            evaluated_at__gte=week_start_dt,
        )
        .exclude(result__in=_EXCLUDED_FROM_ACCURACY)
        .values("result")
    )
    graded = len(rows)
    independent = sum(1 for row in rows if row["result"] == ResultCategory.CORRECT_INDEPENDENT)
    assisted = sum(1 for row in rows if row["result"] == ResultCategory.CORRECT_ASSISTED)
    incorrect = sum(1 for row in rows if row["result"] == ResultCategory.INCORRECT)
    week = weekly_activity(user, days=days)
    return {
        "days": days,
        "graded": graded,
        "correct_independent": independent,
        "correct_assisted": assisted,
        "incorrect": incorrect,
        "accuracy_percent": round(100 * independent / graded) if graded else None,
        "observations": sum(day["observations"] for day in week),
        "sessions": sum(day["sessions"] for day in week),
        "active_days": sum(
            1 for day in week if day["attempts"] or day["observations"] or day["sessions"]
        ),
    }


def retention(user, *, days: int) -> dict | None:
    """retention_1d / retention_7d (spec 16.2) need pre-defined delayed
    probes with a baseline window. The learning flow does not schedule such
    probes yet, so the honest answer is 'not enough data' — until the probe
    runner ships, this stays None instead of a fabricated percentage."""
    # A placeholder implementation would fake evidence; keep the metric
    # explicitly unavailable (AC40) and document the reason in the UI.
    return None
