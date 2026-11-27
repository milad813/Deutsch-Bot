"""FSRS adapter tests (spec 12.2/12.3) — real py-fsrs through the adapter.

Fuzzing is disabled in test settings, so identical cards + identical ratings
give identical schedules (deterministic, spec 12.3).
"""
import uuid

import pytest
from django.utils import timezone

from apps.learning import services
from apps.learning.models import ResultCategory
from apps.reviews import fsrs_adapter
from apps.reviews import services as review_services
from apps.reviews.models import ReviewCard, ReviewEvent


@pytest.fixture
def finished_lesson(user, lesson):
    """Finish the reference lesson so the 10 directional cards exist."""
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    services.finish(user=user, session_id=session.id, force=True)
    return session


def _make_cards(user, lesson, n=2):
    review_services.ensure_cards_for_lesson(user, lesson)
    return list(ReviewCard.objects.filter(user=user).order_by("due_at", "id")[:n])


def test_engine_label_records_library_version():
    label = fsrs_adapter.engine_label()
    assert label.startswith("fsrs:py-fsrs-")
    # the pinned library version is what gets recorded
    import fsrs
    from importlib.metadata import version
    assert fsrs_adapter._POLICY["version"] == f"py-fsrs-{version('fsrs')}"


def test_first_review_uses_rating_map_and_logs_vector(user, lesson, finished_lesson):
    card = _make_cards(user, lesson, n=1)[0]
    assert card.fsrs_state is None  # never reviewed under FSRS yet
    now = timezone.now()
    review_services.apply_result(card, ResultCategory.CORRECT_INDEPENDENT, now=now)
    card.refresh_from_db()
    assert card.algorithm == "fsrs"
    assert card.algorithm_version.startswith("py-fsrs-")
    # independent success is at most Good → still inside the learning steps,
    # never a multi-day jump on the first rating (spec 12.3)
    assert card.due_at <= now + timezone.timedelta(minutes=11)

    event = ReviewEvent.objects.get(card=card)
    assert event.algorithm.startswith("fsrs:")
    assert event.due_before is not None and event.due_after is not None
    assert event.state_after["schema_version"] == 1
    assert event.state_after["rating_policy"] == "v1"
    assert event.state_after["stability"] is not None


def test_wrong_is_again_not_hard_escape(user, lesson, finished_lesson):
    card = _make_cards(user, lesson, n=1)[0]
    now = timezone.now()
    review_services.apply_result(card, ResultCategory.INCORRECT, now=now)
    card.refresh_from_db()
    # Again on a learning-step card → due within minutes, not days
    assert card.due_at <= now + timezone.timedelta(minutes=11)
    assert card.due_at > now


def test_revealed_and_assisted_never_boost_the_schedule(user, lesson, finished_lesson):
    again_card, assisted_card = _make_cards(user, lesson, n=2)
    now = timezone.now()
    review_services.apply_result(again_card, ResultCategory.REVEALED, now=now)
    review_services.apply_result(assisted_card, ResultCategory.CORRECT_ASSISTED, now=now)
    again_card.refresh_from_db()
    assisted_card.refresh_from_db()
    # both map to non-Good ratings → near-term learning-step reschedule,
    # never a multi-day jump (spec 12.3)
    assert again_card.due_at < now + timezone.timedelta(days=1)
    assert assisted_card.due_at < now + timezone.timedelta(days=1)
    assert again_card.last_result == "revealed"
    assert assisted_card.last_result == "correct_assisted"


def test_schedule_is_deterministic_with_fuzzing_disabled(user, lesson, finished_lesson):
    card_a, card_b = _make_cards(user, lesson, n=2)
    now = timezone.now()
    review_services.apply_result(card_a, ResultCategory.CORRECT_INDEPENDENT, now=now)
    review_services.apply_result(card_b, ResultCategory.CORRECT_INDEPENDENT, now=now)
    card_a.refresh_from_db()
    card_b.refresh_from_db()
    assert card_a.due_at == card_b.due_at
    assert card_a.fsrs_state["card"]["stability"] == card_b.fsrs_state["card"]["stability"]


def test_second_review_serializes_and_deserializes_vector(user, lesson, finished_lesson):
    card = _make_cards(user, lesson, n=1)[0]
    now = timezone.now()
    review_services.apply_result(card, ResultCategory.CORRECT_INDEPENDENT, now=now)
    card.refresh_from_db()
    state_first = card.fsrs_state
    due_before = card.due_at
    review_services.apply_result(card, ResultCategory.CORRECT_INDEPENDENT, now=now + timezone.timedelta(minutes=15))
    card.refresh_from_db()
    # the stored vector was rebuilt from the serialized roundtrip, not reset:
    # the schedule moved forward and the ledger holds both events
    assert card.fsrs_state is not state_first
    assert card.due_at > due_before
    assert card.fsrs_state["schema_version"] == 1
    assert ReviewEvent.objects.filter(card=card).count() == 2
    assert ReviewEvent.objects.filter(card=card, state_after__isnull=False).count() == 2


def test_idempotent_attempt_never_double_applies_fsrs(user, lesson):
    """A duplicate submit with the same key returns the original evaluation —
    the card must not be rescheduled twice (spec 12.3 / AC09)."""
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    services.finish(user=user, session_id=session.id, force=True)
    review_services.ensure_cards_for_lesson(user, lesson)
    card = ReviewCard.objects.filter(user=user, direction="recognition").first()
    card.due_at = timezone.now() - timezone.timedelta(minutes=1)
    card.save(update_fields=["due_at"])

    session2, _ = services.start_review_session(user=user)
    item = session2.current_activity
    payload = item.payload
    pres = services.present_activity(user=user, session_id=session2.id, order=item.order)
    answer = {"type": "option", "option_id": str(payload["policy"]["correct_option"])}
    key = uuid.uuid4().hex
    services.submit_attempt(
        user=user, session_id=session2.id, order=item.order,
        presentation_id=str(pres.id), idempotency_key=key, answer=answer,
    )
    card.refresh_from_db()
    due_after_first = card.due_at
    services.submit_attempt(
        user=user, session_id=session2.id, order=item.order,
        presentation_id=str(pres.id), idempotency_key=key, answer=answer,
    )
    card.refresh_from_db()
    assert card.due_at == due_after_first
    assert ReviewEvent.objects.filter(card=card).count() == 1
