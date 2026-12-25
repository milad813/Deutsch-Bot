"""A2 L1 vertical slice: seeded pack is playable through the night runner."""
from pathlib import Path

import pytest
from django.core.management import call_command

PACK = Path("content_packs/starten_a2/lek01/pack_v2.json")

pytestmark = pytest.mark.skipif(not PACK.exists(), reason="A2 L1 pack_v2 not built yet")


@pytest.fixture
def a2_lesson(db):
    call_command(
        "seed_tutor_pack", path=str(PACK), level="A2", course_slug="starten-wir-a2", verbosity=0
    )
    call_command(
        "assign_night_vocabulary", "data/startenA2Final.csv",
        level="A2", course_slug="starten-wir-a2", verbosity=0,
    )
    from apps.curriculum.models import Lesson

    return Lesson.objects.get(unit__course__slug="starten-wir-a2", unit__order=1)


def test_a2_lesson_shape(a2_lesson):
    assert a2_lesson.level == "A2"
    assert a2_lesson.nights.count() == 5
    assert a2_lesson.nights.get(number=1).beats.count() > 10


def test_a2_night_session_starts(user, a2_lesson):
    from apps.learning import tutor

    session, created = tutor.start_night_session(user=user, lesson=a2_lesson, night_number=1)
    assert created
    assert session.lesson_id == a2_lesson.id
    assert session.activities.count() > 5


def test_a2_vocabulary_nights_assigned(a2_lesson):
    from apps.content.models import LessonVocabulary

    links = LessonVocabulary.objects.filter(lesson=a2_lesson, night_number__isnull=False)
    assert links.count() > 30
    assert links.filter(role=LessonVocabulary.ROLE_TARGET).exists()


def test_a2_goal_codes_are_level_scoped(a2_lesson):
    from apps.curriculum.models import LearningObjective

    codes = set(LearningObjective.objects.filter(code__startswith="a2-").values_list("code", flat=True))
    assert any(code.startswith("a2-study-") for code in codes)


def test_placement_and_mission_use_published_a2_lesson(client, user, a2_lesson):
    from django.urls import reverse

    client.force_login(user)
    page = client.get(reverse("placement:test"), {"level": "A2"})
    questions = page.context["questions"]
    assert questions and questions[0]["lesson"] == a2_lesson
    lesson_page = client.get(reverse("curriculum:lesson_detail", args=[a2_lesson.slug]))
    mission_url = reverse("speaking:task", args=[f"lesson-mission-{a2_lesson.slug}"])
    assert mission_url in lesson_page.content.decode()
    assert client.get(mission_url).status_code == 200
    submit = reverse("speaking:submit", args=[f"lesson-mission-{a2_lesson.slug}"])
    response = client.post(submit, {"note": "Ich lerne Deutsch."}, follow=True)
    assert "Ich lerne Deutsch." in response.content.decode()
