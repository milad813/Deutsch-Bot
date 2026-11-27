"""Session runner views — thin wrappers over the command services.

Every mutation is a POST (spec 21.3); GET renders the server snapshot only.
Ownership is enforced inside the services (AC24).
"""
import json
import uuid

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.api.partials import partial_json, wants_partial
from apps.ai import services as ai_services
from apps.curriculum.models import ContentStatus, Lesson

from . import services as learning_services
from . import tutor as tutor_services
from .services import NotFoundError, ServiceError, get_snapshot


@login_required
def runner(request, session_id):
    try:
        snapshot = get_snapshot(user=request.user, session_id=session_id)
    except NotFoundError:
        # Ownership probes stay indistinguishable from missing pages (AC24).
        raise Http404 from None
    # Fresh idempotency key per rendered form; duplicate submits with the
    # same key return the original evaluation (AC09).
    context = {
        "snapshot": snapshot,
        "idempotency_key": uuid.uuid4().hex,
        "ai_available": ai_services.available(),
    }
    if wants_partial(request):
        return partial_json(
            request, template="learning/_runner_body.html", context=context,
            title="جلسهٔ تمرین", nav_key="runner",
        )
    return render(request, "learning/runner.html", context)


def _runner_redirect(session_id):
    return redirect("learning:runner", session_id=session_id)


@login_required
@require_POST
def present(request, session_id, order):
    try:
        learning_services.present_activity(user=request.user, session_id=session_id, order=order)
    except ServiceError as exc:
        messages.error(request, exc.message_fa)
    return _runner_redirect(session_id)


@login_required
@require_POST
def submit(request, session_id, order):
    presentation_id = request.POST.get("presentation_id", "")
    idempotency_key = request.POST.get("idempotency_key", "")
    answer_type = request.POST.get("answer_type", "text")
    if answer_type == "option":
        answer = {"type": "option", "option_id": request.POST.get("option_id", "")}
    elif answer_type == "tokens":
        fallback = request.POST.get("token_order_fallback")
        if fallback is not None:
            try:
                answer = learning_services.token_order_from_positions(
                    user=request.user,
                    session_id=session_id,
                    order=order,
                    presentation_id=presentation_id,
                    raw=fallback,
                )
            except ServiceError as exc:
                messages.error(request, exc.message_fa)
                return _runner_redirect(session_id)
        else:
            raw = request.POST.get("token_order", "")
            answer = {"type": "tokens", "order": [value.strip() for value in raw.split(",") if value.strip()]}
    else:
        answer = {"type": "text", "value": request.POST.get("answer", "")}
    help_flags = {
        "hint": request.POST.get("used_hint") == "1",
        "revealed": request.POST.get("reveal") == "1",
        "transcript_shown": request.POST.get("used_transcript") == "1",
    }
    try:
        learning_services.submit_attempt(
            user=request.user,
            session_id=session_id,
            order=order,
            presentation_id=presentation_id,
            idempotency_key=idempotency_key,
            answer=answer,
            help_flags=help_flags,
        )
    except ServiceError as exc:
        messages.error(request, exc.message_fa)
    return _runner_redirect(session_id)


@login_required
@require_POST
def hint(request, session_id, order):
    """Show the next authored hint (AC04) — recorded as flow, graded assisted."""
    try:
        learning_services.request_hint(user=request.user, session_id=session_id, order=order)
    except ServiceError as exc:
        messages.error(request, exc.message_fa)
    return _runner_redirect(session_id)


@login_required
@require_POST
def observe(request, session_id, order):
    try:
        raw = request.POST.get("payload", "")
        payload = _parse_observe_payload(raw)
        learning_services.observe_activity(user=request.user, session_id=session_id, order=order, payload=payload)
    except (ServiceError, json.JSONDecodeError) as exc:
        messages.error(request, getattr(exc, "message_fa", "درخواست نامعتبر بود."))
    return _runner_redirect(session_id)


# Observation payloads are pure confirmation flags — anything else the client
# sends is dropped, never stored.
_OBSERVE_ALLOWED_KEYS = {"confirmed_ready"}
_OBSERVE_MAX_RAW_LEN = 200


def _parse_observe_payload(raw: str) -> dict:
    if not raw:
        return {}
    if len(raw) > _OBSERVE_MAX_RAW_LEN:
        return {}
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return {}
    if not isinstance(payload, dict):
        return {}
    if set(payload) - _OBSERVE_ALLOWED_KEYS or not all(isinstance(v, bool) for v in payload.values()):
        return {}
    return payload


@login_required
@require_POST
def unavailable(request, session_id, order):
    try:
        learning_services.mark_unavailable(user=request.user, session_id=session_id, order=order)
    except ServiceError as exc:
        messages.error(request, exc.message_fa)
    return _runner_redirect(session_id)


@login_required
@require_POST
def advance(request, session_id):
    try:
        learning_services.advance(user=request.user, session_id=session_id)
    except ServiceError as exc:
        messages.error(request, exc.message_fa)
    return _runner_redirect(session_id)


@login_required
@require_POST
def pause(request, session_id):
    try:
        learning_services.pause(user=request.user, session_id=session_id)
    except ServiceError as exc:
        messages.error(request, exc.message_fa)
    return _runner_redirect(session_id)


@login_required
@require_POST
def resume(request, session_id):
    try:
        learning_services.resume(user=request.user, session_id=session_id)
    except ServiceError as exc:
        messages.error(request, exc.message_fa)
    return _runner_redirect(session_id)


@login_required
@require_POST
def cancel(request, session_id):
    try:
        learning_services.cancel(user=request.user, session_id=session_id)
    except ServiceError as exc:
        messages.error(request, exc.message_fa)
        return _runner_redirect(session_id)
    messages.info(request, "جلسه لغو شد؛ کارهای انجام‌شده محفوظ ماند.")
    return redirect("curriculum:today")


@login_required
@require_POST
def finish(request, session_id):
    try:
        learning_services.finish(
            user=request.user, session_id=session_id, force=request.POST.get("force") == "1"
        )
    except ServiceError as exc:
        messages.error(request, exc.message_fa)
    return _runner_redirect(session_id)


@login_required
@require_POST
def a1_exam_start(request):
    try:
        session, created = tutor_services.start_a1_exam(user=request.user)
    except ServiceError as exc:
        messages.error(request, exc.message_fa)
        return redirect("curriculum:starten_path")
    if not created:
        messages.info(request, "یک جلسهٔ باز داشتی؛ همان را ادامه دادی.")
    return _runner_redirect(session.id)


@login_required
@require_POST
def start_night(request, slug, night_number):
    lesson = get_object_or_404(Lesson, slug=slug, status=ContentStatus.PUBLISHED)
    try:
        session, created = tutor_services.start_night_session(
            user=request.user, lesson=lesson, night_number=night_number
        )
    except ServiceError as exc:
        messages.error(request, exc.message_fa)
        return redirect("curriculum:today")
    if not created:
        messages.info(request, "جلسهٔ باز همین درس را ادامه دادی.")
    return _runner_redirect(session.id)
