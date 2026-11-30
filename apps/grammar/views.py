"""Grammar reference hub: 46 authored course topics + editorial notes."""
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET

from apps.api.partials import partial_json, wants_partial
from apps.grammar.models import GrammarNote

from . import selectors


def _lesson_number(raw):
    try:
        number = int(raw)
    except (TypeError, ValueError):
        return None
    return number if number in selectors.TOPICS else None


@login_required
@require_GET
def index(request):
    query = request.GET.get("q", "").strip()[:100]
    lesson = _lesson_number(request.GET.get("lesson", ""))
    rows = selectors.groups(lesson=lesson, query=query)
    context = {
        "rows": rows,
        "query": query,
        "lesson": lesson,
        "total": sum(len(row["topics"]) for row in rows),
        "lesson_titles": selectors.LESSON_TITLES,
    }
    if wants_partial(request):
        return partial_json(
            request, template="grammar/_list_body.html", context=context, title="گرامر", nav_key="grammar"
        )
    return render(request, "grammar/list.html", context)


@login_required
@require_GET
def detail(request, slug):
    context = selectors.topic_context(slug)
    if context is None:
        note = GrammarNote.objects.filter(slug=slug, status="published").first()
        topic_key = note.topic_key if note is not None else None
        context = selectors.topic_context(topic_key) if topic_key else None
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
