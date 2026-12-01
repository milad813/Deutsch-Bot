"""Learner pages and session entry points for the twelve-lesson A1 course."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST

from apps.api.partials import partial_json, wants_partial
from apps.curriculum.content.level_topics import topics_for
from apps.curriculum.levels import PROFILES, get_profile
from apps.learning import a1_course
from apps.learning.a1_questions import grammar_question_counts, normalize
from apps.learning.session_state import NotFoundError

from .models import ContentStatus, Lesson


STUDY_ACTIONS = {"vocab", "vocab-path", "grammar", "grammar-extra"}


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
    return {
        "lesson": lesson, "section": section, "path": path, "topics": topics,
        "quiz": {"ready": bool(lesson.study["words"]), "running": f"{prefix}vocab-quiz:" in running},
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
