"""JSON endpoints for the AI connection and features."""
from django.urls import reverse
from django.views.decorators.csrf import csrf_protect

from apps.api.decorators import api_login_required, api_methods, api_rate_limit, json_body
from apps.api.responses import error_response, ok_response

from . import services
from .exceptions import AIError
from .forms import AIConfigurationForm


def _admin_or_error(request):
    if not request.user.is_admin_role:
        return error_response("forbidden", "این تنظیمات فقط برای مدیر است.", status=403)
    return None


def _connection_data(config) -> dict:
    return {
        "base_url": config.base_url,
        "model": config.model,
        "fast_model": config.fast_model,
        "deep_model": config.deep_model,
        "enabled": config.enabled,
        "has_key": config.has_key,
        "key_mask": f"••••{config.key_last4}" if config.key_last4 else "",
        "daily_limit": config.daily_limit,
        "timeout_seconds": config.timeout_seconds,
        "last_check_at": config.last_check_at,
        "last_check_ok": config.last_check_ok,
        "last_check_message_fa": config.last_check_message_fa,
    }


@api_methods("GET", "POST")
@api_login_required
def connection(request):
    denied = _admin_or_error(request)
    if denied:
        return denied
    config = services.config()
    if request.method == "GET":
        return ok_response(_connection_data(config))
    return _connection_update(request, config)


@csrf_protect
def _connection_update(request, config):
    try:
        payload = json_body(request)
    except ValueError as exc:
        return error_response("invalid", str(exc), status=422)
    form = AIConfigurationForm(payload, config=config)
    if not form.is_valid():
        return error_response(
            "invalid",
            "تنظیمات هوش مصنوعی معتبر نیست.",
            status=422,
            field_errors={key: [str(error) for error in errors] for key, errors in form.errors.items()},
        )
    form.save(request.user)
    return ok_response(
        _connection_data(config),
        message_fa="اتصال هوش مصنوعی ذخیره شد.",
        redirect=reverse("settings"),
    )


@api_methods("GET")
@api_login_required
def status(request):
    return ok_response(services.status_payload(request.user))


@api_methods("POST")
@api_login_required
@csrf_protect
def test_connection(request):
    denied = _admin_or_error(request)
    if denied:
        return denied
    try:
        result = services.test_connection(request.user)
    except AIError as exc:
        return error_response(exc.code, exc.message_fa, status=exc.status)
    return ok_response(result, message_fa="اتصال برقرار است.")


def _feature_error(exc: AIError):
    return error_response(exc.code, exc.message_fa, status=exc.status)


@api_methods("POST")
@api_login_required
@csrf_protect
@api_rate_limit("ai", setting_name="AI_REQUEST_THROTTLE")
def explain(request):
    try:
        payload = json_body(request)
        data = services.explain_attempt(request.user, payload.get("activity_id"))
    except ValueError as exc:
        return error_response("invalid", str(exc), status=422)
    except AIError as exc:
        return _feature_error(exc)
    return ok_response(data)


@api_methods("POST")
@api_login_required
@csrf_protect
@api_rate_limit("ai", setting_name="AI_REQUEST_THROTTLE")
def writing(request):
    try:
        payload = json_body(request)
        data = services.writing_feedback(request.user, payload.get("activity_id"))
    except ValueError as exc:
        return error_response("invalid", str(exc), status=422)
    except AIError as exc:
        return _feature_error(exc)
    return ok_response(data)


@api_methods("POST")
@api_login_required
@csrf_protect
@api_rate_limit("ai", setting_name="AI_REQUEST_THROTTLE")
def ask(request):
    try:
        payload = json_body(request)
        data = services.ask_tutor(
            request.user,
            context_type=payload.get("context_type", ""),
            context_id=payload.get("context_id"),
            question=payload.get("question", ""),
        )
    except ValueError as exc:
        return error_response("invalid", str(exc), status=422)
    except AIError as exc:
        return _feature_error(exc)
    return ok_response(data)


@api_methods("POST")
@api_login_required
@csrf_protect
@api_rate_limit("ai", setting_name="AI_REQUEST_THROTTLE")
def night_summary(request):
    try:
        payload = json_body(request)
        data = services.summarize_night(request.user, payload.get("session_id", ""))
    except ValueError as exc:
        return error_response("invalid", str(exc), status=422)
    except AIError as exc:
        return _feature_error(exc)
    return ok_response(data)


@api_methods("POST")
@api_login_required
@csrf_protect
@api_rate_limit("ai", setting_name="AI_REQUEST_THROTTLE")
def weekly_summary(request):
    try:
        data = services.summarize_week(request.user)
    except AIError as exc:
        return _feature_error(exc)
    return ok_response(data)


@api_methods("POST")
@api_login_required
@csrf_protect
@api_rate_limit("ai", setting_name="AI_REQUEST_THROTTLE")
def error_summary(request):
    try:
        payload = json_body(request)
        data = services.summarize_errors(request.user, payload.get("session_id", ""))
    except ValueError as exc:
        return error_response("invalid", str(exc), status=422)
    except AIError as exc:
        return _feature_error(exc)
    return ok_response(data)


@api_methods("POST")
@api_login_required
@csrf_protect
@api_rate_limit("ai", setting_name="AI_REQUEST_THROTTLE")
def drill(request):
    try:
        payload = json_body(request)
        refresh = payload.get("refresh", False)
        if not isinstance(refresh, bool):
            raise ValueError("مقدار refresh باید بولی باشد.")
        data = services.make_drill(request.user, refresh=refresh)
    except ValueError as exc:
        return error_response("invalid", str(exc), status=422)
    except AIError as exc:
        return _feature_error(exc)
    return ok_response(data)


@api_methods("POST")
@api_login_required
@csrf_protect
@api_rate_limit("ai", setting_name="AI_REQUEST_THROTTLE")
def roleplay_start(request):
    try:
        payload = json_body(request)
        slug = payload.get("lesson_slug")
        if not isinstance(slug, str) or not slug:
            raise ValueError("درس مشخص نیست.")
        data = services.start_roleplay(request.user, slug)
    except ValueError as exc:
        return error_response("invalid", str(exc), status=422)
    except AIError as exc:
        return _feature_error(exc)
    return ok_response(data)


@api_methods("POST")
@api_login_required
@csrf_protect
@api_rate_limit("ai", setting_name="AI_REQUEST_THROTTLE")
def roleplay_reply(request, conversation_id):
    try:
        payload = json_body(request)
        data = services.reply_roleplay(request.user, conversation_id, payload.get("message", ""))
    except ValueError as exc:
        return error_response("invalid", str(exc), status=422)
    except AIError as exc:
        return _feature_error(exc)
    return ok_response(data)


@api_methods("POST")
@api_login_required
@csrf_protect
@api_rate_limit("ai", setting_name="AI_REQUEST_THROTTLE")
def roleplay_finish(request, conversation_id):
    try:
        data = services.finish_roleplay(request.user, conversation_id)
    except AIError as exc:
        return _feature_error(exc)
    return ok_response(data)
