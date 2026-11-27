"""Placement views (optional, single page, server-graded)."""
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .models import PlacementResult
from .services import build_questions, grade_answers, recommend_lesson


@login_required
@require_http_methods(["GET", "POST"])
def test(request):
    questions = build_questions()
    if request.method == "POST":
        score, answers = grade_answers(questions, request.POST)
        result = PlacementResult.objects.create(
            user=request.user,
            score=score,
            total=len(questions),
            answers=answers,
            recommended_lesson=recommend_lesson(score),
        )
        return redirect("placement:result", result_id=result.id)
    return render(request, "placement/test.html", {"questions": questions})


@login_required
def result(request, result_id):
    row = PlacementResult.objects.filter(pk=result_id, user=request.user).select_related("recommended_lesson").first()
    if row is None:
        return redirect("placement:test")
    return render(request, "placement/result.html", {"result": row})
