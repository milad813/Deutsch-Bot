"""Level registry contract for the Starten Wir tracks."""
import pytest

from apps.curriculum.levels import PROFILES, get_profile, profile_for_lesson


def test_profiles_registered():
    assert set(PROFILES) == {"A1", "A2", "B1"}
    a1, a2 = get_profile("A1"), get_profile("A2")
    b1 = get_profile("B1")
    assert a1.course_slug == "starten-wir-a1"
    assert a2.course_slug == "starten-wir-a2"
    assert a1.source_prefix == "starten-a1:v1"
    assert a2.source_prefix == "starten-a2:v1"
    assert a2.media_dir == "starten_a2"
    assert a2.exam_blueprint == "a2-mini-mock-v1"
    assert a2.units == 12 and a2.nights_per_unit == 5
    assert b1.course_slug == "starten-wir-b1"
    assert b1.source_prefix == "starten-b1:v1"
    assert b1.media_dir == "starten_b1"
    assert b1.exam_blueprint == "b1-mini-mock-v1"
    assert b1.units == 12 and b1.nights_per_unit == 5


def test_unknown_level_rejected():
    with pytest.raises(ValueError):
        get_profile("B2")


def test_blueprint_level_lookup():
    from apps.curriculum.levels import level_for_blueprint

    assert level_for_blueprint("a1-mini-mock-v1") == "A1"
    assert level_for_blueprint("a2-mini-mock-v1") == "A2"
    assert level_for_blueprint("b1-mini-mock-v1") == "B1"
    assert level_for_blueprint(None) == "A1"


def test_profile_for_lesson_defaults_and_levels():
    class Blank:
        level = ""

    class A2Lesson:
        level = "A2"

    assert profile_for_lesson(Blank()).level == "A1"
    assert profile_for_lesson(A2Lesson()).level == "A2"
