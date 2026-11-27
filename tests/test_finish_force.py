"""finish(force=...) semantics: discarding unanswered work must be explicit."""
import pytest

from apps.learning import services

pytestmark = pytest.mark.django_db


def test_finish_without_force_refuses_to_skip_unanswered_items(user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)

    with pytest.raises(services.ConflictError):
        services.finish(user=user, session_id=session.id)

    session.refresh_from_db()
    assert session.state == "active"


def test_forced_finish_marks_unanswered_items_skipped(user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)

    summary = services.finish(user=user, session_id=session.id, force=True)

    assert summary["counts"]["skipped"] > 0
    session.refresh_from_db()
    assert session.state == "completed"
