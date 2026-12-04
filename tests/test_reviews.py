"""Review scheduling and review-session tests (spec 12, AC01 review part)."""
import uuid
from datetime import timedelta

import pytest
from django.utils import timezone

from apps.content.models import Example, Sense
from apps.learning import services
from apps.learning.models import ActivityState, ResultCategory, SessionMode
from apps.mistakes import services as mistakes_services
from apps.mistakes.models import ErrorInstance, ErrorStatus
from apps.reviews import services as review_services
from apps.reviews.models import ReviewCard, ReviewDirection, ReviewEvent
from tests.test_learning_flow import _token_answer


@pytest.fixture
def finished_lesson_session(user, lesson):
    """Complete the whole reference lesson so review cards exist."""
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    while True:
        session.refresh_from_db()
        current = session.current_activity
        if current is None or current.kind == "summary":
            break
        if current.kind in {"exercise", "assessment_item", "review_warmup_item"}:
            presentation = services.present_activity(user=user, session_id=session.id, order=current.order)
            answer = _lesson_correct_answer(current)
            services.submit_attempt(
                user=user, session_id=session.id, order=current.order,
                presentation_id=str(presentation.id), idempotency_key=uuid.uuid4().hex,
                answer=answer,
            )
            services.advance(user=user, session_id=session.id)
        else:
            services.observe_activity(user=user, session_id=session.id, order=current.order, payload={})
    services.finish(user=user, session_id=session.id)
    session.refresh_from_db()
    return session


def _lesson_correct_answer(activity):
    from apps.exercises.models import RevisionOption

    kind = activity.revision.exercise.kind
    if kind in {"reading_question", "recognition_meaning", "cloze_choice", "listening_choice"}:
        correct = RevisionOption.objects.get(revision=activity.revision, is_correct=True)
        return {"type": "option", "option_id": str(correct.id)}
    if kind == "typed_recall":
        return {"type": "text", "value": "der Name"}
    if kind == "reorder":
        return _token_answer(activity)
    if kind == "cloze_typed":
        # resolve from the authored policy (tests run server-side, answer keys allowed)
        return {"type": "text", "value": activity.revision.answer_policy.payload["accepted"][0]}
    if kind == "transform":
        return {"type": "text", "value": "Wie heißt du?"}
    title = activity.revision.prompt.get("title_fa", "")
    if "انتقالی" in title:
        return {"type": "text", "value": "Ich heiße Reza und ich wohne in Tabriz."}
    if "شهر" in title:
        return {"type": "text", "value": "Ich wohne in Shiraz."}
    if "معرفی" in title:
        return {"type": "text", "value": "Ich komme aus Tabriz."}
    return {"type": "text", "value": "Ich heiße Milad."}


def test_lesson_finish_creates_directional_cards(user, finished_lesson_session):
    cards = ReviewCard.objects.filter(user=user)
    assert cards.count() == 10  # 5 items × 2 directions (spec 12.1)
    for direction in (ReviewDirection.RECOGNITION, ReviewDirection.PRODUCTION):
        assert cards.filter(direction=direction).count() == 5
    now = timezone.now()
    first_due = cards.order_by("due_at").first()
    expected = finished_lesson_session.completed_at + timedelta(days=1)
    assert abs((first_due.due_at - expected).total_seconds()) < 5


def test_cards_not_duplicated_on_repeated_lesson(user, lesson, finished_lesson_session):
    session2, _ = services.start_lesson_session(user=user, lesson=lesson)
    services.finish(user=user, session_id=session2.id, force=True)
    assert ReviewCard.objects.filter(user=user).count() == 10


def test_no_due_cards_for_new_lesson_user(user, lesson):
    """Fresh user: review queue is honestly empty (no invented stats)."""
    assert review_services.due_cards(user).count() == 0


def _review_answer(activity):
    payload = activity.payload
    if payload["direction"] == "recognition":
        return {"type": "option", "option_id": str(payload["policy"]["correct_option"])}
    target = payload["target"]
    if target["pos"] == "noun":
        return {"type": "text", "value": "Name"}  # article missing → partial
    return {"type": "text", "value": target["base_form"]}


def test_review_session_flow_and_rescheduling(user, finished_lesson_session):
    ReviewCard.objects.filter(user=user).update(due_at=timezone.now() - timedelta(minutes=5))
    assert review_services.due_cards(user).count() == 10

    session, created = services.start_review_session(user=user)
    assert created is True
    items = session.activities.filter(kind="review_warmup_item")
    assert items.count() == 5
    assert session.current_activity.order == 0

    # one card per target: the harder production direction wins over recognition
    assert all(a.payload["direction"] == "production" for a in items)
    recognition_items = [a for a in items if a.payload["direction"] == "recognition"]
    assert len(recognition_items) == 0

    while True:
        session.refresh_from_db()
        current = session.current_activity
        if current is None or current.kind == "summary":
            break
        presentation = services.present_activity(user=user, session_id=session.id, order=current.order)
        services.submit_attempt(
            user=user, session_id=session.id, order=current.order,
            presentation_id=str(presentation.id), idempotency_key=uuid.uuid4().hex,
            answer=_review_answer(current),
        )
        services.advance(user=user, session_id=session.id)

    # submit already applied the scheduling result per item (same transaction)
    correct_events = ReviewEvent.objects.filter(result="correct_independent", card__user=user).count()
    partial_events = ReviewEvent.objects.filter(result="partially_correct", card__user=user).count()
    assert correct_events == 4  # 4 non-noun production items
    assert partial_events == 1  # noun production without the article

    noun_card = ReviewCard.objects.filter(user=user, direction=ReviewDirection.PRODUCTION).get(
        target_id__in=[a.payload["target"]["sense_id"] for a in items if a.payload["target"]["pos"] == "noun"]
    )
    assert noun_card.last_result == "partially_correct"


def test_review_snapshot_production_hides_german_before_answer(user, finished_lesson_session):
    # production cards due first so the first review item is a production item
    ReviewCard.objects.filter(user=user).update(due_at=timezone.now() - timedelta(minutes=5))
    ReviewCard.objects.filter(user=user, direction="recognition").update(
        due_at=timezone.now() + timedelta(minutes=30)
    )
    session, _ = services.start_review_session(user=user)
    snapshot = services.get_snapshot(user=user, session_id=session.id)
    current = snapshot["current"]
    assert current["kind"] == "review_warmup_item"
    assert current["review_item"]["direction"] == "production"
    assert current["review_item"]["target"]["base_form"] == ""  # German hidden
    assert current["review_item"]["target"]["meaning_fa"] != ""


def test_review_snapshot_hides_english_before_answer(user, finished_lesson_session):
    ReviewCard.objects.filter(user=user).update(due_at=timezone.now() - timedelta(minutes=5))
    ReviewCard.objects.filter(user=user, direction="recognition").update(
        due_at=timezone.now() + timedelta(minutes=30)
    )
    card = ReviewCard.objects.filter(user=user, direction="production").first()
    card.due_at = timezone.now() - timedelta(minutes=10)
    card.save(update_fields=["due_at"])
    sense = Sense.objects.get(pk=card.target_id)
    sense.meaning_en = "test meaning"
    sense.save(update_fields=["meaning_en"])
    example = Example.objects.filter(sense=sense).first()
    if example:
        example.text_en = "test example"
        example.save(update_fields=["text_en"])

    session, _ = services.start_review_session(user=user)
    snapshot = services.get_snapshot(user=user, session_id=session.id)
    target = snapshot["current"]["review_item"]["target"]
    assert target["meaning_en"] == ""
    assert target["example_en"] == ""

    activity = session.current_activity
    activity.state = ActivityState.EVALUATED
    activity.save(update_fields=["state"])
    answered = services.get_snapshot(user=user, session_id=session.id)
    target = answered["current"]["review_item"]["target"]
    assert target["meaning_en"] == "test meaning"
    assert target["example_en"] == "test example"


def test_wrong_review_preserves_target_identity(user, finished_lesson_session):
    ErrorInstance.objects.filter(user=user).delete()
    ReviewCard.objects.filter(user=user).update(due_at=timezone.now() - timedelta(minutes=5))
    ReviewCard.objects.filter(user=user, direction="recognition").update(
        due_at=timezone.now() + timedelta(minutes=30)
    )
    session, _ = services.start_review_session(user=user)
    activity = session.current_activity
    presentation = services.present_activity(user=user, session_id=session.id, order=activity.order)

    services.submit_attempt(
        user=user,
        session_id=session.id,
        order=activity.order,
        presentation_id=str(presentation.id),
        idempotency_key=uuid.uuid4().hex,
        answer={"type": "text", "value": "totally wrong"},
    )

    error = ErrorInstance.objects.get(user=user, attempt__activity=activity)
    target = activity.payload["target"]
    assert error.target_type == target["kind"]
    assert str(error.target_id) == target["sense_id"]
    assert error.revision_id is None


def test_review_mistake_can_be_remediated(user, finished_lesson_session):
    ErrorInstance.objects.filter(user=user).delete()
    ReviewCard.objects.filter(user=user).update(due_at=timezone.now() - timedelta(minutes=5))
    review_session, _ = services.start_review_session(user=user)
    activity = review_session.current_activity
    presentation = services.present_activity(
        user=user, session_id=review_session.id, order=activity.order
    )
    if activity.payload["direction"] == "recognition":
        correct_id = activity.payload["policy"]["correct_option"]
        wrong_id = next(
            option["id"] for option in activity.payload["options"] if option["id"] != correct_id
        )
        answer = {"type": "option", "option_id": str(wrong_id)}
        correct_answer = {"type": "option", "option_id": str(correct_id)}
    else:
        answer = {"type": "text", "value": "totally wrong"}
        correct_answer = {
            "type": "text",
            "value": activity.payload["policy"]["display_answer"],
        }
    services.submit_attempt(
        user=user,
        session_id=review_session.id,
        order=activity.order,
        presentation_id=str(presentation.id),
        idempotency_key=uuid.uuid4().hex,
        answer=answer,
    )
    services.cancel(user=user, session_id=review_session.id)

    errors = ErrorInstance.objects.filter(user=user)
    assert errors.count() == 1
    assert errors.get().attempt.activity_id == activity.id
    remediation, _ = mistakes_services.start_remediation_session(user)

    assert remediation is not None
    assert remediation.mode == SessionMode.REMEDIATION
    remediation_activity = remediation.current_activity
    assert remediation_activity.kind == "review_warmup_item"
    assert remediation_activity.card_id == activity.card_id
    assert remediation_activity.payload["direction"] == activity.payload["direction"]
    presentation = services.present_activity(
        user=user, session_id=remediation.id, order=remediation_activity.order
    )
    evaluation, _ = services.submit_attempt(
        user=user,
        session_id=remediation.id,
        order=remediation_activity.order,
        presentation_id=str(presentation.id),
        idempotency_key=uuid.uuid4().hex,
        answer=correct_answer,
    )
    assert evaluation.result == ResultCategory.CORRECT_INDEPENDENT
    error = ErrorInstance.objects.get(user=user, attempt__activity=activity)
    assert error.status == ErrorStatus.PRACTICING


def test_wrong_review_answer_reschedules_sooner(user, finished_lesson_session):
    ReviewCard.objects.filter(user=user).update(due_at=timezone.now() - timedelta(minutes=5))
    ReviewCard.objects.filter(user=user, direction="recognition").update(
        due_at=timezone.now() + timedelta(minutes=30)
    )
    session, _ = services.start_review_session(user=user)
    item = session.current_activity
    assert item.payload["direction"] == "production"
    pres = services.present_activity(user=user, session_id=session.id, order=item.order)
    services.submit_attempt(
        user=user, session_id=session.id, order=item.order,
        presentation_id=str(pres.id), idempotency_key=uuid.uuid4().hex,
        answer={"type": "text", "value": "totally wrong"},
    )
    card = ReviewCard.objects.get(pk=item.card_id)
    assert card.last_result == "incorrect"
    assert ReviewEvent.objects.filter(card=card, result="incorrect").exists()
    assert card.due_at > timezone.now()  # FSRS relearning step, not erased
