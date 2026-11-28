"""Grammar reference pages (spec 14.3)."""
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from apps.api.partials import partial_json, wants_partial
from apps.curriculum.models import ContentStatus

from .models import GrammarNote


@login_required
def index(request):
    notes = (
        GrammarNote.objects.filter(status=ContentStatus.PUBLISHED)
        .select_related("lesson")
        .order_by("order", "title_fa")
    )
    query = request.GET.get("q", "").strip()[:100]
    if query:
        notes = notes.filter(Q(title_fa__icontains=query) | Q(summary_fa__icontains=query) | Q(body_fa__icontains=query))
    context = {"notes": notes, "query": query}
    if wants_partial(request):
        return partial_json(
            request, template="grammar/_list_body.html", context=context, title="گرامر", nav_key="grammar"
        )
    return render(request, "grammar/list.html", context)


@login_required
def detail(request, slug):
    note = get_object_or_404(GrammarNote, slug=slug, status=ContentStatus.PUBLISHED)
    context = {"note": note}
    if wants_partial(request):
        return partial_json(
            request, template="grammar/_detail_body.html", context=context, title=note.title_fa, nav_key="grammar"
        )
    return render(request, "grammar/detail.html", context)
