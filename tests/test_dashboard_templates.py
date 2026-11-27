import json
from datetime import date

import pytest
from django.urls import reverse

from apps.curriculum.models import ContentStatus, Lesson
from apps.learning import services
from apps.learning.models import LearningSession, SessionMode, SessionState

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize("partial", [False, True])
def test_today_has_primary_action_and_status_strip(client, user, lesson, partial):
    client.force_login(user)
    url = reverse("curriculum:today") + ("?partial=1" if partial else "")
    response = client.get(url)
    assert response.status_code == 200
    html = response.json()["data"]["html"] if partial else response.content.decode()

    assert "سلام، Learner" in html
    assert "اقدام اصلی" in html or "شروع تمرین امروز" in html
    assert "فعالیت امروز" in html
    assert "مرور موعددار" in html
    assert "چک‌لیست امروز" in html
    assert 'class="page-header"' in html
    assert 'class="hero-action' in html
    assert 'class="stat-strip"' in html
    assert 'class="check-list"' in html
    assert 'class="lesson-grid"' in html
    assert f'aria-label="شروع درس {lesson.title_fa}"' in html
    assert 'data-nav-key="today"' in html
    assert f"datetime=\"{date.today().isoformat()}\"" in html or "<time" in html


def test_today_active_session_shows_activity_progress(client, user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    client.force_login(user)

    response = client.get(reverse("curriculum:today"))

    assert response.status_code == 200
    html = response.content.decode()
    assert reverse("learning:runner", args=[session.id]) in html
    assert "ادامهٔ جلسهٔ نیمه‌تمام" in html
    assert "فعالیت ۱ از" in html
    assert "progress-track" in html
    assert session.activities.count() > 0


@pytest.mark.parametrize("mode", [SessionMode.REVIEW, SessionMode.REMEDIATION])
@pytest.mark.parametrize("partial", [False, True])
def test_today_renders_active_flow_session_without_lesson(client, user, mode, partial):
    LearningSession.objects.create(user=user, mode=mode, state=SessionState.ACTIVE)
    client.force_login(user)

    response = client.get(reverse("curriculum:today"), {"partial": 1} if partial else {})

    assert response.status_code == 200
    html = response.json()["data"]["html"] if partial else response.content.decode()
    assert "Review" in html
    assert "جلسهٔ مرور یا ترمیم" in html


def test_today_empty_state_has_next_action(client, user):
    client.force_login(user)

    response = client.get(reverse("curriculum:today"))

    assert response.status_code == 200
    html = response.content.decode()
    assert "فعلاً درسی منتشر نشده است" in html
    assert 'class="empty-state' in html
    assert reverse("curriculum:courses") in html


def test_courses_show_published_progress_and_completion(client, user, lesson):
    Lesson.objects.create(
        unit=lesson.unit,
        slug="unpublished-extra",
        title_fa="درس پیش‌نویس",
        status=ContentStatus.DRAFT,
    )
    LearningSession.objects.create(
        user=user,
        lesson=lesson,
        mode=SessionMode.LESSON,
        state=SessionState.COMPLETED,
    )
    client.force_login(user)

    response = client.get(reverse("curriculum:courses"))

    assert response.status_code == 200
    course = response.context["courses"][0]
    assert course.published_lesson_count == 1
    assert course.completed_lesson_count == 1
    assert course.progress_percent == 100
    assert lesson.id in response.context["completed_lesson_ids"]
    html = response.content.decode()
    assert 'class="course-card' in html
    assert "<details" in html
    assert "پیشرفت دوره" in html
    assert "انجام‌شده" in html
    assert lesson.title_fa in html
    assert "درس پیش‌نویس" not in html


def test_lesson_detail_shows_key_vocab_and_structure(client, user, lesson):
    client.force_login(user)

    response = client.get(reverse("curriculum:lesson_detail", args=[lesson.slug]))

    assert response.status_code == 200
    assert response.context["key_vocab"]
    assert response.context["structure"]["practice_count"] > 0
    html = response.content.decode()
    assert "واژه‌های کلیدی" in html
    assert "در این جلسه" in html
    assert 'class="vocab-grid"' in html
    assert 'class="breadcrumb"' in html
    assert response.context["key_vocab"][0]["base_form"] in html


@pytest.mark.parametrize("page", ["today", "courses", "lesson"])
def test_primary_partials_keep_page_structure(client, user, lesson, page):
    client.force_login(user)
    if page == "lesson":
        url = reverse("curriculum:lesson_detail", args=[lesson.slug])
    else:
        url = reverse(f"curriculum:{page}")

    response = client.get(url, {"partial": 1})

    assert response.status_code == 200
    body = json.loads(response.content)
    assert body["ok"] is True
    assert body["data"]["html"]
    if page == "today":
        assert "فعالیت امروز" in body["data"]["html"]
    elif page == "courses":
        assert "<details" in body["data"]["html"]
    else:
        assert "واژه‌های کلیدی" in body["data"]["html"]
