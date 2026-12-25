"""Placement views (optional, single page, server-graded)."""
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_POST

from apps.accounts.levels import level_choices, normalize_level
from apps.curriculum.models import ContentStatus

from .models import PlacementResult
from .services import build_questions, grade_answers, recommend_lesson, shuffle_options


@login_required
@require_http_methods(["GET", "POST"])
def test(request):
    level = normalize_level(request.POST.get("level") if request.method == "POST" else request.GET.get("level")) or "A1"
    questions = build_questions(level)
    if request.method == "POST" and questions:
        score, answers = grade_answers(questions, request.POST)
        result = PlacementResult.objects.create(
            user=request.user,
            score=score,
            total=len(questions),
            answers=answers,
            recommended_lesson=recommend_lesson(score, level, len(questions)),
        )
        return redirect("placement:result", result_id=result.id)
    shuffle_options(questions)
    return render(request, "placement/test.html", {
        "questions": questions, "placement_level": level, "placement_levels": level_choices(),
    })


@login_required
def result(request, result_id):
    row = PlacementResult.objects.filter(pk=result_id, user=request.user).select_related("recommended_lesson").first()
    if row is None:
        return redirect("placement:test")
    return render(request, "placement/result.html", {"result": row})


@login_required
@require_POST
@transaction.atomic
def accept(request, result_id):
    row = get_object_or_404(
        PlacementResult.objects.select_related("recommended_lesson"),
        pk=result_id, user=request.user, recommended_lesson__status=ContentStatus.PUBLISHED,
    )
    row.accepted_at = timezone.now()
    row.save(update_fields=["accepted_at"])
    request.user.preferred_level = row.recommended_lesson.level or "A1"
    request.user.has_onboarded = True
    request.user.save(update_fields=["preferred_level", "has_onboarded", "updated_at"])
    return redirect("curriculum:today")
