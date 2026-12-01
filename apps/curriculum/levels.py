"""Course-level registry for the Starten wir tracks."""
from dataclasses import dataclass


@dataclass(frozen=True)
class LevelProfile:
    level: str
    course_slug: str
    source_prefix: str
    media_dir: str
    label_fa: str
    exam_blueprint: str
    units: int = 12
    nights_per_unit: int = 5


PROFILES = {
    "A1": LevelProfile(
        level="A1",
        course_slug="starten-wir-a1",
        source_prefix="starten-a1:v1",
        media_dir="starten_a1",
        label_fa="دورهٔ A1",
        exam_blueprint="a1-mini-mock-v1",
    ),
    "A2": LevelProfile(
        level="A2",
        course_slug="starten-wir-a2",
        source_prefix="starten-a2:v1",
        media_dir="starten_a2",
        label_fa="دورهٔ A2",
        exam_blueprint="a2-mini-mock-v1",
    ),
    "B1": LevelProfile(
        level="B1",
        course_slug="starten-wir-b1",
        source_prefix="starten-b1:v1",
        media_dir="starten_b1",
        label_fa="دورهٔ B1",
        exam_blueprint="b1-mini-mock-v1",
    ),
}

LEVELS = tuple(PROFILES)


def get_profile(level: str = "A1") -> LevelProfile:
    try:
        return PROFILES[level]
    except KeyError:
        raise ValueError(f"سطح ناشناخته: {level}") from None


def profile_for_lesson(lesson) -> LevelProfile:
    return get_profile(getattr(lesson, "level", "") or "A1")

def level_for_blueprint(key: str | None) -> str:
    for profile in PROFILES.values():
        if key and key.startswith(profile.exam_blueprint.split("-", 1)[0]):
            return profile.level
    return "A1"
