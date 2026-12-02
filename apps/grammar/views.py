"""Grammar reference hub: 46 authored course topics + editorial notes."""
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET

from apps.api.partials import partial_json, wants_partial
from apps.accounts.levels import level_for_request
from apps.curriculum.content.level_topics import lesson_titles_for, topics_for
from apps.curriculum.levels import get_profile
from apps.grammar.models import GrammarNote

from . import selectors


def _lesson_number(raw, level="A1"):
    try:
        number = int(raw)
    except (TypeError, ValueError):
        return None
    return number if number in topics_for(level) else None


@login_required
@require_GET
def index(request, level=None):
    level = (level or request.GET.get("level") or level_for_request(request)).upper()
    try:
        profile = get_profile(level)
    except ValueError:
        level, profile = "A1", get_profile("A1")
    query = request.GET.get("q", "").strip()[:100]
    lesson = _lesson_number(request.GET.get("lesson", ""), level)
    rows = selectors.groups(lesson=lesson, query=query, level=level)
    context = {
        "rows": rows,
        "query": query,
        "lesson": lesson,
        "total": sum(len(row["topics"]) for row in rows),
        "lesson_titles": lesson_titles_for(level),
        "course_level": level,
        "course_label": profile.label_fa,
    }
    if wants_partial(request):
        return partial_json(
            request, template="grammar/_list_body.html", context=context, title="گرامر", nav_key="grammar"
        )
    return render(request, "grammar/list.html", context)


def _topic_context_any(slug, level=None):
    candidates = [level.upper()] if level else []
    candidates += [candidate for candidate in ("A1", "A2", "B1") if candidate not in candidates]
    for candidate in candidates:
        context = selectors.topic_context(slug, candidate)
        if context is not None:
            return context
    return None


@login_required
@require_GET
def detail(request, slug, level=None):
    context = _topic_context_any(slug, level)
    if context is None:
        note = GrammarNote.objects.filter(slug=slug, status="published").first()
        topic_key = note.topic_key if note is not None else None
        context = _topic_context_any(topic_key) if topic_key else None
        if context is not None and note is not None:
            context["supplement"] = note
    if context is None:
        return redirect("grammar:index")
    if wants_partial(request):
        return partial_json(
            request, template="grammar/_detail_body.html", context=context,
            title=context["topic"].title, nav_key="grammar",
        )
    return render(request, "grammar/detail.html", context)


@login_required
@require_GET
def legacy_note(request, slug):
    note = GrammarNote.objects.filter(slug=slug, status="published").first()
    if note is not None and note.topic_key:
        return redirect("grammar:detail", slug=note.topic_key)
    return redirect("grammar:detail", slug=slug)
