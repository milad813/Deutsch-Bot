"""Batch-1 hardening tests: open redirect, timezone, session races, 500→4xx."""
from datetime import timedelta

from unittest.mock import patch

import pytest
from django.db import IntegrityError
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from apps.accounts.middleware import UserTimezoneMiddleware
from apps.learning import services
from apps.learning.models import ActivityEvent, LearningSession, SessionState
from apps.mistakes import services as mistake_services
from apps.mistakes.models import ErrorInstance


# ---------------------------------------------------------------- timezone

def test_timezone_middleware_activates_user_tz(rf, user):
    user.timezone = "Asia/Tehran"
    user.save(update_fields=["timezone"])
    request = rf.get("/")
    request.user = user
    UserTimezoneMiddleware(lambda r: None)(request)
    assert timezone.get_current_timezone_name() == "Asia/Tehran"


def test_timezone_middleware_deactivates_for_anonymous(rf):
    from django.contrib.auth.models import AnonymousUser

    timezone.activate("Asia/Tehran")
    request = rf.get("/")
    request.user = AnonymousUser()
    UserTimezoneMiddleware(lambda r: None)(request)
    assert timezone.get_current_timezone_name() == "UTC"


def test_localdate_follows_learner_day_not_server_day():
    """20:30 UTC = 00:00+ Tehran next day: the learner's local date must be
    the Tehran day (AC18) — this is what streak/mistake policy rely on."""
    from datetime import datetime

    utc_moment = timezone.make_aware(datetime(2026, 11, 18, 20, 30))  # UTC
    timezone.activate("Asia/Tehran")
    assert str(timezone.localdate(utc_moment)) == "2026-11-19"
    timezone.deactivate()
    assert str(timezone.localdate(utc_moment)) == "2026-11-18"


# ---------------------------------------------------------------- login

@pytest.mark.django_db
def test_login_next_to_external_host_is_blocked(client, user):
    response = client.post(
        reverse("accounts:login") + "?next=https://evil.com",
        {"username": "learner", "password": "test-pass-123"},
    )
    assert response.status_code == 302
    assert "evil.com" not in response.url


@pytest.mark.django_db
def test_login_next_relative_path_is_allowed(client, user):
    user.has_onboarded = True
    user.save(update_fields=["has_onboarded"])
    response = client.post(
        reverse("accounts:login") + "?next=/today/",
        {"username": "learner", "password": "test-pass-123"},
    )
    assert response.status_code == 302
    assert response.url == "/today/"


# ---------------------------------------------------------------- races

@pytest.mark.django_db
def test_partial_unique_constraint_blocks_parallel_active_sessions(user, lesson):
    LearningSession.objects.create(user=user, lesson=lesson, mode="lesson", state="active")
    with pytest.raises(IntegrityError):
        LearningSession.objects.create(user=user, lesson=lesson, mode="lesson", state="active")


@pytest.mark.django_db
def test_start_remediation_session_is_idempotent(user, lesson):
    """Repeated clicks on «تمرین اشتباهات» resume the open session."""
    from apps.learning import services as ls

    session, _ = ls.start_lesson_session(user=user, lesson=lesson)
    # observe objectives + dialog so the first exercise becomes current
    ls.observe_activity(user=user, session_id=session.id, order=0, payload={})
    ls.observe_activity(user=user, session_id=session.id, order=1, payload={})
    session.refresh_from_db()
    # one wrong answer so the notebook has material
    from apps.exercises.models import RevisionOption

    activity = session.current_activity
    pres = services.present_activity(user=user, session_id=session.id, order=activity.order)
    wrong = RevisionOption.objects.filter(revision=activity.revision, is_correct=False).first()
    services.submit_attempt(
        user=user, session_id=session.id, order=activity.order,
        presentation_id=str(pres.id), idempotency_key="rem-1",
        answer={"type": "option", "option_id": str(wrong.id)},
    )

    first, first_created = mistake_services.start_remediation_session(user)
    second, second_created = mistake_services.start_remediation_session(user)
    assert first is not None
    assert first.id == second.id
    assert first_created is True
    assert second_created is False


@pytest.mark.django_db
def test_start_remediation_session_recovers_winning_concurrent_session(user, lesson):
    from apps.learning import services as ls
    from apps.exercises.models import RevisionOption

    lesson_session, _ = ls.start_lesson_session(user=user, lesson=lesson)
    ls.observe_activity(user=user, session_id=lesson_session.id, order=0, payload={})
    ls.observe_activity(user=user, session_id=lesson_session.id, order=1, payload={})
    lesson_session.refresh_from_db()
    activity = lesson_session.current_activity
    presentation = services.present_activity(user=user, session_id=lesson_session.id, order=activity.order)
    wrong = RevisionOption.objects.filter(revision=activity.revision, is_correct=False).first()
    services.submit_attempt(
        user=user,
        session_id=lesson_session.id,
        order=activity.order,
        presentation_id=str(presentation.id),
        idempotency_key="rem-race-error",
        answer={"type": "option", "option_id": str(wrong.id)},
    )

    from apps.learning.models import LearningSession, SessionMode, SessionState

    winner = LearningSession.objects.create(
        user=user,
        mode=SessionMode.REMEDIATION,
        state=SessionState.ACTIVE,
        time_budget_minutes=5,
    )
    real_create = LearningSession.objects.create

    def create_after_concurrent_winner(**kwargs):
        return real_create(**kwargs)

    with (
        patch.object(
            LearningSession.objects,
            "create",
            side_effect=create_after_concurrent_winner,
        ),
        patch.object(
            ls,
            "existing_open_session",
            side_effect=[None, winner],
        ) as existing_lookup,
    ):
        resumed, created = mistake_services.start_remediation_session(user)

    assert existing_lookup.call_count == 2
    assert resumed is not None
    assert resumed.id == winner.id
    assert resumed.mode == SessionMode.REMEDIATION
    assert created is False
    assert LearningSession.objects.filter(
        user=user,
        mode__in=[SessionMode.REVIEW, SessionMode.REMEDIATION],
        state__in=[SessionState.ACTIVE, SessionState.PAUSED],
    ).count() == 1


# ---------------------------------------------------------------- 4xx not 500

@pytest.fixture
def session(user, lesson):
    return services.start_lesson_session(user=user, lesson=lesson)[0]


def test_malformed_presentation_id_is_not_found(session, user):
    services.observe_activity(user=user, session_id=session.id, order=0, payload={})
    services.observe_activity(user=user, session_id=session.id, order=1, payload={})
    session.refresh_from_db()
    activity = session.current_activity  # order 2 — first exercise
    services.present_activity(user=user, session_id=session.id, order=activity.order)
    with pytest.raises(services.NotFoundError):
        services.submit_attempt(
            user=user, session_id=session.id, order=activity.order,
            presentation_id="'; DROP TABLE students; --",
            idempotency_key="bad-uuid-1",
            answer={"type": "option", "option_id": "x"},
        )


@pytest.mark.django_db
def test_observe_payload_is_whitelisted(client, user, lesson):
    from apps.learning import services as ls

    session, _ = ls.start_lesson_session(user=user, lesson=lesson)
    client.force_login(user)
    client.post(
        reverse("learning:observe", args=[session.id, 0]),
        {"payload": '{"confirmed_ready": true, "inject": {"a": 1}}'},
    )
    event = ActivityEvent.objects.filter(session=session, event_type="objectives_seen").first()
    assert event is not None
    assert event.payload == {}  # junk key dropped, observation still recorded


@pytest.mark.django_db
def test_observe_payload_oversized_is_dropped(client, user, lesson):
    from apps.learning import services as ls

    session, _ = ls.start_lesson_session(user=user, lesson=lesson)
    client.force_login(user)
    client.post(
        reverse("learning:observe", args=[session.id, 0]),
        {"payload": '{"confirmed_ready": true, "x": "' + "a" * 500 + '"}'},
    )
    event = ActivityEvent.objects.filter(session=session, event_type="objectives_seen").first()
    assert event is not None
    assert event.payload == {}  # oversized payload dropped, not stored
