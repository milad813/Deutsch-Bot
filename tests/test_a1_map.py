"""A1 map and monthly assessment: access + honest empty states."""
import pytest
from django.urls import reverse

from apps.curriculum.models import LessonNight
from apps.learning.models import LearningSession, SessionState


@pytest.mark.django_db
def test_a1_map_requires_login(client):
    response = client.get(reverse("curriculum:starten_path"))
    assert response.status_code == 302


@pytest.mark.django_db
def test_a1_map_renders_for_logged_user(client, user):
    client.force_login(user)
    response = client.get(reverse("curriculum:starten_path"))
    assert response.status_code == 200
    assert "نقشهٔ A1" in response.content.decode()


@pytest.mark.django_db
def test_map_and_lesson_keep_completed_night_after_cancelled_replay(client, user, lesson):
    course = lesson.unit.course
    course.slug = "starten-wir-a1"
    course.save(update_fields=["slug"])
    LessonNight.objects.create(lesson=lesson, number=1, title_fa="شب نخست")
    LessonNight.objects.create(lesson=lesson, number=2, title_fa="شب دوم")
    for state in (SessionState.COMPLETED, SessionState.ABANDONED):
        LearningSession.objects.create(user=user, lesson=lesson, night_number=1, state=state)
    client.force_login(user)

    path = client.get(reverse("curriculum:starten_path"), {"archive": "1"})
    detail = client.get(reverse("curriculum:lesson_detail", args=[lesson.slug]), {"archive": "1"})

    assert path.context["completed_nights"] == 1
    assert path.context["next_night"]["night"].number == 2
    assert detail.context["nights"][0].is_done
    assert detail.context["next_night"].number == 2


@pytest.mark.django_db
def test_monthly_report_empty_state_is_honest(client, user):
    client.force_login(user)
    response = client.get(reverse("curriculum:monthly_report"))
    assert response.status_code == 200
    html = response.content.decode()
    assert "ارزیابی تجمعی" in html
    assert "دادهٔ کافی نداریم" in html
