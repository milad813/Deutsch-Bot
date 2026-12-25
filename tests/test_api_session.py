import json
import uuid
from datetime import timedelta
from unittest.mock import patch

import pytest
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from apps.exercises.models import RevisionOption
from apps.learning import services
from apps.learning.models import Attempt, LearningSession, SessionMode, SessionState
from apps.mistakes import services as mistake_services
from apps.mistakes.models import ErrorInstance
from apps.reviews.models import ReviewCard
from tests.test_learning_flow import _drive_to_first_exercise
from tests.test_reviews import finished_lesson_session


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


def _ok_post(client, url, payload=None):
    response = _post(client, url, payload)
    assert response.status_code == 200, response.content.decode()
    body = response.json()
    assert body["ok"] is True
    return body


def _start_lesson(client, lesson):
    return _ok_post(
        client,
        "/api/v1/sessions/",
        {"mode": "lesson", "lesson": lesson.slug},
    )


def _observe_to_first_exercise(client, session_id):
    while True:
        snapshot = client.get(f"/api/v1/sessions/{session_id}/").json()["data"]["snapshot"]
        current = snapshot["current"]
        if current["kind"] == "exercise":
            return current
        _ok_post(
            client,
            f"/api/v1/sessions/{session_id}/observe/{current['order']}/",
            {"payload": {"confirmed_ready": True}},
        )


@pytest.mark.django_db
def test_api_lesson_start_returns_snapshot_redirect_and_resumes(client, user, lesson):
    client.force_login(user)
    first = _start_lesson(client, lesson)
    session_id = first["data"]["session_id"]

    assert first["data"]["created"] is True
    assert first["data"]["snapshot"]["session"]["mode"] == SessionMode.LESSON
    assert first["data"]["snapshot"]["session"]["stage_key"] == "input"
    assert first["redirect"] == f"/learn/sessions/{session_id}/"
    assert first["ui"]["nav_key"] == "runner"
    assert first["ui"]["html"].count('id="runner-root"') == 1

    second = _start_lesson(client, lesson)
    assert second["data"]["created"] is False
    assert second["data"]["session_id"] == session_id
    assert second["message_fa"] == "جلسهٔ نیمه‌تمام را ادامه دادی."
    assert LearningSession.objects.filter(user=user, lesson=lesson).count() == 1


@pytest.mark.django_db
def test_api_full_session_flow_masks_keys_and_replays_attempt(client, user, lesson):
    client.force_login(user)
    session_id = _start_lesson(client, lesson)["data"]["session_id"]
    current = _observe_to_first_exercise(client, session_id)
    order = current["order"]
    objective_event = LearningSession.objects.get(pk=session_id).events.get(event_type="objectives_seen")
    assert objective_event.payload == {"confirmed_ready": True}

    presented = _ok_post(client, f"/api/v1/sessions/{session_id}/present/{order}/")
    snapshot = presented["data"]["snapshot"]
    presentation_id = snapshot["current"]["exercise"]["presentation_id"]
    assert presentation_id
    assert snapshot["session"]["stage_key"] == "practice"
    assert presented["ui"]["html"]
    assert 'name="option_id"' in presented["ui"]["html"]

    activity = services.get_session_or_404(user, session_id).activities.get(order=order)
    correct = RevisionOption.objects.get(revision=activity.revision, is_correct=True)
    payload = {
        "presentation_id": presentation_id,
        "idempotency_key": uuid.uuid4().hex,
        "answer": {"type": "option", "option_id": str(correct.id)},
        "used_hint": False,
        "revealed": False,
    }
    attempt_url = f"/api/v1/sessions/{session_id}/attempts/{order}/"
    first = _ok_post(client, attempt_url, payload)
    assert first["data"]["snapshot"]["feedback"]["result"] == "correct_independent"
    assert first["ui"]["nav_key"] == "runner"
    assert 'class="answered-prompt"' in first["ui"]["html"]
    assert 'name="option_id"' not in first["ui"]["html"]

    serialized = json.dumps(first, ensure_ascii=False)
    for secret_key in ("is_correct", "correct_option", "accepted", "require_article"):
        assert secret_key not in serialized

    replay = _ok_post(client, attempt_url, payload)
    assert replay["data"]["snapshot"]["feedback"] == first["data"]["snapshot"]["feedback"]
    assert Attempt.objects.filter(session_id=session_id, idempotency_key=payload["idempotency_key"]).count() == 1

    wrong = RevisionOption.objects.filter(revision=activity.revision, is_correct=False).first()
    conflict = _post(
        client,
        attempt_url,
        {**payload, "answer": {"type": "option", "option_id": str(wrong.id)}},
    )
    assert conflict.status_code == 409
    assert conflict.json()["error"]["code"] == "conflict"
    assert Attempt.objects.filter(session_id=session_id, idempotency_key=payload["idempotency_key"]).count() == 1

    advanced = _ok_post(client, f"/api/v1/sessions/{session_id}/advance/")
    assert advanced["data"]["snapshot"]["current"]["order"] == order + 1
    assert advanced["ui"]["html"]
    version = advanced["data"]["snapshot"]["session"]["state_version"]
    fetched = client.get(f"/api/v1/sessions/{session_id}/")
    assert fetched.status_code == 200
    assert fetched.json()["data"]["snapshot"]["session"]["state_version"] == version


@pytest.mark.django_db
def test_api_server_recorded_hint_cannot_be_suppressed_by_client(client, user, lesson):
    client.force_login(user)
    session_id = _start_lesson(client, lesson)["data"]["session_id"]
    current = _observe_to_first_exercise(client, session_id)
    order = current["order"]
    presented = _ok_post(client, f"/api/v1/sessions/{session_id}/present/{order}/")
    _ok_post(client, f"/api/v1/sessions/{session_id}/hint/{order}/")
    presentation_id = presented["data"]["snapshot"]["current"]["exercise"]["presentation_id"]
    activity = services.get_session_or_404(user, session_id).activities.get(order=order)
    correct = RevisionOption.objects.get(revision=activity.revision, is_correct=True)
    payload = {
        "presentation_id": presentation_id,
        "idempotency_key": uuid.uuid4().hex,
        "answer": {"type": "option", "option_id": str(correct.id)},
        "used_hint": False,
    }

    first = _ok_post(client, f"/api/v1/sessions/{session_id}/attempts/{order}/", payload)

    assert first["data"]["snapshot"]["feedback"]["result"] == "correct_assisted"
    attempt = Attempt.objects.get(session_id=session_id, idempotency_key=payload["idempotency_key"])
    assert attempt.help_flags["hint"] is True

    replay = _ok_post(
        client,
        f"/api/v1/sessions/{session_id}/attempts/{order}/",
        {**payload, "used_hint": True},
    )
    assert replay["data"]["snapshot"]["feedback"] == first["data"]["snapshot"]["feedback"]
    assert Attempt.objects.filter(session_id=session_id).count() == 1


@pytest.mark.django_db
def test_api_hint_pause_resume_finish_and_cancel(client, user, lesson):
    client.force_login(user)
    session_id = _start_lesson(client, lesson)["data"]["session_id"]
    current = _observe_to_first_exercise(client, session_id)
    order = current["order"]
    _ok_post(client, f"/api/v1/sessions/{session_id}/present/{order}/")

    hinted = _ok_post(client, f"/api/v1/sessions/{session_id}/hint/{order}/")
    exercise = hinted["data"]["snapshot"]["current"]["exercise"]
    assert exercise["hints_shown"] == 1
    assert len(exercise["hints"]) == 1
    assert len(exercise["hints"]) <= exercise["hints_total"]
    assert exercise["hints"][0] in hinted["ui"]["html"]

    paused = _ok_post(client, f"/api/v1/sessions/{session_id}/pause/")
    assert paused["data"]["snapshot"]["session"]["state"] == SessionState.PAUSED
    resumed = _ok_post(client, f"/api/v1/sessions/{session_id}/resume/")
    assert resumed["data"]["snapshot"]["session"]["state"] == SessionState.ACTIVE

    finished = _ok_post(client, f"/api/v1/sessions/{session_id}/finish/", {"force": True})
    snapshot = finished["data"]["snapshot"]
    assert snapshot["session"]["state"] == SessionState.COMPLETED
    assert snapshot["current"]["kind"] == "summary"
    assert snapshot["summary"]["counts"]["incorrect"] == 0
    assert snapshot["summary"]["counts"]["skipped"] > 0
    assert finished["ui"]["nav_key"] == "runner"

    repeated = _ok_post(client, f"/api/v1/sessions/{session_id}/finish/", {"force": True})
    assert repeated["data"]["snapshot"]["summary"] == snapshot["summary"]

    other_id = _start_lesson(client, lesson)["data"]["session_id"]
    cancelled = _ok_post(client, f"/api/v1/sessions/{other_id}/cancel/")
    assert cancelled["redirect"] == reverse("curriculum:today")
    assert cancelled["message_fa"] == "جلسه لغو شد؛ کارهای انجام‌شده محفوظ ماند."
    session = LearningSession.objects.get(pk=other_id)
    assert session.state == SessionState.ABANDONED
    assert not session.activities.exclude(result="").exists()


@pytest.mark.django_db
def test_api_observation_drops_unknown_and_non_boolean_payloads(client, user, lesson):
    client.force_login(user)
    session_id = _start_lesson(client, lesson)["data"]["session_id"]
    order = _start_lesson(client, lesson)["data"]["snapshot"]["current"]["order"]
    _ok_post(
        client,
        f"/api/v1/sessions/{session_id}/observe/{order}/",
        {"payload": {"confirmed_ready": True, "debug": "do not store"}},
    )
    activity = LearningSession.objects.get(pk=session_id).activities.get(order=order)
    event = activity.events.get()
    assert event.payload == {}

    next_order = activity.order + 1
    _ok_post(
        client,
        f"/api/v1/sessions/{session_id}/observe/{next_order}/",
        {"payload": {"confirmed_ready": "true"}},
    )
    event = LearningSession.objects.get(pk=session_id).activities.get(order=next_order).events.get()
    assert event.payload == {}


@pytest.mark.django_db
def test_api_review_start_resumes_and_masks_production_target(client, user, finished_lesson_session):
    ReviewCard.objects.filter(user=user).update(due_at=timezone.now() - timedelta(minutes=5))
    session, created = services.start_review_session(user=user)
    assert created is True
    while session.current_activity.payload.get("direction") != "production":
        activity = session.current_activity
        presentation = services.present_activity(user=session.user, session_id=session.id, order=activity.order)
        services.submit_attempt(
            user=session.user,
            session_id=session.id,
            order=activity.order,
            presentation_id=str(presentation.id),
            idempotency_key=uuid.uuid4().hex,
            answer={"type": "option", "option_id": str(activity.payload["policy"]["correct_option"])},
        )
        services.advance(user=session.user, session_id=session.id)
        session.refresh_from_db()

    client.force_login(user)
    body = _ok_post(client, "/api/v1/sessions/", {"mode": "review"})
    assert body["data"]["created"] is False
    assert body["data"]["session_id"] == str(session.id)
    target = body["data"]["snapshot"]["current"]["review_item"]["target"]
    assert target["base_form"] == ""

    current = body["data"]["snapshot"]["current"]
    presented = _ok_post(client, f"/api/v1/sessions/{session.id}/present/{current['order']}/")
    target = presented["data"]["snapshot"]["current"]["review_item"]["target"]
    assert target["base_form"] == ""
    # Production is four German options now: the correct form is one of
    # four tappable choices, never singled out as the prompt.
    assert presented["ui"]["html"].count('name="option_id"') >= 4


@pytest.mark.django_db
def test_api_remediation_start_resumes_existing_session(client, user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    _drive_to_first_exercise(user, session)
    activity = session.current_activity
    presentation = services.present_activity(user=user, session_id=session.id, order=activity.order)
    wrong = RevisionOption.objects.filter(revision=activity.revision, is_correct=False).first()
    services.submit_attempt(
        user=user,
        session_id=session.id,
        order=activity.order,
        presentation_id=str(presentation.id),
        idempotency_key=uuid.uuid4().hex,
        answer={"type": "option", "option_id": str(wrong.id)},
    )
    ErrorInstance.objects.filter(user=user).update(next_check_at=timezone.now() - timedelta(minutes=1))

    client.force_login(user)
    first = _ok_post(client, "/api/v1/sessions/", {"mode": "remediation"})
    assert first["data"]["created"] is True
    assert first["data"]["snapshot"]["session"]["mode"] == SessionMode.REMEDIATION
    second = _ok_post(client, "/api/v1/sessions/", {"mode": "remediation"})
    assert second["data"]["created"] is False
    assert second["data"]["session_id"] == first["data"]["session_id"]


@pytest.mark.django_db
def test_api_remediation_created_uses_service_provenance_after_stale_lookup(client, user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    _drive_to_first_exercise(user, session)
    activity = session.current_activity
    presentation = services.present_activity(user=user, session_id=session.id, order=activity.order)
    wrong = RevisionOption.objects.filter(revision=activity.revision, is_correct=False).first()
    services.submit_attempt(
        user=user,
        session_id=session.id,
        order=activity.order,
        presentation_id=str(presentation.id),
        idempotency_key=uuid.uuid4().hex,
        answer={"type": "option", "option_id": str(wrong.id)},
    )
    ErrorInstance.objects.filter(user=user).update(next_check_at=timezone.now() - timedelta(minutes=1))
    winner, created = mistake_services.start_remediation_session(user)
    assert created is True
    client.force_login(user)
    real_filter = LearningSession.objects.filter
    calls = 0

    def stale_first_lookup(*args, **kwargs):
        nonlocal calls
        calls += 1
        if calls == 1:
            return LearningSession.objects.none()
        return real_filter(*args, **kwargs)

    with patch.object(LearningSession.objects, "filter", side_effect=stale_first_lookup):
        body = _ok_post(client, "/api/v1/sessions/", {"mode": "remediation"})

    assert body["data"]["created"] is False
    assert body["data"]["session_id"] == str(winner.id)


@pytest.mark.django_db
def test_api_remediation_resumes_an_open_review_session(client, user, finished_lesson_session):
    ReviewCard.objects.filter(user=user).update(due_at=timezone.now() - timedelta(minutes=5))
    review_session, _ = services.start_review_session(user=user)
    client.force_login(user)

    body = _ok_post(client, "/api/v1/sessions/", {"mode": "remediation"})

    assert body["data"]["created"] is False
    assert body["data"]["session_id"] == str(review_session.id)
    assert body["data"]["snapshot"]["session"]["mode"] == SessionMode.REVIEW
    assert body["message_fa"] == "جلسهٔ نیمه‌تمام را ادامه دادی."
    assert LearningSession.objects.filter(
        user=user, state__in=[SessionState.ACTIVE, SessionState.PAUSED]
    ).exclude(mode=SessionMode.LESSON).count() == 1

    ErrorInstance.objects.filter(user=user).update(next_check_at=timezone.now() + timedelta(days=1))
    resumed = _ok_post(client, "/api/v1/sessions/", {"mode": "remediation"})
    assert resumed["data"]["created"] is False
    assert resumed["data"]["session_id"] == str(review_session.id)
    assert resumed["message_fa"] == "جلسهٔ نیمه‌تمام را ادامه دادی."


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("payload", "status", "code"),
    [
        ({"mode": "unknown"}, 422, "invalid"),
        ({"mode": "lesson", "lesson": "missing-lesson"}, 404, "not_found"),
        ({"mode": "review"}, 422, "invalid"),
        ({"mode": "remediation"}, 200, None),
    ],
)
def test_api_start_validates_mode_and_availability(client, user, payload, status, code):
    client.force_login(user)
    response = _post(client, "/api/v1/sessions/", payload)
    assert response.status_code == status
    body = response.json()
    if code:
        assert body["ok"] is False
        assert body["error"]["code"] == code
    else:
        assert body["ok"] is True
        assert body["data"] == {}
        assert body["redirect"] is None
        assert body["message_fa"] == "فعلاً خطایی برای تمرین آماده نیست."


@pytest.mark.django_db
def test_api_session_requires_login(client, user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    response = client.get(f"/api/v1/sessions/{session.id}/")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "auth_required"
    response = client.post(
        "/api/v1/sessions/", data="{}", content_type="application/json"
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "auth_required"


@pytest.mark.django_db
def test_api_session_rejects_wrong_methods(client, user, lesson):
    client.force_login(user)
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    response = client.get(f"/api/v1/sessions/{session.id}/present/0/")
    assert response.status_code == 405
    assert response.json()["error"]["code"] == "method_not_allowed"
    response = client.post(
        f"/api/v1/sessions/{session.id}/", data="{}", content_type="application/json"
    )
    assert response.status_code == 405
    assert response.json()["error"]["code"] == "method_not_allowed"


@pytest.mark.django_db
def test_api_session_ownership_probes_are_indistinguishable(client, user, second_user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    client.force_login(second_user)
    missing = client.get(f"/api/v1/sessions/{uuid.uuid4()}/").json()
    foreign = client.get(f"/api/v1/sessions/{session.id}/").json()
    assert missing["error"]["code"] == foreign["error"]["code"] == "not_found"
    assert missing["error"]["message_fa"] == foreign["error"]["message_fa"]

    response = _post(client, f"/api/v1/sessions/{session.id}/pause/")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"
    session.refresh_from_db()
    assert session.state == SessionState.ACTIVE


@pytest.mark.django_db
def test_every_session_post_requires_valid_csrf(user, lesson):
    client = Client(enforce_csrf_checks=True)
    client.force_login(user)
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    session_id = session.id
    client.get(reverse("accounts:login"))
    urls = [
        "/api/v1/sessions/",
        f"/api/v1/sessions/{session_id}/present/0/",
        f"/api/v1/sessions/{session_id}/attempts/0/",
        f"/api/v1/sessions/{session_id}/hint/0/",
        f"/api/v1/sessions/{session_id}/observe/0/",
        f"/api/v1/sessions/{session_id}/advance/",
        f"/api/v1/sessions/{session_id}/pause/",
        f"/api/v1/sessions/{session_id}/resume/",
        f"/api/v1/sessions/{session_id}/cancel/",
        f"/api/v1/sessions/{session_id}/finish/",
    ]
    for url in urls:
        for headers in ({}, {"HTTP_X_CSRFTOKEN": "invalid"}):
            response = client.post(
                url, data="{}", content_type="application/json", **headers
            )
            assert response.status_code == 403, url
            assert response.json()["error"]["code"] == "csrf_failed"


@pytest.mark.django_db
@pytest.mark.parametrize("endpoint", ["start", "attempt", "observe", "finish"])
def test_api_session_rejects_malformed_json(client, user, lesson, endpoint):
    client.force_login(user)
    session_id = _start_lesson(client, lesson)["data"]["session_id"]
    urls = {
        "start": "/api/v1/sessions/",
        "attempt": f"/api/v1/sessions/{session_id}/attempts/0/",
        "observe": f"/api/v1/sessions/{session_id}/observe/0/",
        "finish": f"/api/v1/sessions/{session_id}/finish/",
    }
    response = client.post(
        urls[endpoint],
        data="{not-json",
        content_type="application/json",
        HTTP_X_CSRFTOKEN=_csrf(client),
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid"


@pytest.mark.django_db
@pytest.mark.parametrize(
    "patch",
    [
        {"answer": []},
        {"idempotency_key": 123},
        {"used_hint": "false"},
        {"revealed": 1},
    ],
)
def test_api_attempt_rejects_malformed_field_types(client, user, lesson, patch):
    client.force_login(user)
    session_id = _start_lesson(client, lesson)["data"]["session_id"]
    current = _observe_to_first_exercise(client, session_id)
    presented = _ok_post(client, f"/api/v1/sessions/{session_id}/present/{current['order']}/")
    presentation_id = presented["data"]["snapshot"]["current"]["exercise"]["presentation_id"]
    response = _post(
        client,
        f"/api/v1/sessions/{session_id}/attempts/{current['order']}/",
        {
            "presentation_id": presentation_id,
            "idempotency_key": uuid.uuid4().hex,
            "answer": {"type": "option", "option_id": str(uuid.uuid4())},
            **patch,
        },
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid"
    assert response.json()["error"]["message_fa"] == "دادهٔ ارسال پاسخ نامعتبر است."


@pytest.mark.django_db
def test_api_finish_rejects_non_boolean_force(client, user, lesson):
    client.force_login(user)
    session_id = _start_lesson(client, lesson)["data"]["session_id"]
    response = _post(client, f"/api/v1/sessions/{session_id}/finish/", {"force": "false"})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid"
    session = LearningSession.objects.get(pk=session_id)
    assert session.state == SessionState.ACTIVE


@pytest.mark.django_db
def test_api_stale_presentation_conflicts_without_new_attempt(client, user, lesson):
    client.force_login(user)
    session_id = _start_lesson(client, lesson)["data"]["session_id"]
    current = _observe_to_first_exercise(client, session_id)
    order = current["order"]
    presentation_id = _ok_post(
        client, f"/api/v1/sessions/{session_id}/present/{order}/"
    )["data"]["snapshot"]["current"]["exercise"]["presentation_id"]
    activity = services.get_session_or_404(user, session_id).activities.get(order=order)
    correct = RevisionOption.objects.get(revision=activity.revision, is_correct=True)
    payload = {
        "presentation_id": presentation_id,
        "idempotency_key": uuid.uuid4().hex,
        "answer": {"type": "option", "option_id": str(correct.id)},
    }
    _ok_post(client, f"/api/v1/sessions/{session_id}/attempts/{order}/", payload)
    _ok_post(client, f"/api/v1/sessions/{session_id}/advance/")
    response = _post(
        client,
        f"/api/v1/sessions/{session_id}/attempts/{order}/",
        {**payload, "idempotency_key": uuid.uuid4().hex},
    )
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "conflict"
    assert Attempt.objects.filter(session_id=session_id).count() == 1
