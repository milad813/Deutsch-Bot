"""Per-lesson rollout flags and authored pilot registry.

Pilot content is additive: existing lessons stay available on the legacy path
until their replacement passes validation.  The registry is the single place
that answers "which objectives does this lesson's checkpoint assess".
"""
from __future__ import annotations

# (course level, unit order) -> authored pilot key.  Order matters: the real
# lesson is identified by course + unit order, never by a hard-coded slug.
PILOT_LESSONS = {("A1", 1): "a1-l1-meeting-classmate"}

# Flipping this constant or the per-lesson dict is the local rollout switch.
ENABLED_LESSONS = set(PILOT_LESSONS.values())


def pilot_key(lesson) -> str | None:
    level = (lesson.level or "A1").upper()
    unit = getattr(lesson.unit, "order", None) if getattr(lesson, "unit_id", None) else None
    key = PILOT_LESSONS.get((level, unit))
    return key if key and key in ENABLED_LESSONS else None


def is_enabled(lesson) -> bool:
    return pilot_key(lesson) is not None


def content_for(lesson):
    """Return the authored pilot content for this lesson (or None)."""
    from . import pilot_content

    key = pilot_key(lesson)
    return pilot_content.CONTENT.get(key) if key else None


def checkpoint_objectives(lesson) -> list:
    content = content_for(lesson)
    if not content:
        return []
    return list(content["objectives"])
