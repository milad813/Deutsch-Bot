"""Reviews queue page, review-session start, and personal card controls (spec 12)."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from apps.api.partials import partial_json, wants_partial
from apps.api.responses import ok_response
from apps.learning.a1_course import review_status
from apps.learning.models import SessionState
from apps.learning.services import ServiceError, prepare_activity, start_review_session

from . import services
from .models import ReviewCard, ReviewCardState
from .selectors import review_queue_data


def _is_json_request(request) -> bool:
    return (
        request.content_type == "application/json"
        or request.headers.get("X-Requested-With") == "XMLHttpRequest"
    )


def _next_url(request) -> str:
    candidate = request.GET.get("next") or request.POST.get("next")
    if candidate and url_has_allowed_host_and_scheme(
        candidate,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return candidate
    return reverse("reviews:queue")


def _response(request, *, changed: int, message: str):
    next_url = _next_url(request)
    if _is_json_request(request):
        return ok_response({"changed": changed}, message_fa=message, redirect=next_url)
    messages.success(request, message)
    return redirect(next_url)


@login_required
def queue(request):
    data = review_queue_data(request.user, request.GET.get("direction"))
    review = review_status(request.user)
    context = {
        "a1_review": review if review["due"] or review["running"] or review["next_due"] else None,
        "items": data["items"],
        "total_due": data["total_due"],
        "recognition_count": data["recognition_count"],
        "production_count": data["production_count"],
        "direction": data["direction"],
        "retention_checks": data["retention_checks"],
    }
    if wants_partial(request):
        return partial_json(
            request, template="reviews/_queue_body.html", context=context,
            title="صف مرور", nav_key="reviews",
        )
    return render(request, "reviews/queue.html", context)


@login_required
@require_POST
def start(request):
    try:
        session, created = start_review_session(user=request.user)
        if session.state == SessionState.ACTIVE:
            prepare_activity(user=request.user, session_id=session.id, activity=session.current_activity, finalize=False)
    except ServiceError as exc:
        messages.error(request, exc.message_fa)
        return redirect("reviews:queue")
    if not created:
        messages.info(request, "جلسهٔ مرور نیمه‌تمام را ادامه دادی.")
    return redirect("learning:runner", session_id=session.id)


@login_required
@require_POST
def card_known(request, card_id):
    card = get_object_or_404(ReviewCard, pk=card_id, user=request.user)
    changed = 0 if card.state == ReviewCardState.SUSPENDED else services.suspend_cards(request.user, [card])
    return _response(
        request,
        changed=changed,
        message="کارت به‌عنوان آموخته علامت خورد و از صف خارج شد."
        if changed
        else "این کارت از قبل معلق بود.",
    )


@login_required
@require_POST
def card_reset(request, card_id):
    card = get_object_or_404(ReviewCard, pk=card_id, user=request.user)
    changed = services.reset_cards(request.user, [card]) if card.state == ReviewCardState.SUSPENDED else 0
    return _response(
        request,
        changed=changed,
        message="کارت به صف مرور برگشت." if changed else "این کارت معلق نبود.",
    )
