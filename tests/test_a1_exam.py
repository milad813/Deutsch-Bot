"""A1 cumulative exam: composition, isolation from FSRS, and HTTP start."""
import pytest
from django.urls import reverse

from apps.curriculum.models import Course, LessonBeat, LessonNight, Unit
from apps.exercises.models import LessonExercise
from apps.learning import services
from apps.learning.tutor import start_a1_exam
from apps.reviews.models import ReviewCard


@pytest.mark.django_db
def test_a1_exam_uses_assessment_and_schedules_no_cards(user, lesson):
    course = Course.objects.create(slug="starten-wir-a1", title_fa="Starten Wir A1", status="published")
    unit = Unit.objects.create(course=course, order=1, title_fa="Lektion 1")
    lesson.unit = unit
    lesson.status = "published"
    lesson.save(update_fields=["unit", "status"])

    night = LessonNight.objects.create(
        lesson=lesson, number=5, title_fa="آزمون", estimated_minutes=60
    )
    exercise = lesson.exercises.first().exercise
    LessonExercise.objects.filter(lesson=lesson, exercise=exercise).update(
        stage=LessonExercise.Stage.ASSESSMENT
    )
    LessonBeat.objects.create(
        night=night,
        order=1,
        beat_type="assessment",
        stable_key="test-exam-item",
        payload={},
        exercise_keys=[exercise.source],
    )

    session, created = start_a1_exam(user=user)
    assert created is True
    kinds = list(session.activities.order_by("order").values_list("kind", flat=True))
    assert kinds[0] == "teach_card"
    assert kinds[-1] == "summary"
    assert "assessment_item" in kinds
    assert set(kinds[1:-1]) == {"assessment_item"}

    services.finish(user=user, session_id=session.id, force=True)
    assert ReviewCard.objects.filter(user=user).count() == 0


@pytest.mark.django_db
def test_a1_exam_view_requires_post(client, user):
    client.force_login(user)
    assert client.get(reverse("learning:a1_exam")).status_code == 405
    assert client.post(reverse("learning:a1_exam")).status_code == 302
