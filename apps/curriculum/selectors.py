"""Read-only selectors: assemble real learner state for pages and the API.

No writes and no GET side effects. Answer keys (options, is_correct,
accepted answers, hints) must never be serialized from here.
"""
from datetime import timedelta

from django.db.models import Count, Q
from django.utils import timezone

from apps.learning.metrics import (
    activity_dates,
    accuracy,
    best_streak,
    calendar_weeks,
    monthly_totals,
    result_breakdown,
    retention,
    seen_words,
    streak,
    streak_active_today,
    weekly_activity,
    weekly_stats,
)
from apps.learning.models import (
    ActivityKind,
    LearningSession,
    ResultCategory,
    SessionActivity,
    SessionMode,
    SessionState,
)
from apps.mistakes import services as mistake_services
from apps.reviews import services as review_services
from apps.reviews.models import ReviewCard, ReviewDirection

from .levels import get_profile, level_for_blueprint
from .models import ContentStatus, Course, Lesson, LessonNight

STARTEN_A1_COURSE = "starten-wir-a1"
PRODUCTION_KINDS = {"transform", "guided_production"}
_NIGHT_STATE_LABELS = {
    SessionState.COMPLETED: "انجام‌شده",
    SessionState.ACTIVE: "در حال انجام",
    SessionState.PAUSED: "متوقف",
    SessionState.ABANDONED: "نیمه‌کاره",
    SessionState.PLANNED: "برنامه‌ریزی‌شده",
}


def _first_sense(lexeme):
    senses = sorted(lexeme.senses.all(), key=lambda s: s.created_at)
    for sense in senses:
        if sense.status == ContentStatus.PUBLISHED:
            return sense
    return senses[0] if senses else None


def completed_nights(user) -> dict:
    rows = (
        LearningSession.objects.filter(
            user=user,
            mode=SessionMode.LESSON,
            state=SessionState.COMPLETED,
            night_number__isnull=False,
        )
        .values_list("lesson_id", "night_number")
        .distinct()
    )
    result: dict = {}
    for lesson_id, night_number in rows:
        result.setdefault(lesson_id, set()).add(night_number)
    return result


def completed_lesson_ids(user):
    nights = completed_nights(user)
    totals = dict(
        LessonNight.objects.values_list("lesson_id").annotate(total=Count("id"))
    )
    completed = {
        lesson_id
        for lesson_id, done in nights.items()
        if totals.get(lesson_id) and len(done) >= totals[lesson_id]
    }
    completed.update(
        LearningSession.objects.filter(
            user=user,
            mode=SessionMode.LESSON,
            state=SessionState.COMPLETED,
            night_number__isnull=True,
        ).values_list("lesson_id", flat=True)
    )
    return completed


def today_status(user):
    # Single learner-facing definition everywhere: distinct due targets
    # (one word/topic counts once, however many direction cards it has).
    from apps.learning import a1_course

    review = a1_course.review_status(user)
    return {
        "due_count": review["due"],
        "review_session_size": review["session_size"],
        "open_mistakes": mistake_services.active_errors(user).count(),
        "streak": streak(user),
        "today_date": timezone.localdate(),
    }


def today_data(user, level="A1"):
    active_session = (
        LearningSession.objects.filter(user=user, state__in=[SessionState.ACTIVE, SessionState.PAUSED])
        .select_related("lesson", "current_activity")
        .annotate(activity_count=Count("activities"))
        .order_by("-created_at")
        .first()
    )
    lessons = list(
        Lesson.objects.filter(status=ContentStatus.PUBLISHED)
        .select_related("unit", "unit__course")
        .order_by("unit__order", "title_fa")
    )
    starten_lessons = list(
        course_lessons(level)
        .select_related("unit")
        .prefetch_related("nights")
        .order_by("unit__order")
    )
    night_states: dict[tuple, str] = {}
    if starten_lessons:
        rows = (
            LearningSession.objects.filter(
                user=user, lesson__in=starten_lessons, night_number__isnull=False, mode=SessionMode.LESSON,
            )
            .order_by("created_at")
            .values_list("lesson_id", "night_number", "state")
        )
        for lesson_id, night_number, state in rows:
            night_states[(lesson_id, night_number)] = state
        for lesson in starten_lessons:
            for night in lesson.nights.all():
                state = night_states.get((lesson.id, night.number), "")
                night.progress_state = state
                night.progress_label = _NIGHT_STATE_LABELS.get(state, "شروع‌نشده")
    night_map = completed_nights(user)
    path_total = sum(len(lesson.nights.all()) for lesson in starten_lessons)
    path_done = sum(
        night.number in night_map.get(lesson.id, ())
        for lesson in starten_lessons for night in lesson.nights.all()
    )
    next_lesson = None
    next_night = None
    for lesson in starten_lessons:
        done = night_map.get(lesson.id, set())
        for night in sorted(lesson.nights.all(), key=lambda row: row.number):
            if night.number not in done:
                next_lesson, next_night = lesson, night
                break
        if next_night is not None:
            break
    next_night_payload = None
    if next_lesson is not None and next_night is not None:
        nights = list(next_lesson.nights.all())
        next_night_payload = {
            "lesson": next_lesson,
            "night": next_night,
            "lesson_number": next_lesson.unit.order,
            "night_number": next_night.number,
            "title_fa": next_night.title_fa,
            "title_de": next_night.title_de,
            "focus_fa": next_night.focus_fa,
            "goal_fa": next_night.summary_fa,
            "minutes": next_night.estimated_minutes,
            "completed_nights": len(night_map.get(next_lesson.id, set())),
            "total_nights": len(nights),
        }
    completed = completed_lesson_ids(user)
    suggested_lesson = next((lesson for lesson in lessons if lesson.id not in completed), lessons[0] if lessons else None)
    suggested_objectives = []
    if suggested_lesson:
        suggested_objectives = [
            link.objective.description_fa
            for link in suggested_lesson.lesson_objectives.select_related("objective").order_by("order")[:2]
        ]
    dates = activity_dates(user)
    week = weekly_activity(user)
    due_counts = review_services.due_cards(user).aggregate(
        total=Count("id"),
        production=Count("id", filter=Q(direction=ReviewDirection.PRODUCTION)),
    )
    activity_number = active_session.current_activity.order + 1 if active_session and active_session.current_activity else 0
    activity_total = active_session.activity_count if active_session else 0
    active_night = None
    if active_session and active_session.night_number:
        active_lesson = next((lesson for lesson in starten_lessons if lesson.id == active_session.lesson_id), None)
        if active_lesson:
            active_night = next(
                (night for night in active_lesson.nights.all() if night.number == active_session.night_number),
                None,
            )
    return {
        "active_session": active_session,
        "active_night": active_night,
        "active_activity_number": activity_number,
        "active_activity_total": activity_total,
        "active_progress_percent": round(100 * (activity_number - 1) / activity_total) if activity_total and activity_number else 0,
        "due_count": due_counts["total"],
        "production_count": due_counts["production"],
        "lessons": lessons,
        "starten_lessons": starten_lessons,
        "path_total": path_total,
        "path_done": path_done,
        "path_percent": round(100 * path_done / path_total) if path_total else 0,
        "suggested_lesson": suggested_lesson,
        "suggested_objectives": suggested_objectives,
        "next_night": next_night_payload,
        "completed_lesson_ids": completed,
        "open_mistakes": mistake_services.active_errors(user).count(),
        "streak": streak(user, dates=dates),
        "streak_active_today": streak_active_today(user, dates=dates),
        "today": week[-1],
        "today_date": week[-1]["date"],
        "goals": {"minutes": user.daily_goal_minutes, "new_words": user.daily_goal_new_words},
    }


def progress_data(user):
    from apps.mistakes.models import ErrorInstance, ErrorStatus

    weak = list(
        ErrorInstance.objects.filter(user=user, status__in=[ErrorStatus.OPEN, ErrorStatus.PRACTICING])
        .values("error_type").annotate(n=Count("id")).order_by("-n")[:3]
    )
    weak_labels = {
        "article": "آرتیکل‌ها (der/die/das) هنوز ناپایدارند؛ اسم را همیشه با آرتیکلش تمرین کن.",
        "meaning": "معنی چند واژه نیاز به مرور دارد.",
        "spelling": "املای چند واژه (به‌ویژه ä/ö/ü/ß) نیاز به تمرین دارد.",
        "word_order": "ترتیب کلمات و جای فعل دوم نیاز به تمرین دارد.",
        "morphology": "صرف فعل و ساخت واژه نیاز به تمرین دارد.",
        "reading": "درک مطلب خواندن نیاز به تمرین دارد.",
    }
    resolved = ErrorInstance.objects.filter(user=user, status=ErrorStatus.RESOLVED).count()
    can_do = []
    if resolved:
        can_do.append(f"{resolved} نکتهٔ اشتباه را در بررسی‌های جدا از هم درست جواب داده‌ای.")
    seen = seen_words(user)
    if seen:
        can_do.append(f"با {seen} واژه در درس و مرور روبه‌رو شده‌ای؛ سنجش واقعی، پاسخ درست بدون راهنماست.")
    if not can_do:
        can_do.append("هنوز دادهٔ کافی برای گفتن «چه کارهایی را بلدی» نداریم؛ چند جلسهٔ کوتاه انجام بده.")
    return {
        "can_do": can_do,
        "weak_points": [weak_labels.get(row["error_type"], row["error_type"]) for row in weak],
        "honest_note": "این صفحه فقط شنیدن، خواندن، واژه و گرامرِ انتخابی را می‌سنجد؛ مهارت صحبت‌کردن و نوشتن آزاد سنجیده نشده و ادعایی درباره‌اش نمی‌کنیم.",
        "streak": streak(user),
        "best_streak": best_streak(user),
        "calendar_weeks": calendar_weeks(user),
        "monthly_totals": monthly_totals(user),
        "seen_words": seen_words(user),
        "accuracy": accuracy(user),
        "breakdown": result_breakdown(user),
        "week": weekly_activity(user),
        "retention_1d": retention(user, days=1),
        "retention_7d": retention(user, days=7),
        "open_mistakes": mistake_services.active_errors(user).count(),
        "goals": {"minutes": user.daily_goal_minutes, "new_words": user.daily_goal_new_words},
    }


def weekly_report_data(user, level="A1"):
    """Seven-day, ledger-backed report: no invented time or fake retention."""
    today = timezone.localdate()
    week_start = today - timedelta(days=6)
    week_start_dt = timezone.make_aware(
        timezone.datetime(week_start.year, week_start.month, week_start.day)
    )
    week = weekly_activity(user)
    stats = weekly_stats(user)
    due_count = review_services.due_cards(user).count()
    open_errors = mistake_services.active_errors(user)
    open_mistakes = open_errors.count()
    top_errors = list(open_errors.order_by("-times_seen", "-last_seen_at")[:3])
    cards_new = ReviewCard.objects.filter(user=user, created_at__gte=week_start_dt).count()

    completed_nights = []
    sessions = (
        LearningSession.objects.filter(
            user=user,
            mode=SessionMode.LESSON,
            state=SessionState.COMPLETED,
            night_number__isnull=False,
            completed_at__gte=week_start_dt,
            lesson__unit__course__slug=get_profile(level).course_slug,
        )
        .select_related("lesson")
        .prefetch_related("lesson__nights")
        .order_by("-completed_at")[:10]
    )
    for session in sessions:
        night = next(
            (n for n in session.lesson.nights.all() if n.number == session.night_number), None
        )
        completed_nights.append({"session": session, "lesson": session.lesson, "night": night})

    next_night = None
    lessons = (
        Lesson.objects.filter(
            status=ContentStatus.PUBLISHED, unit__course__slug=get_profile(level).course_slug
        )
        .prefetch_related("nights")
        .order_by("unit__order")
    )
    completed_pairs = set(
        LearningSession.objects.filter(
            user=user,
            mode=SessionMode.LESSON,
            state=SessionState.COMPLETED,
            night_number__isnull=False,
        ).values_list("lesson_id", "night_number")
    )
    for lesson in lessons:
        for night in lesson.nights.all():
            if (lesson.id, night.number) not in completed_pairs:
                next_night = {"lesson": lesson, "night": night}
                break
        if next_night:
            break

    suggestions = []
    if stats["graded"] == 0:
        suggestions.append("این هفته هنوز تلاش سنجیده‌ای ثبت نشده؛ با یک شب کوتاه شروع کن.")
    if due_count:
        suggestions.append(f"{due_count} کارت مرور برای امروز آماده است.")
    if open_mistakes:
        suggestions.append(f"{open_mistakes} خطای باز داری؛ یک جلسهٔ ترمیم کوتاه کمک می‌کند.")
    if stats["graded"] >= 10 and stats["accuracy_percent"] is not None:
        if stats["accuracy_percent"] < 60:
            suggestions.append("دقت این هفته زیر ۶۰٪ است؛ قبل از محتوای تازه، مرور و تمرین هدایت‌شده.")
        elif stats["accuracy_percent"] >= 80:
            suggestions.append("دقت این هفته خوب است؛ یک قدم تازه اضافه کن.")
    if next_night:
        suggestions.append(
            f"قدم بعدی: {next_night['lesson'].title_fa} — شب {next_night['night'].number}."
        )

    return {
        "week": week,
        "week_start": week_start,
        "week_end": today,
        "stats": stats,
        "due_count": due_count,
        "open_mistakes": open_mistakes,
        "top_errors": top_errors,
        "cards_new": cards_new,
        "completed_nights": completed_nights,
        "next_night": next_night,
        "suggestions": suggestions,
        "goals": {"minutes": user.daily_goal_minutes, "new_words": user.daily_goal_new_words},
    }


def course_lessons(level="A1"):
    return Lesson.objects.filter(status=ContentStatus.PUBLISHED, unit__course__slug=get_profile(level).course_slug)


def starten_a1_lessons():
    return course_lessons("A1")


def starten_exam_available(user, *, through_unit=None, level="A1"):
    profile = get_profile(level)
    lessons = course_lessons(level)
    if through_unit is not None:
        lessons = lessons.filter(unit__order__lte=through_unit)
    scheduled = list(LessonNight.objects.filter(lesson__in=lessons).values_list("lesson_id", "number"))
    completed = completed_nights(user)
    expected = profile.nights_per_unit * 4 if through_unit == 4 else profile.nights_per_unit * profile.units
    if len(scheduled) >= expected and all(number in completed.get(lesson_id, ()) for lesson_id, number in scheduled):
        return True
    from apps.learning import course_progress

    scope = list(lessons.select_related("unit"))
    evidence = course_progress.lesson_evidence(user, scope)
    # Course-mode eligibility: every scoped lesson has an authored checkpoint
    # and all of its designated core objectives are demonstrated. Visiting or
    # failing every item is coverage only and never unlocks the exam.
    from apps.learning.pilot import checkpoint_objectives
    objectives = {str(lesson.pk): checkpoint_objectives(lesson) for lesson in scope}
    summaries = course_progress.aggregate(
        evidence, objectives, now=timezone.now(),
    )
    scoped_units = set(range(1, (through_unit or 12) + 1))
    return bool(scope) and all(
        lesson.unit.order in scoped_units and summaries[str(lesson.pk)]["checkpoint_achieved"]
        for lesson in scope
    ) and scoped_units <= {lesson.unit.order for lesson in scope}


def starten_archive_unlocks(user, lessons):
    by_id = {lesson.pk: lesson.unit.order for lesson in lessons}
    nights = list(LessonNight.objects.filter(lesson_id__in=by_id).order_by().values_list("lesson_id", "number"))
    first_four = [(pk, number) for pk, number in nights if by_id[pk] <= 4]
    if len(first_four) < 20 and len(nights) < 60:
        return {"first_four_complete": False, "a1_complete": False}
    completed = completed_nights(user)
    return {
        "first_four_complete": len(first_four) >= 20 and all(n in completed.get(pk, ()) for pk, n in first_four),
        "a1_complete": len(nights) >= 60 and all(n in completed.get(pk, ()) for pk, n in nights),
    }


def starten_path_data(user, level="A1"):
    """Path map: every Starten-Wir night with its real session state."""
    profile = get_profile(level)
    lessons = list(
        Lesson.objects.filter(status=ContentStatus.PUBLISHED, unit__course__slug=profile.course_slug)
        .select_related("unit")
        .prefetch_related("nights")
        .order_by("unit__order")
    )
    rows = (
        LearningSession.objects.filter(
            user=user, lesson__in=lessons, night_number__isnull=False, mode=SessionMode.LESSON,
        )
        .order_by("created_at")
        .values_list("lesson_id", "night_number", "state")
    )
    states: dict[tuple, str] = {}
    finished = set()
    for lesson_id, number, state in rows:
        states[(lesson_id, number)] = state
        if state == SessionState.COMPLETED:
            finished.add((lesson_id, number))

    total_nights = 0
    completed_nights = 0
    first_four_total = 0
    first_four_completed = 0
    estimates = []
    next_night = None
    for lesson in lessons:
        lesson.night_rows = []
        lesson.next_night = None
        for night in lesson.nights.all():
            estimates.append(night.estimated_minutes)
            state = states.get((lesson.id, night.number), "")
            night.progress_state = state
            night.progress_label = _NIGHT_STATE_LABELS.get(state, "شروع‌نشده")
            night.is_done = (lesson.id, night.number) in finished
            night.is_active = state in {SessionState.ACTIVE, SessionState.PAUSED}
            if night.is_done and not night.is_active:
                night.progress_label = _NIGHT_STATE_LABELS[SessionState.COMPLETED]
            lesson.night_rows.append(night)
            total_nights += 1
            if lesson.unit.order <= 4:
                first_four_total += 1
                first_four_completed += int(night.is_done)
            if night.is_done:
                completed_nights += 1
            else:
                if lesson.next_night is None:
                    lesson.next_night = night
                if next_night is None:
                    next_night = {"lesson": lesson, "night": night}
        lesson.completed_count = sum(1 for night in lesson.night_rows if night.is_done)
        lesson.is_complete = bool(lesson.night_rows) and lesson.completed_count == len(lesson.night_rows)

    return {
        "lessons": lessons,
        "total_nights": total_nights,
        "core_min_minutes": min(estimates, default=20),
        "core_max_minutes": max(estimates, default=25),
        "completed_nights": completed_nights,
        "completion_percent": round(100 * completed_nights / total_nights) if total_nights else 0,
        "next_night": next_night,
        "a1_complete": total_nights >= profile.nights_per_unit * profile.units and completed_nights == total_nights,
        "first_four_complete": first_four_total >= profile.nights_per_unit * 4 and first_four_completed == first_four_total,
        "first_four_completed": first_four_completed,
        "last_exam": _last_a1_exam(user, level),
        "due_count": review_services.due_cards(user).count(),
        "open_mistakes": mistake_services.active_errors(user).count(),
        "accuracy": accuracy(user),
        "goals": {"minutes": user.daily_goal_minutes, "new_words": user.daily_goal_new_words},
    }


def _last_a1_exam(user, level="A1"):
    from apps.learning.models import ExamRun

    rows = (
        SessionActivity.objects.filter(
            session__user=user,
            kind=ActivityKind.SUMMARY,
            session__mode=SessionMode.REVIEW,
            session__state=SessionState.COMPLETED,
        )
        .select_related("session")
        .order_by("-session__completed_at")[:10]
    )
    for activity in rows:
        payload = activity.payload or {}
        if not payload.get("exam"):
            continue
        summary = payload.get("summary") or {}
        assessment = summary.get("assessment") or {}
        run_id = (summary.get("exam") or {}).get("run_id", "")
        run = ExamRun.objects.filter(pk=run_id).first() if run_id else None
        run_level = level_for_blueprint(run.blueprint_key) if run is not None else "A1"
        if run_level != level:
            continue
        tested = sum(entry.get("tested", 0) for entry in assessment.values())
        correct = sum(entry.get("correct_independent", 0) for entry in assessment.values())
        return {
            "tested": tested,
            "correct": correct,
            "percent": round(100 * correct / tested) if tested else None,
            "completed_at": activity.session.completed_at,
            "run_id": run_id,
        }
    return None


def monthly_report_data(user, *, days: int = 30, level="A1"):
    """Cumulative assessment report over end-of-night assessment items.

    Practice drills are intentionally excluded; only ASSESSMENT_ITEM results
    count here, so the number is not inflated by repeated practice.
    """
    today = timezone.localdate()
    start = today - timedelta(days=days - 1)
    start_dt = timezone.make_aware(timezone.datetime(start.year, start.month, start.day))

    rows = (
        SessionActivity.objects.filter(
            session__user=user,
            kind=ActivityKind.ASSESSMENT_ITEM,
            result__isnull=False,
            completed_at__gte=start_dt,
            session__lesson__unit__course__slug=get_profile(level).course_slug,
        )
        .values("exercise__skill", "result")
        .annotate(n=Count("id"))
    )
    skills: dict[str, dict] = {}
    for row in rows:
        skill = row["exercise__skill"] or "—"
        entry = skills.setdefault(
            skill, {"skill": skill, "tested": 0, "correct": 0, "incorrect": 0, "other": 0}
        )
        count = row["n"]
        entry["tested"] += count
        if row["result"] == ResultCategory.CORRECT_INDEPENDENT:
            entry["correct"] += count
        elif row["result"] == ResultCategory.INCORRECT:
            entry["incorrect"] += count
        else:
            entry["other"] += count
    for entry in skills.values():
        entry["percent"] = (
            round(100 * entry["correct"] / entry["tested"]) if entry["tested"] else None
        )
    skill_rows = sorted(skills.values(), key=lambda e: (-e["tested"], e["skill"]))
    tested = sum(e["tested"] for e in skill_rows)
    correct = sum(e["correct"] for e in skill_rows)
    recommendations = [
        e["skill"]
        for e in skill_rows
        if e["tested"] >= 3 and e["percent"] is not None and e["percent"] < 50
    ]

    recent_sessions = (
        LearningSession.objects.filter(
            user=user,
            mode=SessionMode.LESSON,
            state=SessionState.COMPLETED,
            night_number__isnull=False,
            completed_at__gte=start_dt,
        )
        .select_related("lesson")
        .prefetch_related("lesson__nights")
        .order_by("-completed_at")[:10]
    )
    recent_nights = []
    for session in recent_sessions:
        night = next(
            (n for n in session.lesson.nights.all() if n.number == session.night_number), None
        )
        recent_nights.append({"session": session, "lesson": session.lesson, "night": night})

    total_nights = LessonNight.objects.filter(
        lesson__unit__course__slug=get_profile(level).course_slug
    ).count()
    completed_pairs = (
        LearningSession.objects.filter(
            user=user,
            mode=SessionMode.LESSON,
            state=SessionState.COMPLETED,
            night_number__isnull=False,
        )
        .values("lesson_id", "night_number")
        .distinct()
        .count()
    )

    return {
        "month_start": start,
        "month_end": today,
        "days": days,
        "skill_rows": skill_rows,
        "assessment_tested": tested,
        "assessment_correct": correct,
        "assessment_percent": round(100 * correct / tested) if tested else None,
        "recommendations": recommendations,
        "recent_nights": recent_nights,
        "a1_completed_nights": completed_pairs,
        "a1_total_nights": total_nights,
        "a1_percent": round(100 * completed_pairs / total_nights) if total_nights else 0,
        "due_count": review_services.due_cards(user).count(),
        "open_mistakes": mistake_services.active_errors(user).count(),
    }


def course_tree():
    return Course.objects.filter(status=ContentStatus.PUBLISHED).prefetch_related(
        "units__lessons__prerequisites__required"
    )


def course_tree_data(user):
    completed = completed_lesson_ids(user)
    courses = list(course_tree())
    for course in courses:
        published_count = 0
        completed_count = 0
        for unit in course.units.all():
            unit.published_lessons = [lesson for lesson in unit.lessons.all() if lesson.is_published]
            unit.completed_lesson_count = sum(lesson.id in completed for lesson in unit.published_lessons)
            published_count += len(unit.published_lessons)
            completed_count += unit.completed_lesson_count
        course.published_lesson_count = published_count
        course.completed_lesson_count = completed_count
        course.progress_percent = round(100 * completed_count / published_count) if published_count else 0
    return {"courses": courses, "completed_lesson_ids": completed}


def published_lesson(slug):
    return Lesson.objects.select_related("unit", "unit__course").filter(slug=slug, status=ContentStatus.PUBLISHED).first()


def lesson_detail_data(user, slug, *, lesson=None):
    if lesson is None:
        lesson = published_lesson(slug)
    if lesson is None:
        return None
    objectives = [lo.objective for lo in lesson.lesson_objectives.select_related("objective").order_by("order")]
    vocab_items = []
    for item in lesson.vocabulary.filter(role="target").select_related("lexeme", "phrase").prefetch_related("lexeme__senses").order_by("order")[:5]:
        if item.phrase_id:
            vocab_items.append({"kind": "phrase", "base_form": item.phrase.surface, "speak_text": item.phrase.surface, "article": "", "meaning_fa": item.phrase.meaning_fa, "meaning_en": item.phrase.meaning_en})
        else:
            sense = _first_sense(item.lexeme)
            spoken = f"{item.lexeme.article} {item.lexeme.base_form}" if item.lexeme.article else item.lexeme.base_form
            vocab_items.append({"kind": "lexeme", "base_form": item.lexeme.base_form, "speak_text": spoken, "article": item.lexeme.article or "", "meaning_fa": sense.meaning_fa if sense else "", "meaning_en": sense.meaning_en if sense else ""})
    exercises = list(lesson.exercises.select_related("exercise"))
    learn = [link for link in exercises if link.stage == "learn"]
    assessment = [link for link in exercises if link.stage == "assessment"]
    existing_session = LearningSession.objects.filter(
        user=user, lesson=lesson, mode=SessionMode.LESSON, state__in=[SessionState.ACTIVE, SessionState.PAUSED]
    ).first()
    nights = list(lesson.nights.all())
    done = completed_nights(user).get(lesson.id, ()) if nights else ()
    extra_ready = set(SessionActivity.objects.filter(
        session__user=user, session__lesson=lesson, session__mode=SessionMode.LESSON,
        kind=ActivityKind.TEACH_CARD, state="completed", payload__has_key="extra_practice",
    ).values_list("session__night_number", flat=True)) if nights else set()
    for night in nights:
        night.is_done = night.number in done
        night.is_active = bool(existing_session and existing_session.night_number == night.number)
        night.practice_ready = night.number in extra_ready
    return {
        "lesson": lesson,
        "nights": nights,
        "next_night": next((night for night in nights if not night.is_done), None),
        "objectives": objectives,
        "prerequisites": [p.required for p in lesson.prerequisites.select_related("required")],
        "key_vocab": vocab_items,
        "structure": {
            "has_dialog": lesson.passages.filter(status=ContentStatus.PUBLISHED).exists(),
            "vocab_count": lesson.vocabulary.filter(role="target").count(),
            "practice_count": len(learn),
            "production_count": len([l for l in learn if l.exercise.kind in PRODUCTION_KINDS]),
            "assessment_count": len(assessment),
        },
        "existing_session": existing_session,
    }
