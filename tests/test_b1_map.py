"""B1 map gates: 60-night exam unlock is level-scoped and cannot leak to A1/A2."""
import pytest
from django.utils import timezone

from apps.curriculum.models import ContentStatus, Course, Lesson, LessonNight, Unit
from apps.curriculum.selectors import monthly_report_data, starten_exam_available
from apps.learning.models import LearningSession, SessionMode, SessionState


def _seed_b1_course():
    course = Course.objects.create(slug="starten-wir-b1", title_fa="B1", level="B1")
    for number in range(1, 13):
        unit = Unit.objects.create(course=course, order=number, title_fa=f"L{number}")
        lesson = Lesson.objects.create(
            unit=unit, slug=f"gate-b1-{number}", title_fa=f"درس {number}",
            status=ContentStatus.PUBLISHED, level="B1",
        )
        for night in range(1, 6):
            LessonNight.objects.create(lesson=lesson, number=night, title_fa=f"شب {night}")
    return course


@pytest.mark.django_db
def test_b1_exam_gate_needs_all_sixty_nights_and_stays_scoped(user):
    _seed_b1_course()
    assert starten_exam_available(user, level="B1") is False

    lessons = Lesson.objects.filter(unit__course__slug="starten-wir-b1").select_related("unit")
    sessions = [
        LearningSession(
            user=user, lesson=lesson, mode=SessionMode.LESSON, state=SessionState.COMPLETED,
            night_number=night, started_at=timezone.now(), completed_at=timezone.now(),
        )
        for lesson in lessons
        for night in range(1, 6)
    ]
    LearningSession.objects.bulk_create(sessions)

    assert starten_exam_available(user, level="B1") is True
    assert starten_exam_available(user, level="A1") is False
    assert starten_exam_available(user, level="A2") is False


@pytest.mark.django_db
def test_b1_monthly_report_is_level_scoped(user):
    _seed_b1_course()

    b1 = monthly_report_data(user, level="B1")
    a1 = monthly_report_data(user, level="A1")
    assert b1["a1_total_nights"] == 60
    assert a1["a1_total_nights"] == 0
    assert b1["assessment_tested"] == 0 and a1["assessment_tested"] == 0
