"""Real learner metrics (spec 16.2) — computed from the attempt/event ledger.

Every number here is reconstructible from the ledger (attempts, evaluations,
activity events). Where the data does not support a metric, the function
returns ``None`` and the UI must show «دادهٔ کافی نداریم» — never a fake 0
(AC40).
"""
from datetime import timedelta

from django.db.models import Count
from django.db.models.functions import TruncDate
from django.utils import timezone

from apps.learning.jalali import FA_DIGITS, JALALI_MONTHS, to_jalali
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


def _fa_day_label(day, count: int) -> str:
    jy, jm, jd = to_jalali(day.year, day.month, day.day)
    return f"{str(jd).translate(FA_DIGITS)} {JALALI_MONTHS[jm - 1]} {str(jy).translate(FA_DIGITS)} · {str(count).translate(FA_DIGITS)}"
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
        .order_by().annotate(day=TruncDate("submitted_at")).values_list("day", flat=True).distinct()
    )
    event_dates = ActivityEvent.objects.filter(
        user=user, kind=ActivityEvent.KIND_OBSERVATION, created_at__gte=since
    ).order_by().annotate(day=TruncDate("created_at")).values_list("day", flat=True).distinct()
    return set(attempt_dates).union(event_dates)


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


def _daily_activity_counts(user, start_dt, end_dt) -> dict:
    def counts_by_day(qs, field):
        return {
            row["day"]: row["n"]
            for row in qs.annotate(day=TruncDate(field)).values("day").annotate(n=Count("id"))
        }

    attempts = counts_by_day(
        Attempt.objects.filter(user=user, submitted_at__gte=start_dt, submitted_at__lt=end_dt),
        "submitted_at",
    )
    observations = counts_by_day(
        ActivityEvent.objects.filter(
            user=user, kind=ActivityEvent.KIND_OBSERVATION,
            created_at__gte=start_dt, created_at__lt=end_dt,
        ),
        "created_at",
    )
    totals = dict(attempts)
    for day, count in observations.items():
        totals[day] = totals.get(day, 0) + count
    return totals


def calendar_weeks(user, *, weeks: int = 12) -> list[list[dict]]:
    """12 weeks of real local activity (Saturday→Friday), future cells blank."""
    today = timezone.localdate()
    grid_start = (
        today - timedelta(days=(today.weekday() + 2) % 7) - timedelta(weeks=weeks - 1)
    )
    start_dt = timezone.make_aware(timezone.datetime(grid_start.year, grid_start.month, grid_start.day))
    counts = _daily_activity_counts(user, start_dt, start_dt + timedelta(days=weeks * 7))
    rows: list[list[dict]] = []
    week: list[dict] = []
    for offset in range(weeks * 7):
        day = grid_start + timedelta(days=offset)
        future = day > today
        count = 0 if future else counts.get(day, 0)
        level = 0 if future or count == 0 else 1 if count < 5 else 2 if count < 10 else 3 if count < 20 else 4
        week.append(
            {"date": day, "count": count, "level": level, "future": future,
             "label": _fa_day_label(day, count)}
        )
        if len(week) == 7:
            rows.append(week)
            week = []
    return rows


def best_streak(user, *, days: int = 365) -> int:
    best = run = 0
    previous = None
    for day in sorted(activity_dates(user, days=days)):
        run = run + 1 if previous is not None and (day - previous).days == 1 else 1
        best = max(best, run)
        previous = day
    return best


def monthly_totals(user, *, months: int = 6) -> list[dict]:
    from apps.learning.jalali import JALALI_MONTHS, fa_digits, to_jalali

    buckets: dict[tuple, int] = {}
    for day in activity_dates(user, days=400):
        jy, jm, _ = to_jalali(day.year, day.month, day.day)
        buckets[(jy, jm)] = buckets.get((jy, jm), 0) + 1
    today = timezone.localdate()
    jy, jm, _ = to_jalali(today.year, today.month, today.day)
    out = []
    for _ in range(months):
        out.append({"label": f"{JALALI_MONTHS[jm - 1]} {fa_digits(jy)}", "days": buckets.get((jy, jm), 0)})
        jm -= 1
        if jm == 0:
            jm, jy = 12, jy - 1
    return list(reversed(out))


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
    """Measured delayed-probe success for one window (1d / 7d).

    Built only from first eligible unseen unassisted probe responses recorded
    for the authored pilot objectives, anchored at first demonstration. This
    is NOT FSRS prediction and not a controlled forgetting measurement.
    Returns ``None`` when there is no eligible answered probe (insufficient
    data) — never a fabricated percentage.
    """
    if days not in {1, 7}:
        return None
    from apps.learning import course_progress, pilot, pilot_flow
    from apps.learning.models import LearningSession, SessionMode, SessionState

    label = f"{days}d"
    totals = {"eligible": 0, "successes": 0, "due": 0, "missed": 0, "assisted": 0, "unavailable": 0}
    lessons = list(
        LearningSession.objects.filter(
            user=user, mode=SessionMode.A1_COURSE, lesson__isnull=False,
        ).values_list("lesson_id", flat=True).distinct()
    )
    from apps.curriculum.models import Lesson

    for lesson in Lesson.objects.filter(pk__in=lessons).select_related("unit"):
        if not pilot.is_enabled(lesson):
            continue
        rows = course_progress.lesson_evidence(user, [lesson])
        summary = course_progress.summarize(
            rows, pilot.checkpoint_objectives(lesson), now=timezone.now(),
        )
        window = summary["delayed"].get(label, {})
        for key in totals:
            totals[key] += window.get(key, 0)
    if totals["eligible"] == 0:
        return None
    return {
        **totals,
        "accuracy_percent": round(100 * totals["successes"] / totals["eligible"]) if totals["eligible"] else None,
        "label_fa": "یادآوری پس از یک روز" if days == 1 else "یادآوری پس از هفت روز",
        "window": label,
        "note_fa": "نسبت پاسخ درست بدون راهنما به سوال‌های تازهٔ واجد شرایط در این پنجره.",
    }
