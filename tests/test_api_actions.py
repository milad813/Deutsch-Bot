import json
import uuid

import pytest
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from apps.learning import services
from apps.learning.models import LearningSession, SessionMode
from apps.mistakes.models import ErrorInstance, ErrorStatus
from apps.reviews.models import ReviewCard


pytestmark = pytest.mark.django_db


def _csrf(client):
    if "csrftoken" not in client.cookies:
        client.get(reverse("settings"))
    return client.cookies["csrftoken"].value


def _post(client, url, payload=None):
    return client.post(
        url,
        data=json.dumps({} if payload is None else payload),
        content_type="application/json",
        HTTP_X_CSRFTOKEN=_csrf(client),
    )


def _error(user, key, title, *, status=ErrorStatus.OPEN, revision=None):
    now = timezone.now()
    return ErrorInstance.objects.create(
        user=user,
        revision=revision,
        source_key=f"exercise:{key}",
        title_fa=title,
        skill="vocabulary",
        error_type="article",
        status=status,
        user_answer={"type": "text", "value": "das Name"},
        reference_answer="der Name",
        note_fa="آرتیکل را با اسم بسنج.",
        first_seen_at=now,
        last_seen_at=now,
        next_check_at=now if status == ErrorStatus.OPEN else None,
        resolved_at=now if status == ErrorStatus.RESOLVED else None,
    )


@pytest.fixture
def due_reviews(user, lesson, seed_review_cards):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    services.finish(user=user, session_id=session.id, force=True)
    seed_review_cards(user, lesson)
    ReviewCard.objects.filter(user=user).update(due_at=timezone.now() - timezone.timedelta(minutes=1))
    return list(ReviewCard.objects.filter(user=user).order_by("due_at"))


def test_mistake_archive_returns_fresh_partial_and_preserves_filter(client, user):
    error = _error(user, "archive", "آرتیکل اسم")
    client.force_login(user)

    response = _post(
        client,
        reverse("api:mistakes_archive", args=[error.id]),
        {"status": ErrorStatus.OPEN},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["data"]["status"] == ErrorStatus.OPEN
    assert body["data"]["counts"]["open"] == 0
    assert body["ui"]["nav_key"] == "mistakes"
    assert body["ui"]["title"] == "دفترچهٔ اشتباهات"
    assert "دفترچهٔ اشتباهات" in body["ui"]["html"]
    assert error.title_fa not in body["ui"]["html"]
    assert "بایگانی" in body["message_fa"]
    error.refresh_from_db()
    assert error.status == ErrorStatus.ARCHIVED


def test_mistake_ignore_and_report_update_the_error(client, user):
    ignored = _error(user, "ignore", "خطای نادیده")
    reported = _error(user, "report", "برچسب نامعتبر")
    client.force_login(user)

    ignored_response = _post(client, reverse("api:mistakes_ignore", args=[ignored.id]))
    report_response = _post(
        client,
        reverse("api:mistakes_report", args=[reported.id]),
        {"note": "پاسخ مرجع را بررسی کنید."},
    )

    assert ignored_response.status_code == 200
    assert ignored_response.json()["ui"]["nav_key"] == "mistakes"
    ignored.refresh_from_db()
    assert ignored.status == ErrorStatus.IGNORED
    assert report_response.status_code == 200
    assert report_response.json()["ui"]["nav_key"] == "mistakes"
    reported.refresh_from_db()
    assert reported.label_reported is True
    assert reported.label_report_note == "پاسخ مرجع را بررسی کنید."


@pytest.mark.parametrize("action", ["archive", "ignore", "report"])
def test_mistake_actions_do_not_expose_foreign_errors(client, user, second_user, action):
    error = _error(user, "private", "خطای خصوصی")
    client.force_login(second_user)
    url = reverse(f"api:mistakes_{action}", args=[error.id])

    foreign = _post(client, url, {"note": "x"})
    missing = _post(client, reverse(f"api:mistakes_{action}", args=[uuid.uuid4()]), {"note": "x"})

    assert foreign.status_code == missing.status_code == 404
    assert foreign.json()["error"] == missing.json()["error"] | {
        "request_id": foreign.json()["error"]["request_id"]
    }
    assert foreign.json()["error"]["message_fa"] == missing.json()["error"]["message_fa"]
    error.refresh_from_db()
    assert error.status == ErrorStatus.OPEN
    assert error.label_reported is False


def test_mistake_actions_validate_json_field_types(client, user):
    error = _error(user, "types", "خطای نوع داده")
    client.force_login(user)

    bad_status = _post(client, reverse("api:mistakes_archive", args=[error.id]), {"status": []})
    bad_note = _post(client, reverse("api:mistakes_report", args=[error.id]), {"note": []})

    assert bad_status.status_code == bad_note.status_code == 422
    assert bad_status.json()["error"]["code"] == bad_note.json()["error"]["code"] == "invalid"
    error.refresh_from_db()
    assert error.status == ErrorStatus.OPEN
    assert error.label_reported is False


def test_review_start_without_due_cards_returns_422(client, user):
    client.force_login(user)

    response = _post(client, reverse("api:reviews_start"))

    assert response.status_code == 422
    assert response.json()["ok"] is False
    assert response.json()["error"]["code"] == "invalid"
    assert not LearningSession.objects.filter(user=user, mode=SessionMode.REVIEW).exists()


def test_review_start_returns_redirect_and_resumes_open_session(client, user, due_reviews):
    client.force_login(user)

    first = _post(client, reverse("api:reviews_start"))
    second = _post(client, reverse("api:reviews_start"))

    assert first.status_code == second.status_code == 200
    first_body = first.json()
    second_body = second.json()
    session = LearningSession.objects.get(user=user, mode=SessionMode.REVIEW)
    assert first_body["data"]["created"] is True
    assert first_body["data"]["session_id"] == str(session.id)
    assert first_body["redirect"] == reverse("learning:runner", args=[session.id])
    assert second_body["data"]["created"] is False
    assert second_body["data"]["session_id"] == str(session.id)
    assert second_body["message_fa"] == "جلسهٔ مرور نیمه‌تمام را ادامه دادی."
    assert LearningSession.objects.filter(user=user, mode=SessionMode.REVIEW).count() == 1


def test_mistake_practice_without_due_errors_returns_message(client, user):
    client.force_login(user)

    response = _post(client, reverse("api:mistakes_practice"))

    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["redirect"] is None
    assert body["message_fa"] == "فعلاً خطایی برای تمرین آماده نیست."
    assert not LearningSession.objects.filter(user=user, mode=SessionMode.REMEDIATION).exists()


def test_mistake_practice_returns_remediation_redirect(client, user, lesson):
    revision = lesson.exercises.first().exercise.published_revision
    _error(user, "practice", "خطای آمادهٔ تمرین", revision=revision)
    client.force_login(user)

    response = _post(client, reverse("api:mistakes_practice"))

    assert response.status_code == 200
    body = response.json()
    session = LearningSession.objects.get(user=user, mode=SessionMode.REMEDIATION)
    assert body["data"]["session_id"] == str(session.id)
    assert body["redirect"] == reverse("learning:runner", args=[session.id])


def test_lesson_start_forms_use_the_session_api(client, user, lesson):
    client.force_login(user)
    urls = [reverse("curriculum:today"), reverse("curriculum:courses"), reverse("curriculum:lesson_detail", args=[lesson.slug])]

    for url in urls:
        html = client.get(url).content.decode()
        assert 'data-ajax-form' in html
        assert f'data-api="{reverse("api:session_start")}"' in html
        assert 'name="mode" value="lesson"' in html
        assert f'name="lesson" value="{lesson.slug}"' in html


def test_secondary_action_forms_use_their_apis(client, user, lesson, due_reviews):
    error = _error(user, "hooks", "خطای آژاکس")
    client.force_login(user)
    cases = [
        (reverse("reviews:queue"), reverse("api:reviews_start")),
        (reverse("mistakes:list"), reverse("api:mistakes_practice")),
        (reverse("mistakes:list"), reverse("api:mistakes_archive", args=[error.id])),
        (reverse("mistakes:list"), reverse("api:mistakes_ignore", args=[error.id])),
        (reverse("mistakes:list"), reverse("api:mistakes_report", args=[error.id])),
        (reverse("curriculum:progress"), reverse("api:goals")),
        (reverse("settings"), reverse("api:settings")),
    ]

    for page_url, api_url in cases:
        html = client.get(page_url).content.decode()
        assert 'data-ajax-form' in html
        assert f'data-api="{api_url}"' in html


def test_settings_and_goal_success_return_fresh_page_redirects(client, user):
    client.force_login(user)

    settings_response = _post(
        client,
        reverse("api:settings"),
        {
            "display_name": "میlad",
            "timezone": "Europe/Berlin",
            "daily_goal_minutes": 20,
            "daily_goal_new_words": 8,
        },
    )
    goals_response = _post(
        client,
        reverse("api:goals"),
        {"daily_goal_minutes": 30, "daily_goal_new_words": 10},
    )

    assert settings_response.status_code == goals_response.status_code == 200
    assert settings_response.json()["redirect"] == reverse("settings")
    assert goals_response.json()["redirect"] == reverse("curriculum:progress")
    user.refresh_from_db()
    assert user.daily_goal_minutes == 30
    assert user.daily_goal_new_words == 10


def test_every_page_action_requires_csrf(user, lesson):
    client = Client(enforce_csrf_checks=True)
    client.force_login(user)
    error = _error(user, "csrf", "خطای CSRF")
    urls = [
        reverse("api:reviews_start"),
        reverse("api:mistakes_practice"),
        reverse("api:mistakes_archive", args=[error.id]),
        reverse("api:mistakes_ignore", args=[error.id]),
        reverse("api:mistakes_report", args=[error.id]),
    ]

    for url in urls:
        response = client.post(url, data="{}", content_type="application/json")
        assert response.status_code == 403, url
        assert response.json()["error"]["code"] == "csrf_failed"


def test_page_actions_require_login_and_post(client, user):
    error = _error(user, "auth", "خطای ورود")
    urls = [
        reverse("api:reviews_start"),
        reverse("api:mistakes_practice"),
        reverse("api:mistakes_archive", args=[error.id]),
        reverse("api:mistakes_ignore", args=[error.id]),
        reverse("api:mistakes_report", args=[error.id]),
    ]

    for url in urls:
        assert client.post(url, data="{}", content_type="application/json").status_code == 401
    client.force_login(user)
    for url in urls:
        assert client.get(url).status_code == 405
