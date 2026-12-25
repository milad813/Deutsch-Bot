"""A2 cumulative exam: legacy fallback works and never schedules cards."""
import pytest

from apps.curriculum.models import Course, LessonBeat, LessonNight, Unit
from apps.exercises.models import LessonExercise
from apps.learning import services
from apps.learning.session_state import ConflictError
from apps.learning.tutor import start_a1_exam, start_l1_l4_check
from apps.reviews.models import ReviewCard


@pytest.mark.django_db
def test_a2_exam_assessment_only_and_no_cards(user, lesson):
    course = Course.objects.create(slug="starten-wir-a2", title_fa="Starten Wir A2", level="A2")
    unit = Unit.objects.create(course=course, order=1, title_fa="Lektion 1")
    lesson.unit = unit
    lesson.level = "A2"
    lesson.status = "published"
    lesson.save(update_fields=["unit", "level", "status"])

    night = LessonNight.objects.create(lesson=lesson, number=5, title_fa="آزمون", estimated_minutes=60)
    exercise = lesson.exercises.first().exercise
    LessonExercise.objects.filter(lesson=lesson, exercise=exercise).update(
        stage=LessonExercise.Stage.ASSESSMENT
    )
    LessonBeat.objects.create(
        night=night, order=1, beat_type="assessment", stable_key="test-a2-exam-item",
        payload={}, exercise_keys=[exercise.source],
    )

    session, created = start_a1_exam(user=user, level="A2")
    assert created is True
    resumed, created = start_a1_exam(user=user, level="A2")
    assert resumed == session and not created
    with pytest.raises(ConflictError):
        start_a1_exam(user=user, level="B1")
    with pytest.raises(ConflictError):
        start_l1_l4_check(user=user, level="A2")
    kinds = list(session.activities.order_by("order").values_list("kind", flat=True))
    assert kinds[0] == "teach_card"
    assert kinds[-1] == "summary"
    assert set(kinds[1:-1]) == {"assessment_item"}

    services.finish(user=user, session_id=session.id, force=True)
    assert ReviewCard.objects.filter(user=user).count() == 0
