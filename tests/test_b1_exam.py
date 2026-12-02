"""B1 cumulative exam: authored blueprint and legacy fallback never schedule cards."""
from pathlib import Path

import pytest
from django.core.management import call_command

from apps.curriculum.models import Course, LessonBeat, LessonNight, Unit
from apps.exercises.models import LessonExercise
from apps.learning import services
from apps.learning.tutor import start_a1_exam
from apps.reviews.models import ReviewCard

L12_PACK = Path("content_packs/starten_b1/lek12/pack_v2.json")


@pytest.mark.django_db
@pytest.mark.skipif(not L12_PACK.exists(), reason="B1 L12 pack_v2 not built yet")
def test_b1_authored_blueprint_sections(user):
    from apps.curriculum.selectors import course_lessons
    from apps.learning.exam import build_mini_mock

    call_command(
        "seed_tutor_pack", path=str(L12_PACK), level="B1", course_slug="starten-wir-b1", verbosity=0
    )
    lessons = list(course_lessons("B1"))
    plan = build_mini_mock(user, lessons, level="B1")
    assert plan["mode"] == "authored"
    assert plan["blueprint"] == "b1-mini-mock-v1"
    counts = {row["key"]: len(row["items"]) for row in plan["sections"]}
    assert counts == {"hoeren": 4, "lesen": 4, "schreiben": 4, "sprechen": 0}


@pytest.mark.django_db
def test_b1_exam_assessment_only_and_no_cards(user, lesson):
    course = Course.objects.create(slug="starten-wir-b1", title_fa="Starten Wir B1", level="B1")
    unit = Unit.objects.create(course=course, order=1, title_fa="Lektion 1")
    lesson.unit = unit
    lesson.level = "B1"
    lesson.status = "published"
    lesson.save(update_fields=["unit", "level", "status"])

    night = LessonNight.objects.create(lesson=lesson, number=5, title_fa="آزمون", estimated_minutes=60)
    exercise = lesson.exercises.first().exercise
    LessonExercise.objects.filter(lesson=lesson, exercise=exercise).update(
        stage=LessonExercise.Stage.ASSESSMENT
    )
    LessonBeat.objects.create(
        night=night, order=1, beat_type="assessment", stable_key="test-b1-exam-item",
        payload={}, exercise_keys=[exercise.source],
    )

    session, created = start_a1_exam(user=user, level="B1")
    assert created is True
    kinds = list(session.activities.order_by("order").values_list("kind", flat=True))
    assert kinds[0] == "teach_card"
    assert kinds[-1] == "summary"
    assert set(kinds[1:-1]) == {"assessment_item"}

    services.finish(user=user, session_id=session.id, force=True)
    assert ReviewCard.objects.filter(user=user).count() == 0
