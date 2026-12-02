"""Resolve the learner's active course level from the single level registry."""
from apps.curriculum.levels import LEVELS, PROFILES

from . import reminders as reminder_services


def normalize_level(raw: str | None) -> str:
    candidate = (raw or "").strip().upper()
    return candidate if candidate in LEVELS else ""


def level_choices() -> list[dict]:
    return [
        {"level": profile.level, "label_fa": profile.label_fa}
        for profile in PROFILES.values()
    ]


def level_for_user(user) -> str:
    if user is None or not getattr(user, "is_authenticated", False):
        return LEVELS[0]
    preferred = normalize_level(getattr(user, "preferred_level", ""))
    if preferred:
        return preferred
    return reminder_services.active_level(user)


def level_for_request(request) -> str:
    cached = getattr(request, "_active_level", None)
    if cached:
        return cached
    level = level_for_user(getattr(request, "user", None))
    request._active_level = level
    return level
