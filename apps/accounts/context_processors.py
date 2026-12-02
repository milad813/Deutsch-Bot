"""Expose template-safe request context (timezone, navigation, debug flag)."""
from django.conf import settings

from .levels import level_choices, level_for_request
from .navigation import nav_key_for_request


def user_timezone(request):
    tz = "Asia/Tehran"
    if getattr(request, "user", None) is not None and request.user.is_authenticated:
        tz = request.user.timezone
    return {"user_timezone": tz}


def navigation(request):
    context = {"nav_key": nav_key_for_request(request), "debug": settings.DEBUG}
    if getattr(request, "user", None) is not None and request.user.is_authenticated:
        context.update(
            {
                "nav_level": level_for_request(request),
                "level_choices": level_choices(),
                "preferred_level": request.user.preferred_level,
            }
        )
    return context
