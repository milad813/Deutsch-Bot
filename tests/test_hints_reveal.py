"""Hint and reveal flows through the real services (AC04, AC05, AC17, spec 15)."""
import uuid

import pytest

from apps.learning import services
from apps.learning.models import ActivityEvent, ActivityState, ResultCategory
from tests.test_learning_flow import _token_answer


@pytest.fixture
def session(user, lesson):
    return services.start_lesson_session(user=user, lesson=lesson)[0]


def _order_of(session, ex_key):
    for a in session.activities.order_by("order"):
        if a.revision_id and a.revision.exercise.source.endswith(f":{ex_key}"):
            return a.order
    raise AssertionError(f"exercise {ex_key} not in session")


def _drive_to(user, session, order):
    """Advance the session until `order` is current, answering what's needed
    (answers may be wrong — only the flow matters here)."""
    target_id = session.activities.get(order=order).id
    while True:
        session.refresh_from_db()
        current = session.current_activity
        if current is None or current.id == target_id:
            return current.order if current else order
        if current.kind in {"exercise", "assessment_item", "review_warmup_item"}:
            pres = services.present_activity(user=user, session_id=session.id, order=current.order)
            rendered = pres.rendered
            if rendered["type"] == "options":
                answer = {"type": "option", "option_id": str(rendered["items"][0]["option_id"])}
            elif rendered["type"] == "tokens":
                answer = _token_answer(current)
            else:
                answer = {"type": "text", "value": "das Buch"}
            services.submit_attempt(
                user=user, session_id=session.id, order=current.order,
                presentation_id=str(pres.id), idempotency_key=uuid.uuid4().hex,
                answer=answer,
            )
            services.advance(user=user, session_id=session.id)
        else:
            services.observe_activity(user=user, session_id=session.id, order=current.order, payload={})


def test_hint_flow_records_event_and_graded_assisted(user, session):
    order_e1 = _order_of(session, "e1")
    order_e1 = _drive_to(user, session, order_e1)  # e1 — 1 authored hint
    text = services.request_hint(user=user, session_id=session.id, order=order_e1)
    assert text  # authored hint text returned
    activity = session.activities.get(order=order_e1)
    assert activity.payload["hints_shown"] == 1
    event = ActivityEvent.objects.get(activity=activity, event_type="hint_requested")
    assert event.kind == "flow"

    pres = services.present_activity(user=user, session_id=session.id, order=order_e1)
    option_id = str(pres.rendered["items"][0]["option_id"])
    evaluation, _ = services.submit_attempt(
        user=user, session_id=session.id, order=order_e1,
        presentation_id=str(pres.id), idempotency_key=uuid.uuid4().hex,
        answer={"type": "option", "option_id": option_id},
        help_flags={"hint": True},
    )
    assert evaluation.result != ResultCategory.CORRECT_INDEPENDENT
    # a hint on a correct answer is assisted at best (AC04/AC17)
    assert evaluation.result in {ResultCategory.CORRECT_ASSISTED, ResultCategory.INCORRECT}


def test_second_hint_and_exhaustion(user, session):
    order_e3 = _order_of(session, "e3")  # typed_recall, 2 hints
    order_e3 = _drive_to(user, session, order_e3)
    first = services.request_hint(user=user, session_id=session.id, order=order_e3)
    second = services.request_hint(user=user, session_id=session.id, order=order_e3)
    assert first != second
    with pytest.raises(services.InvalidError):
        services.request_hint(user=user, session_id=session.id, order=order_e3)


def test_snapshot_shows_only_requested_hints(user, session):
    from apps.exercises.models import Hint

    order_e3 = _order_of(session, "e3")
    order_e3 = _drive_to(user, session, order_e3)
    activity = session.activities.get(order=order_e3)
    hint_texts = list(Hint.objects.filter(revision=activity.revision).values_list("text_fa", flat=True))
    services.request_hint(user=user, session_id=session.id, order=order_e3)
    snapshot = services.get_snapshot(user=user, session_id=session.id)
    exercise = snapshot["current"]["exercise"]
    assert exercise["hints_shown"] == 1
    assert exercise["hints"] == [hint_texts[0]]
    assert exercise["hints_total"] == 2
    # unshown hints stay server-side (no pre-answer leak)
    assert hint_texts[1] not in str(snapshot)


def test_reveal_with_empty_answer_is_revealed_not_incorrect(user, session):
    """«نمی‌دانم — نمایش پاسخ» (AC05): revealed category, no wrong penalty."""
    order_e3 = _order_of(session, "e3")
    order_e3 = _drive_to(user, session, order_e3)
    pres = services.present_activity(user=user, session_id=session.id, order=order_e3)
    evaluation, _ = services.submit_attempt(
        user=user, session_id=session.id, order=order_e3,
        presentation_id=str(pres.id), idempotency_key=uuid.uuid4().hex,
        answer={"type": "text", "value": ""},
        help_flags={"revealed": True},
    )
    assert evaluation.result == ResultCategory.REVEALED
    session.refresh_from_db()
    assert session.activities.get(order=order_e3).result == ResultCategory.REVEALED


def test_assessment_items_allow_no_help_at_all(user, session):
    """Assessment mode (spec 15): no hint, no reveal — answers stay independent."""
    # drive to the first assessment item (after 8 learning exercises)
    first_assessment = session.activities.filter(kind="assessment_item").order_by("order").first()
    first_assessment.order = _drive_to(user, session, first_assessment.order)
    with pytest.raises(services.InvalidError):
        services.request_hint(user=user, session_id=session.id, order=first_assessment.order)

    pres = services.present_activity(user=user, session_id=session.id, order=first_assessment.order)
    with pytest.raises(services.InvalidError):
        services.submit_attempt(
            user=user, session_id=session.id, order=first_assessment.order,
            presentation_id=str(pres.id), idempotency_key=uuid.uuid4().hex,
            answer={"type": "option", "option_id": "0"},
            help_flags={"revealed": True},
        )
