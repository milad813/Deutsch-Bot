"""B1 L1 vertical slice: seeded pack is playable through the night runner."""
from pathlib import Path

import pytest
from django.core.management import call_command

PACK = Path("content_packs/starten_b1/lek01/pack_v2.json")

pytestmark = pytest.mark.skipif(not PACK.exists(), reason="B1 L1 pack_v2 not built yet")


@pytest.fixture
def b1_lesson(db):
    call_command(
        "seed_tutor_pack", path=str(PACK), level="B1", course_slug="starten-wir-b1", verbosity=0
    )
    call_command(
        "assign_night_vocabulary", "data/startenB1Final.csv",
        level="B1", course_slug="starten-wir-b1", verbosity=0,
    )
    from apps.curriculum.models import Lesson

    return Lesson.objects.get(unit__course__slug="starten-wir-b1", unit__order=1)


def test_b1_lesson_shape(b1_lesson):
    assert b1_lesson.level == "B1"
    assert b1_lesson.nights.count() == 5
    assert b1_lesson.nights.get(number=1).beats.count() > 10


def test_b1_night_session_starts(user, b1_lesson):
    from apps.learning import tutor

    session, created = tutor.start_night_session(user=user, lesson=b1_lesson, night_number=1)
    assert created
    assert session.lesson_id == b1_lesson.id
    assert session.activities.count() > 5


def test_b1_vocabulary_nights_assigned(b1_lesson):
    from apps.content.models import LessonVocabulary

    links = LessonVocabulary.objects.filter(lesson=b1_lesson, night_number__isnull=False)
    assert links.count() > 30
    assert links.filter(role=LessonVocabulary.ROLE_TARGET).exists()


def test_b1_goal_codes_are_level_scoped(b1_lesson):
    from apps.curriculum.models import LearningObjective

    codes = set(LearningObjective.objects.filter(code__startswith="b1-").values_list("code", flat=True))
    assert any(code.startswith("b1-study-") for code in codes)
