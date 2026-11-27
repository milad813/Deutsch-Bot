import json
from functools import wraps

from django.conf import settings

from .responses import error_response


def api_login_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return error_response("auth_required", "برای ادامه وارد شوید.", status=401)
        return view(request, *args, **kwargs)

    return wrapper


def api_methods(*allowed):
    def decorator(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            if request.method not in allowed:
                return error_response("method_not_allowed", "این روش درخواست مجاز نیست.", status=405)
            return view(request, *args, **kwargs)

        return wrapper

    return decorator


def api_rate_limit(scope, *, setting_name):
    """Reject bursts above the configured limit for this user/IP.

    The policy is read at call time from ``setting_name`` (a dict with
    ``limit`` and ``window`` seconds), so tests and deployments can tune it
    without touching the decorator.
    """

    def decorator(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            policy = getattr(settings, setting_name, None)
            if policy:
                from apps.accounts import throttle

                if getattr(request.user, "is_authenticated", False):
                    who = f"user:{request.user.pk}"
                else:
                    who = throttle.identifier_for(request)
                if throttle.too_many(scope, who, **policy):
                    return error_response(
                        "rate_limited",
                        "درخواست‌هایت زیاد شده؛ چند لحظه بعد دوباره تلاش کن.",
                        status=429,
                    )
                throttle.record(scope, who, window=policy["window"])
            return view(request, *args, **kwargs)

        return wrapper

    return decorator


def json_body(request) -> dict:
    if not request.body:
        return {}
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ValueError("بدنهٔ JSON معتبر نیست.")
    if not isinstance(payload, dict):
        raise ValueError("بدنهٔ JSON باید یک شیء باشد.")
    return payload
