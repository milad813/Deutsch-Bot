"""Public/learner pages: landing, today, courses, lesson detail (spec 17.1)."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from apps.accounts import reminders as reminder_services
from apps.accounts.levels import level_for_request
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.api.partials import partial_json, wants_partial
from apps.curriculum.forms import DailyGoalForm
from apps.curriculum.selectors import (
    course_lessons,
    course_tree_data,
    lesson_detail_data,
    monthly_report_data,
    progress_data,
    published_lesson,
    starten_archive_unlocks,
    starten_path_data,
    today_data,
    today_status,
    starten_a1_lessons,
    weekly_report_data,
)
from apps.curriculum.content.level_topics import topics_for
from apps.curriculum.levels import get_profile
from apps.ai import services as ai_services
from apps.learning import a1_course
from apps.learning.models import LearningSession, SessionMode
from apps.learning.services import ServiceError, start_lesson_session

from . import a1_views
from .models import ContentStatus, Lesson


def home(request):
    """Honest landing: what this is, sample lesson, login (spec 17.1)."""
    sample_lesson = (
        Lesson.objects.filter(status=ContentStatus.PUBLISHED).order_by("unit__order").first()
    )
    context = {"sample_lesson": sample_lesson}
    if wants_partial(request):
        return partial_json(
            request, template="curriculum/_home_body.html", context=context,
            title="دویچ‌بات", nav_key="home",
        )
    return render(request, "curriculum/home.html", context)


@login_required
def today(request):
    """Home of the day: real numbers only, no invented streaks (spec 16.1)."""
    level = level_for_request(request)
    profile = get_profile(level)
    lessons = list(course_lessons(level).select_related("unit").order_by("unit__order"))
    lesson_list = a1_course.progress(request.user, lessons) if lessons else []
    if any(lesson.study["words"] for lesson in lesson_list):
        data = today_status(request.user)
        data["course_level"] = level
        data["course_label"] = profile.label_fa
        data["a1_today"] = {
            "lesson": next((lesson for lesson in lesson_list if not lesson.study["done"]), None),
            "session": LearningSession.objects.filter(user=request.user, mode=SessionMode.A1_COURSE,
                                                       state__in=a1_course.OPEN).order_by("-last_active_at").first(),
            "review": a1_course.review_status(request.user),
        }
    else:
        data = today_data(request.user, level)
        data["course_level"] = level
        data["course_label"] = profile.label_fa
    data["ai_available"] = ai_services.available()
    data["reminder"] = (
        reminder_services.reminder_content(request.user)
        if reminder_services.is_due(request.user)
        else None
    )
    if wants_partial(request):
        return partial_json(
            request, template="curriculum/_today_body.html", context=data,
            title="امروز", nav_key="today",
        )
    return render(request, "curriculum/today.html", data)


@login_required
def progress(request):
    """Real metrics only; insufficient data is labelled, never faked (AC40)."""
    user = request.user
    form = DailyGoalForm(instance=user)
    if request.method == "POST":
        form = DailyGoalForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "هدف روزانه به‌روزرسانی شد.")
            return redirect("curriculum:progress")
    context = progress_data(user)
    context["goal_form"] = form

    breakdown = context["breakdown"]
    breakdown_rows = []
    if breakdown:
        breakdown_specs = (
            ("correct_independent", "درست — مستقل", "segment-independent"),
            ("correct_assisted", "درست — با کمک", "segment-assisted"),
            ("partially_correct", "تا حدی درست", "segment-partial"),
            ("incorrect", "نادرست", "segment-incorrect"),
            ("revealed", "با نمایش پاسخ", "segment-revealed"),
            ("skipped", "بدون پاسخ", "segment-skipped"),
            ("unavailable", "در دسترس نبود", "segment-unavailable"),
        )
        breakdown_total = sum(breakdown[key] for key, _, _ in breakdown_specs)
        for key, label, css_class in breakdown_specs:
            count = breakdown[key]
            breakdown_rows.append({
                "label": label,
                "count": count,
                "percent": round(100 * count / breakdown_total),
                "css_class": css_class,
            })
    context["breakdown_rows"] = breakdown_rows
    context["breakdown_total"] = breakdown_total if breakdown else 0

    week_chart = []
    for day in context["week"]:
        total = day["attempts"] + day["observations"] + day["sessions"]
        week_chart.append({**day, "total": total})
    week_max = max((day["total"] for day in week_chart), default=0) or 1
    for day in week_chart:
        day["height_percent"] = round(100 * day["total"] / week_max)
    context["week_chart"] = week_chart

    if wants_partial(request):
        return partial_json(
            request, template="curriculum/_progress_body.html", context=context,
            title="پیشرفت", nav_key="progress",
        )
    return render(request, "curriculum/progress.html", context)


@login_required
def weekly_report(request, level=None):
    """Deterministic 7-day report from the ledger; no invented time or scores."""
    level = (level or level_for_request(request)).upper()
    try:
        profile = get_profile(level)
    except ValueError:
        level = level_for_request(request)
        profile = get_profile(level)
    context = weekly_report_data(request.user, level)
    context["course_level"] = level
    context["course_label"] = profile.label_fa
    context["ai_available"] = ai_services.available()
    if wants_partial(request):
        return partial_json(
            request, template="curriculum/_weekly_report_body.html", context=context,
            title="گزارش هفتگی", nav_key="progress",
        )
    return render(request, "curriculum/weekly_report.html", context)


@login_required
def monthly_report(request, level=None):
    """30-day cumulative assessment (assessment items only, practice excluded)."""
    level = (level or level_for_request(request)).upper()
    try:
        profile = get_profile(level)
    except ValueError:
        level = level_for_request(request)
        profile = get_profile(level)
    context = monthly_report_data(request.user, level=level)
    context["course_level"] = level
    context["course_label"] = profile.label_fa
    if wants_partial(request):
        return partial_json(
            request, template="curriculum/_monthly_report_body.html", context=context,
            title="ارزیابی تجمعی", nav_key="progress",
        )
    return render(request, "curriculum/monthly_report.html", context)


def _path_page(request, level):
    profile = get_profile(level)
    if request.GET.get("archive") == "1":
        context = starten_path_data(request.user, level)
    else:
        lessons = list(course_lessons(level).select_related("unit").order_by("unit__order"))
        a1_course.progress(request.user, lessons)
        complete = {lesson.unit.order for lesson in lessons if lesson.study["done"]}
        context = {
            **starten_archive_unlocks(request.user, lessons),
            "lessons": lessons, "a1_course_map": True, "a1_review": a1_course.review_status(request.user),
            "a1_completed": len(complete), "a1_first_four": set(range(1, 5)) <= complete,
            "a1_all": set(range(1, 13)) <= complete,
        }
    context["course_level"] = level
    context["course_label"] = profile.label_fa
    if wants_partial(request):
        return partial_json(
            request, template="curriculum/_starten_path_body.html", context=context,
            title=f"نقشهٔ {level}", nav_key="courses",
        )
    return render(request, "curriculum/starten_path.html", context)


@login_required
def starten_path(request):
    """Twelve A1 course lessons and the archived nightly route."""
    return _path_page(request, "A1")


@login_required
def course_path(request, level):
    try:
        profile = get_profile(level.upper())
    except ValueError:
        raise Http404("دوره پیدا نشد.") from None
    return _path_page(request, profile.level)


@login_required
def courses(request):
    context = course_tree_data(request.user)
    if wants_partial(request):
        return partial_json(
            request, template="curriculum/_courses_body.html", context=context,
            title="درس‌ها", nav_key="courses",
        )
    return render(request, "curriculum/courses.html", context)


@login_required
def lesson_detail(request, slug):
    lesson = published_lesson(slug)
    if lesson is None:
        raise Http404("درس پیدا نشد.")
    if (lesson.unit.course.slug == get_profile(lesson.level or "A1").course_slug
            and lesson.unit.order in topics_for(lesson.level or "A1")
            and request.GET.get("archive") != "1"):
        context = a1_views.lesson_context(request.user, lesson, "vocabulary")
        return a1_views._render(request, context, "curriculum/_a1_lesson.html", lesson.title_fa)
    data = lesson_detail_data(request.user, slug, lesson=lesson)
    context = {
        "lesson": lesson,
        "objectives": data["objectives"],
        "prerequisites": data["prerequisites"],
        "key_vocab": data["key_vocab"],
        "structure": data["structure"],
        "existing_session": data["existing_session"],
        "nights": data["nights"],
        "next_night": data["next_night"],
        "ai_available": ai_services.available(),
    }
    if wants_partial(request):
        return partial_json(
            request, template="curriculum/_lesson_detail_body.html", context=context,
            title=data["lesson"].title_fa, nav_key="courses",
        )
    return render(request, "curriculum/lesson_detail.html", context)


@login_required
@require_POST
def lesson_start(request, slug):
    lesson = get_object_or_404(Lesson, slug=slug, status=ContentStatus.PUBLISHED)
    try:
        session, created = start_lesson_session(user=request.user, lesson=lesson)
    except ServiceError as exc:
        messages.error(request, exc.message_fa)
        return redirect("curriculum:lesson_detail", slug=slug)
    if not created:
        messages.info(request, "جلسهٔ نیمه‌تمام همین درس را ادامه دادی.")
    return redirect("learning:runner", session_id=session.id)
