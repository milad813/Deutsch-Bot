"""Expose template-safe request context (timezone, navigation, debug flag)."""
from django.conf import settings

from .navigation import nav_key_for_request


def user_timezone(request):
    tz = "Asia/Tehran"
    if getattr(request, "user", None) is not None and request.user.is_authenticated:
        tz = request.user.timezone
    return {"user_timezone": tz}


def navigation(request):
    return {"nav_key": nav_key_for_request(request), "debug": settings.DEBUG}
