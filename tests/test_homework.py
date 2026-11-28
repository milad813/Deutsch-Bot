"""The separate 20-minute workbook task is tracked without locking the lesson."""
import pytest

from apps.curriculum.models import LessonNight
from apps.learning.models import HomeworkCompletion

pytestmark = pytest.mark.django_db


@pytest.fixture
def homework_night(lesson):
    return LessonNight.objects.create(
        lesson=lesson,
        number=1,
        title_fa="شب ۱ — تکلیف",
        estimated_minutes=60,
        homework=[
            {
                "title_fa": "تمرین حروف",
                "instructions_fa": "حروف جاافتاده را کامل کن.",
                "source_ref": "AB S.11 A3b",
                "minutes": 5,
                "answer_fa": "Mario, Carla, David",
            }
        ],
    )


def test_homework_page_shows_tasks_and_records_completion(client, user, lesson, homework_night):
    client.force_login(user)
    url = f"/learn/homework/{lesson.slug}/1/"

    response = client.get(url)
    assert response.status_code == 200
    html = response.content.decode()
    assert "تمرین حروف" in html
    assert "AB S.11 A3b" in html
    assert "آخرین ثبت" not in html

    response = client.post(url)
    assert response.status_code == 302
    assert HomeworkCompletion.objects.filter(user=user, lesson=lesson, night_number=1).count() == 1

    response = client.get(url)
    assert "آخرین ثبت" in response.content.decode()


def test_homework_post_is_idempotent(client, user, lesson, homework_night):
    client.force_login(user)
    url = f"/learn/homework/{lesson.slug}/1/"
    client.post(url)
    client.post(url)
    assert HomeworkCompletion.objects.filter(user=user, lesson=lesson, night_number=1).count() == 1


def test_homework_requires_login(client, lesson, homework_night):
    response = client.get(f"/learn/homework/{lesson.slug}/1/")
    assert response.status_code == 302
    assert "/login/" in response.url
