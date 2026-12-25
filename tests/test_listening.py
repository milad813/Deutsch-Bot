"""Listening P0: a TTS prompt whose German text is hidden until answer time."""
import uuid

import pytest

from apps.exercises.models import ExerciseKind, RevisionOption
from apps.learning import services
from tests.test_learning_flow import _correct_option_answer, _token_answer

pytestmark = pytest.mark.django_db


def _listening(session):
    return session.activities.get(revision__exercise__kind=ExerciseKind.LISTENING_CHOICE)


def _drive_to(user, session, target_order):
    target_id = session.activities.get(order=target_order).id
    while True:
        session.refresh_from_db()
        current = session.current_activity
        if current is None or current.id == target_id:
            return current.order if current else target_order
        if current.kind in {"exercise", "assessment_item", "review_warmup_item"}:
            pres = services.present_activity(user=user, session_id=session.id, order=current.order)
            rendered = pres.rendered
            if rendered["type"] == "options":
                answer = _correct_option_answer(current, pres)
            elif rendered["type"] == "tokens":
                answer = _token_answer(current)
            else:
                policy = current.revision.answer_policy.payload
                answer = {"type": "text", "value": (policy.get("accepted") or ["Ich heiße Milad"])[0]}
            services.submit_attempt(
                user=user, session_id=session.id, order=current.order,
                presentation_id=str(pres.id), idempotency_key=uuid.uuid4().hex, answer=answer,
            )
            services.advance(user=user, session_id=session.id)
        else:
            services.observe_activity(user=user, session_id=session.id, order=current.order, payload={})


def test_l01_listening_item_carries_audio_and_a_persian_question(user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    prompt = _listening(session).revision.prompt
    assert prompt["audio_de"]
    assert prompt["question_fa"]
    assert prompt["listen_note_fa"]


def test_listening_presents_persian_options_without_german_surface(user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    activity = _listening(session)
    activity.order = _drive_to(user, session, activity.order)
    presentation = services.present_activity(user=user, session_id=session.id, order=activity.order)

    assert presentation.rendered["type"] == "options"
    assert all(not item["de"] for item in presentation.rendered["items"])
    assert all(item["fa"] for item in presentation.rendered["items"])


def test_listening_grades_the_correct_option(user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    activity = _listening(session)
    activity.order = _drive_to(user, session, activity.order)
    presentation = services.present_activity(user=user, session_id=session.id, order=activity.order)
    correct = RevisionOption.objects.get(revision=activity.revision, is_correct=True)

    services.submit_attempt(
        user=user, session_id=session.id, order=activity.order,
        presentation_id=str(presentation.id), idempotency_key=uuid.uuid4().hex,
        answer={"type": "option", "option_id": str(correct.id)},
    )
    activity.refresh_from_db()
    assert activity.result == "correct_independent"


def test_showing_the_transcript_makes_the_answer_assisted(user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    activity = _listening(session)
    activity.order = _drive_to(user, session, activity.order)
    presentation = services.present_activity(user=user, session_id=session.id, order=activity.order)
    correct = RevisionOption.objects.get(revision=activity.revision, is_correct=True)

    services.submit_attempt(
        user=user, session_id=session.id, order=activity.order,
        presentation_id=str(presentation.id), idempotency_key=uuid.uuid4().hex,
        answer={"type": "option", "option_id": str(correct.id)},
        help_flags={"transcript_shown": True},
    )
    activity.refresh_from_db()
    assert activity.result == "correct_assisted"


def test_runner_page_labels_artificial_voice(client, user, lesson):
    client.force_login(user)
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    activity = _listening(session)
    activity.order = _drive_to(user, session, activity.order)
    html = client.get(f"/learn/sessions/{session.id}/").content.decode()
    assert "صدای رایانه‌ای" in html
    assert "Guten Tag! Wie heißen Sie?" not in html.split("data-speak=")[0]


def test_listening_autoplays_only_after_present(client, user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    activity = _listening(session)
    activity.order = _drive_to(user, session, activity.order)
    client.force_login(user)
    ready = client.get(f"/learn/sessions/{session.id}/").content.decode()
    assert "data-audio-toggle" in ready
    assert "data-autoplay-audio" not in ready

    services.present_activity(user=user, session_id=session.id, order=activity.order)
    rendered = client.get(f"/learn/sessions/{session.id}/").content.decode()
    assert "صدای رایانه‌ای" in rendered
    assert 'data-speak-auto="' in rendered
