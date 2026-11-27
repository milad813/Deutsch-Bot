import json
import uuid

from django.template.loader import render_to_string
from django.urls import reverse
from django.views.decorators.csrf import csrf_protect

from apps.curriculum.models import ContentStatus, Lesson
from apps.ai import services as ai_services
from apps.learning import services as learning_services
from apps.learning.models import SessionMode
from apps.mistakes import services as mistake_services

from .decorators import api_login_required, api_methods, api_rate_limit, json_body
from .responses import error_response, ok_response


def _service_error(exc):
    return error_response(
        getattr(exc, "code", "service_error"),
        getattr(exc, "message_fa", str(exc)),
        status=getattr(exc, "status", 400),
    )


def _runner_response(request, session_id, *, data=None, message_fa=None, redirect=None):
    snapshot = learning_services.get_snapshot(user=request.user, session_id=session_id)
    html = render_to_string(
        "learning/_runner_body.html",
        {"snapshot": snapshot, "idempotency_key": uuid.uuid4().hex,
         "ai_available": ai_services.available()},
        request=request,
    )
    return ok_response(
        {"snapshot": snapshot, **(data or {})},
        message_fa=message_fa,
        redirect=redirect,
        html=html,
        title="جلسهٔ تمرین",
        nav_key="runner",
    )


def _observation_payload(value):
    if not isinstance(value, dict):
        return {}
    if set(value) - {"confirmed_ready"} or not all(isinstance(item, bool) for item in value.values()):
        return {}
    if len(json.dumps(value, ensure_ascii=False)) > 200:
        return {}
    return value


@api_methods("POST")
@api_login_required
@csrf_protect
def start(request):
    try:
        body = json_body(request)
    except ValueError as exc:
        return error_response("invalid", str(exc), status=422)

    mode = body.get("mode", "lesson")
    try:
        if mode == SessionMode.LESSON:
            slug = body.get("lesson", "")
            if not isinstance(slug, str):
                return error_response("invalid", "شناسهٔ درس نامعتبر است.", status=422)
            lesson = Lesson.objects.filter(slug=slug, status=ContentStatus.PUBLISHED).first()
            if lesson is None:
                return error_response("not_found", "درس پیدا نشد.", status=404)
            session, created = learning_services.start_lesson_session(user=request.user, lesson=lesson)
        elif mode == SessionMode.REVIEW:
            session, created = learning_services.start_review_session(user=request.user)
        elif mode == SessionMode.REMEDIATION:
            session, created = mistake_services.start_remediation_session(request.user)
            if session is None:
                return ok_response(
                    {},
                    message_fa="فعلاً خطایی برای تمرین آماده نیست.",
                    redirect=None,
                )
        else:
            return error_response("invalid", "حالت جلسه نامعتبر است.", status=422)
    except learning_services.ServiceError as exc:
        return _service_error(exc)

    return _runner_response(
        request,
        session.id,
        data={"session_id": str(session.id), "created": created},
        message_fa="جلسهٔ نیمه‌تمام را ادامه دادی." if not created else None,
        redirect=reverse("learning:runner", args=[session.id]),
    )


@api_methods("GET")
@api_login_required
def snapshot(request, session_id):
    try:
        data = learning_services.get_snapshot(user=request.user, session_id=session_id)
    except learning_services.ServiceError as exc:
        return _service_error(exc)
    return ok_response({"snapshot": data})


@api_methods("POST")
@api_login_required
@csrf_protect
def present(request, session_id, order):
    try:
        learning_services.present_activity(user=request.user, session_id=session_id, order=order)
    except learning_services.ServiceError as exc:
        return _service_error(exc)
    return _runner_response(request, session_id)


@api_methods("POST")
@api_login_required
@api_rate_limit("attempt", setting_name="API_ATTEMPT_THROTTLE")
@csrf_protect
def attempt(request, session_id, order):
    try:
        body = json_body(request)
    except ValueError as exc:
        return error_response("invalid", str(exc), status=422)

    presentation_id = body.get("presentation_id", "")
    idempotency_key = body.get("idempotency_key", "")
    answer = body.get("answer")
    if (
        not isinstance(presentation_id, str)
        or not isinstance(idempotency_key, str)
        or not isinstance(answer, dict)
        or any(not isinstance(body.get(key, False), bool) for key in ("used_hint", "revealed", "used_transcript"))
    ):
        return error_response("invalid", "دادهٔ ارسال پاسخ نامعتبر است.", status=422)

    try:
        learning_services.submit_attempt(
            user=request.user,
            session_id=session_id,
            order=order,
            presentation_id=presentation_id,
            idempotency_key=idempotency_key,
            answer=answer,
            help_flags={
                "hint": body.get("used_hint", False),
                "revealed": body.get("revealed", False),
                "transcript_shown": body.get("used_transcript", False),
            },
        )
    except learning_services.ServiceError as exc:
        return _service_error(exc)
    return _runner_response(request, session_id)


@api_methods("POST")
@api_login_required
@csrf_protect
def hint(request, session_id, order):
    try:
        learning_services.request_hint(user=request.user, session_id=session_id, order=order)
    except learning_services.ServiceError as exc:
        return _service_error(exc)
    return _runner_response(request, session_id)


@api_methods("POST")
@api_login_required
@csrf_protect
def observe(request, session_id, order):
    try:
        body = json_body(request)
    except ValueError as exc:
        return error_response("invalid", str(exc), status=422)
    try:
        learning_services.observe_activity(
            user=request.user,
            session_id=session_id,
            order=order,
            payload=_observation_payload(body.get("payload")),
        )
    except learning_services.ServiceError as exc:
        return _service_error(exc)
    return _runner_response(request, session_id)


@api_methods("POST")
@api_login_required
@csrf_protect
def unavailable(request, session_id, order):
    try:
        learning_services.mark_unavailable(user=request.user, session_id=session_id, order=order)
    except learning_services.ServiceError as exc:
        return _service_error(exc)
    return _runner_response(request, session_id)


@api_methods("POST")
@api_login_required
@csrf_protect
def advance(request, session_id):
    try:
        learning_services.advance(user=request.user, session_id=session_id)
    except learning_services.ServiceError as exc:
        return _service_error(exc)
    return _runner_response(request, session_id)


@api_methods("POST")
@api_login_required
@csrf_protect
def pause(request, session_id):
    try:
        learning_services.pause(user=request.user, session_id=session_id)
    except learning_services.ServiceError as exc:
        return _service_error(exc)
    return _runner_response(request, session_id)


@api_methods("POST")
@api_login_required
@csrf_protect
def resume(request, session_id):
    try:
        learning_services.resume(user=request.user, session_id=session_id)
    except learning_services.ServiceError as exc:
        return _service_error(exc)
    return _runner_response(request, session_id)


@api_methods("POST")
@api_login_required
@csrf_protect
def cancel(request, session_id):
    try:
        learning_services.cancel(user=request.user, session_id=session_id)
    except learning_services.ServiceError as exc:
        return _service_error(exc)
    return ok_response(
        {},
        message_fa="جلسه لغو شد؛ کارهای انجام‌شده محفوظ ماند.",
        redirect=reverse("curriculum:today"),
    )


@api_methods("POST")
@api_login_required
@csrf_protect
def finish(request, session_id):
    try:
        body = json_body(request)
    except ValueError as exc:
        return error_response("invalid", str(exc), status=422)
    if not isinstance(body.get("force", False), bool):
        return error_response("invalid", "مقدار پایان جلسه نامعتبر است.", status=422)
    try:
        learning_services.finish(
            user=request.user,
            session_id=session_id,
            force=body.get("force", False),
        )
    except learning_services.ServiceError as exc:
        return _service_error(exc)
    return _runner_response(request, session_id)
