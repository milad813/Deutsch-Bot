"""Learner pages and session entry points for the twelve-lesson A1 course."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST

from apps.ai import services as ai_services
from apps.api.partials import partial_json, wants_partial
from apps.curriculum.content.level_topics import topics_for
from apps.curriculum.levels import PROFILES, get_profile
from apps.learning import a1_course
from apps.learning.a1_questions import grammar_question_counts, normalize
from apps.learning.session_state import NotFoundError
from apps.speaking.missions import mission_slug

from .models import ContentStatus, Lesson

STUDY_ACTIONS = {"vocab", "vocab-path", "grammar", "grammar-extra", "vocab-repair"}


def get_lesson(slug):
    lesson = get_object_or_404(
        Lesson.objects.filter(
            status=ContentStatus.PUBLISHED,
            unit__course__slug__in=[profile.course_slug for profile in PROFILES.values()],
        ).select_related("unit"),
        slug=slug,
    )
    if lesson.unit.order not in topics_for(lesson.level or "A1"):
        raise Http404("درس پیدا نشد.")
    return lesson


def lesson_context(user, lesson, section=""):
    from apps.learning import pilot, pilot_flow

    if pilot.is_enabled(lesson):
        pilot_flow.progress_snapshot(user, lesson)
    else:
        a1_course.progress(user, [lesson])
    prefix = lesson.slug + ":"
    completed, running = lesson.study["completed"], lesson.study["running"]

    def row(action, part, initial):
        key = f"{prefix}{action}:{part}"
        return {
            "part": part, "done": key in completed, "running": key in running,
            "label": "ادامه" if key in running else "تمرین دوباره" if key in completed else initial,
        }

    word_count = lesson.study["words"]
    path = a1_course.vocabulary_path(lesson, word_count) if section == "vocabulary" else None
    topics = []
    if section == "grammar":
        for topic in topics_for(lesson.level or "A1")[lesson.unit.order]:
            main_count, extra_count = grammar_question_counts(topic)
            topics.append({
                **row("grammar", topic.key, "شروع درسنامه"), "topic": topic,
                "extra_running": f"{prefix}grammar-extra:{topic.key}" in running,
                "main_count": main_count, "extra_count": extra_count,
            })
    tasks = list(lesson.speaking_tasks.filter(status=ContentStatus.PUBLISHED))
    mission = next((task for task in tasks if task.slug == mission_slug(lesson.slug)), tasks[0] if tasks else None)
    pilot_info = None
    if pilot.is_enabled(lesson):
        content = pilot.content_for(lesson) or {}
        study = lesson.study
        delayed = study.get("delayed", {})
        due = next((key for key, window in delayed.items() if window.get("due")), None)
        pilot_info = {
            "enabled": True,
            "content": content,
            "study": study,
            "checkpoint_achieved": bool(study.get("checkpoint_achieved")),
            "needs_support": bool(study.get("needs_support")),
            "due_probe": due,
            "objectives": study.get("objective_progress") or [],
        }
    return {
        "lesson": lesson, "section": section, "path": path, "topics": topics,
        "pilot": pilot_info,
        "quiz": {"ready": bool(lesson.study["words"]), "running": f"{prefix}vocab-quiz:" in running},
        "repair_running": f"{prefix}vocab-repair:review" in running,
        "mission": mission,
        "speaking_tasks": [task for task in tasks if task != mission],
        "ai_available": ai_services.available(),
        "has_archive": lesson.nights.exists(),
        "course_level": lesson.level or "A1",
        "course_label": get_profile(lesson.level or "A1").label_fa,
    }


def _render(request, context, body, title):
    if wants_partial(request):
        return partial_json(request, template=body, context=context, title=title, nav_key="courses")
    return render(request, "curriculum/a1_section.html", {**context, "a1_body": body})


@login_required
@require_GET
def section(request, slug, section):
    if section not in {"vocabulary", "grammar"}:
        raise Http404
    lesson = get_lesson(slug)
    return _render(request, lesson_context(request.user, lesson, section), "curriculum/_a1_lesson.html", lesson.title_fa)


@login_required
@require_GET
def word_list(request, slug):
    lesson = get_lesson(slug)
    entries = a1_course.entries_for(lesson)
    query = request.GET.get("q", "").strip()[:150]
    needle = normalize(query)
    if needle:
        entries = [entry for entry in entries if any(
            needle in normalize(text) for text in (entry.spoken_german, entry.meaning_fa, entry.meaning_en, entry.plural)
        )]
    return _render(request, {"lesson": lesson, "entries": entries, "query": query},
                   "curriculum/_a1_words.html", "واژه‌نامهٔ درس")


def _start(request, *, action, lesson=None, part=""):
    try:
        session = a1_course.start(request.user, action=action, lesson=lesson, part=part)
    except NotFoundError as exc:
        raise Http404(exc.message_fa) from None
    if session:
        return redirect("learning:runner", session_id=session.pk)
    if lesson:
        messages.info(request, "واژه‌ای برای این آزمون پیدا نشد.")
        return redirect("curriculum:a1_section", slug=lesson.slug, section="vocabulary")
    messages.info(request, "در حال حاضر مروری موعددار نیست.")
    return redirect("curriculum:starten_path")


@login_required
@require_POST
def study_start(request, slug, action, part):
    if action not in STUDY_ACTIONS:
        raise Http404
    return _start(request, action=action, lesson=get_lesson(slug), part=part)


@login_required
@require_POST
def quiz_start(request, slug):
    return _start(request, action="vocab-quiz", lesson=get_lesson(slug))


@login_required
@require_POST
def review_start(request):
    return _start(request, action="review")

@login_required
@require_POST
def pilot_start(request, slug, purpose):
    from apps.learning import pilot, pilot_flow

    lesson = get_lesson(slug)
    if not pilot.is_enabled(lesson):
        raise Http404
    if purpose not in pilot_flow.ACTION_PURPOSES and purpose != "pilot-checkpoint":
        raise Http404
    action = "pilot-checkpoint" if purpose == "pilot-checkpoint" else purpose
    try:
        session, resumed = pilot_flow.start(request.user, lesson=lesson, purpose=action)
    except Exception as exc:  # ServiceError
        from apps.learning.services import ServiceError

        if isinstance(exc, ServiceError):
            messages.error(request, exc.message_fa)
            return redirect("curriculum:a1_section", slug=slug, section="vocabulary")
        raise
    return redirect("learning:runner", session_id=session.pk)


@login_required
def pilot_summary(request, slug):
    """Persian evidence report for the pilot lesson (what was practised/demonstrated)."""
    from apps.learning import pilot, pilot_flow

    lesson = get_lesson(slug)
    if not pilot.is_enabled(lesson):
        raise Http404
    study = pilot_flow.progress_snapshot(request.user, lesson)
    return render(request, "curriculum/_pilot_report.html" if wants_partial(request) else "curriculum/pilot_report.html", {
        "lesson": lesson, "study": study, "objectives": study.get("objective_progress") or [],
        "delayed": study.get("delayed", {}),
    })
