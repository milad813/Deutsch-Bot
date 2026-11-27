"""AC16: a listening item with no working audio can be skipped honestly."""
import pytest

from apps.exercises.models import ExerciseKind
from apps.learning import services

pytestmark = pytest.mark.django_db


def _listening(session):
    return session.activities.get(revision__exercise__kind=ExerciseKind.LISTENING_CHOICE)


def _advance_to_listening(user, session):
    from tests.test_learning_flow import _answer_for

    activity = _listening(session)
    while True:
        session.refresh_from_db()
        current = session.current_activity
        assert current is not None
        if current.order == activity.order:
            return activity
        if current.kind in {"objectives_intro", "dialog_reading", "vocab_intro"}:
            services.observe_activity(user=user, session_id=session.id, order=current.order, payload={})
        elif current.kind == "exercise":
            presentation = services.present_activity(user=user, session_id=session.id, order=current.order)
            services.submit_attempt(
                user=user, session_id=session.id, order=current.order,
                presentation_id=str(presentation.id), idempotency_key=__import__("uuid").uuid4().hex,
                answer=_answer_for(session, current.order, presentation),
            )
            services.advance(user=user, session_id=session.id)
        else:
            raise AssertionError(f"unexpected activity before listening: {current.kind}")


def test_listening_can_be_marked_unavailable_and_advanced(user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    activity = _advance_to_listening(user, session)

    services.mark_unavailable(user=user, session_id=session.id, order=activity.order)

    activity.refresh_from_db()
    session.refresh_from_db()
    assert activity.state == "unavailable"
    assert activity.result == "unavailable"
    assert session.current_activity.order == activity.order + 1


def test_unavailable_skips_srs_and_accuracy(user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    activity = _advance_to_listening(user, session)
    services.mark_unavailable(user=user, session_id=session.id, order=activity.order)

    summary = services.finish(user=user, session_id=session.id, force=True)
    assert summary["counts"]["unavailable"] == 1
    assert summary["counts"]["incorrect"] == 0


def test_mark_unavailable_is_idempotent(user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    activity = _advance_to_listening(user, session)
    services.mark_unavailable(user=user, session_id=session.id, order=activity.order)
    services.mark_unavailable(user=user, session_id=session.id, order=activity.order)

    session.refresh_from_db()
    assert session.current_activity.order == activity.order + 1


def test_runner_offers_the_unavailable_fallback(client, user, lesson):
    client.force_login(user)
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    activity = _advance_to_listening(user, session)
    html = client.get(f"/learn/sessions/{session.id}/").content.decode()
    assert f"/sessions/{session.id}/unavailable/{activity.order}/" in html
