"""End-to-end learning session tests — Phase A gates (AC01, AC02, AC09–AC14).

These run against real PostgreSQL through the command services, exactly the
path the UI views take. No LLM or external service is involved anywhere.
Activities are driven strictly in order, like the real runner UI does.
"""
import uuid

import pytest

from apps.exercises.models import RevisionOption
from apps.learning import services
from apps.learning.models import (
    ActivityEvent,
    ActivityState,
    Attempt,
    ResultCategory,
    SessionState,
)
from apps.reviews.models import ReviewCard


@pytest.fixture
def session(user, lesson):
    return services.start_lesson_session(user=user, lesson=lesson)[0]


def _present_and_submit(session, order, answer, help_flags=None, key=None):
    presentation = services.present_activity(user=session.user, session_id=session.id, order=order)
    evaluation, duplicate = services.submit_attempt(
        user=session.user,
        session_id=session.id,
        order=order,
        presentation_id=str(presentation.id),
        idempotency_key=key or uuid.uuid4().hex,
        answer=answer,
        help_flags=help_flags or {},
    )
    return evaluation, duplicate


def _correct_option(revision):
    return RevisionOption.objects.get(revision=revision, is_correct=True)


def _correct_option_answer(activity, presentation=None):
    """Correct tap for any rendered four-option item (authored or converted)."""
    activity.refresh_from_db()
    authored = RevisionOption.objects.filter(revision=activity.revision, is_correct=True).first()
    if authored is not None:
        return {"type": "option", "option_id": str(authored.id)}
    policy = activity.revision.answer_policy.payload or {}
    variants = policy.get("variants") or []
    vidx = (activity.payload or {}).get("variant_index") or 0
    if vidx and vidx <= len(variants):
        policy = {**policy, **((variants[vidx - 1].get("policy") or {}))}
    accepted = {str(v).casefold().strip(" .!?") for v in policy.get("accepted") or []}
    for key in ("display_answer", "model_de"):
        if policy.get(key):
            accepted.add(str(policy[key]).casefold().strip(" .!?"))
    for option_id, mapped in (activity.payload.get("mcq_map") or {}).items():
        if mapped.get("type") == "mcq_choice" and mapped.get("correct"):
            return {"type": "option", "option_id": option_id}
        if mapped.get("type") == "tokens" and mapped.get("order") == policy.get("correct_order"):
            return {"type": "option", "option_id": option_id}
        if mapped.get("type") == "text" and str(mapped.get("value", "")).casefold().strip(" .!?") in accepted:
            return {"type": "option", "option_id": option_id}
    patterns = policy.get("patterns") or []
    if patterns:
        segments = [" ".join(seg).casefold() for seg in patterns[0].get("segments") or []]
        for option_id, mapped in (activity.payload.get("mcq_map") or {}).items():
            value = str(mapped.get("value", "")).casefold()
            if mapped.get("type") == "text" and "…" not in value and all(seg in value for seg in segments):
                return {"type": "option", "option_id": option_id}
    items = (presentation.rendered.get("items") if presentation else []) or []
    if items:
        return {"type": "option", "option_id": str(items[0]["option_id"])}
    raise AssertionError("no correct option derivable")


def _token_answer(activity, *, correct=True):
    # Reorder items are four sentence options now; pick the option whose
    # mapped order is (in)correct.
    activity.refresh_from_db()
    mcq_map = activity.payload["mcq_map"]
    expected = activity.revision.answer_policy.payload["correct_order"]
    for option_id, mapped in mcq_map.items():
        if (mapped.get("order") == expected) == correct:
            return {"type": "option", "option_id": option_id}
    raise AssertionError("no matching reorder option")


def _answer_for(session, order, presentation=None):
    """Authored correct answers per exercise (and per presented variant),
    resolved from the seed data — tests run server-side, keys are allowed."""
    activity = session.activities.get(order=order)
    kind = activity.revision.exercise.kind
    variant_index = (presentation.rendered.get("variant_index") or 0) if presentation else 0
    if kind in {"reading_question", "recognition_meaning", "cloze_choice", "listening_choice"}:
        return {"type": "option", "option_id": str(_correct_option(activity.revision).id)}
    if kind == "typed_recall":
        return {"type": "text", "value": "der Name"}
    if kind == "reorder":
        if presentation is None:
            raise AssertionError("reorder answers require the opaque IDs from a presentation")
        return _token_answer(activity)
    if kind == "cloze_typed":
        # resolve from the authored policy (tests run server-side, answer keys allowed)
        return {"type": "text", "value": activity.revision.answer_policy.payload["accepted"][0]}
    if kind == "transform":
        return {"type": "text", "value": "Wie heißt du?"}  # same accepted form for the variant
    if kind == "guided_production":
        source = activity.revision.exercise.source.rsplit(":", 1)[-1]
        if variant_index and source == "e6":
            return {"type": "text", "value": "Mein Name ist Milad."}
        if variant_index and source == "e8":
            return {"type": "text", "value": "Ich wohne in Tabriz und ich heiße Reza."}
        if source == "e8":
            return {"type": "text", "value": "Ich heiße Reza und ich wohne in Tabriz."}
        if source == "e7":
            return {"type": "text", "value": "Ich wohne in Shiraz."}
        if source == "a4":
            return {"type": "text", "value": "Ich komme aus Tabriz."}
        return {"type": "text", "value": "Ich heiße Milad."}
    raise AssertionError(f"unhandled kind {kind}")


def _drive(user, session, resolver=None, until_summary=True):
    """Walk the session in order: observe content, answer exercises."""
    resolver = resolver or _answer_for
    while True:
        session.refresh_from_db()
        current = session.current_activity
        if current is None or current.kind == "summary":
            return current
        if current.kind in {"exercise", "assessment_item", "review_warmup_item"}:
            if current.state == ActivityState.UNAVAILABLE:
                services.advance(user=user, session_id=session.id)
                continue
            presentation = services.present_activity(user=user, session_id=session.id, order=current.order)
            answer = resolver(session, current.order, presentation)
            services.submit_attempt(
                user=user,
                session_id=session.id,
                order=current.order,
                presentation_id=str(presentation.id),
                idempotency_key=uuid.uuid4().hex,
                answer=answer,
            )
            services.advance(user=user, session_id=session.id)
        else:
            services.observe_activity(
                user=user, session_id=session.id, order=current.order, payload={"confirmed_ready": True}
            )


def _drive_to_first_exercise(user, session):
    """Observe objectives + dialog so the reading question becomes current."""
    services.observe_activity(user=user, session_id=session.id, order=0, payload={})
    services.observe_activity(user=user, session_id=session.id, order=1, payload={})
    session.refresh_from_db()
    return session.current_activity  # order 2 — reading question


def _drive_to_reorder(user, session):
    while True:
        session.refresh_from_db()
        current = session.current_activity
        if current.kind == "exercise" and current.revision.exercise.kind == "reorder":
            return current
        if current.kind in {"exercise", "assessment_item", "review_warmup_item"}:
            presentation = services.present_activity(user=user, session_id=session.id, order=current.order)
            services.submit_attempt(
                user=user,
                session_id=session.id,
                order=current.order,
                presentation_id=str(presentation.id),
                idempotency_key=uuid.uuid4().hex,
                answer=_answer_for(session, current.order, presentation),
            )
            services.advance(user=user, session_id=session.id)
        else:
            services.observe_activity(user=user, session_id=session.id, order=current.order, payload={})


def test_token_presentation_keeps_canonical_positions_server_side(user, session):
    """Reorder is four sentence options; the order map stays server-side."""
    activity = _drive_to_reorder(user, session)
    presentation = services.present_activity(user=user, session_id=session.id, order=activity.order)
    activity.refresh_from_db()

    snapshot = services.get_snapshot(user=user, session_id=session.id)
    rendered = snapshot["current"]["exercise"]["rendered"]
    items = rendered["items"]

    assert rendered["type"] == "options"
    assert len(items) == 4
    assert all(set(item) == {"option_id", "de", "fa"} for item in items)
    assert "mcq_map" not in str(snapshot)
    assert isinstance(activity.payload.get("mcq_map"), dict)
    assert set(activity.payload["mcq_map"]) == {item["option_id"] for item in items}
    assert presentation.rendered["items"] == items


def test_token_submission_uses_opaque_ids_and_rejects_canonical_indexes(user, session):
    activity = _drive_to_reorder(user, session)
    presentation = services.present_activity(user=user, session_id=session.id, order=activity.order)
    key = uuid.uuid4().hex

    with pytest.raises(services.InvalidError):
        services.submit_attempt(
            user=user,
            session_id=session.id,
            order=activity.order,
            presentation_id=str(presentation.id),
            idempotency_key=key,
            answer={"type": "option", "option_id": "0"},
        )
    assert not Attempt.objects.filter(activity=activity).exists()

    answer = _token_answer(activity)
    evaluation, duplicate = services.submit_attempt(
        user=user,
        session_id=session.id,
        order=activity.order,
        presentation_id=str(presentation.id),
        idempotency_key=key,
        answer=answer,
    )
    assert duplicate is False
    assert evaluation.result == ResultCategory.CORRECT_INDEPENDENT
    assert Attempt.objects.get(activity=activity).answer == answer

    services.advance(user=user, session_id=session.id)
    replay, duplicate = services.submit_attempt(
        user=user,
        session_id=session.id,
        order=activity.order,
        presentation_id=str(presentation.id),
        idempotency_key=key,
        answer=answer,
    )
    assert duplicate is True
    assert replay.id == evaluation.id


def test_session_structure(session):
    activities = list(session.activities.order_by("order"))
    kinds = [a.kind for a in activities]
    assert kinds[0] == "objectives_intro"
    assert kinds[1] == "dialog_reading"
    # comprehension question right after the input (spec 27)
    assert kinds[2] == "exercise"
    assert activities[2].revision.exercise.kind == "reading_question"
    # the lesson also trains listening before its vocabulary block
    assert any(
        a.revision and a.revision.exercise.kind == "listening_choice" for a in activities
    )
    assert kinds.count("vocab_intro") == 5
    first_vocab = kinds.index("vocab_intro")
    assert all(kind == "vocab_intro" for kind in kinds[first_vocab : first_vocab + 5])
    # end-of-lesson assessment stage: fresh items before the summary (spec 15)
    assert "assessment_item" in kinds
    assert kinds[-1] == "summary"
    assessment = [a for a in activities if a.kind == "assessment_item"]
    assert len(assessment) == 4
    assert all(a.exercise.source.endswith(f"a{i + 1}") for i, a in enumerate(assessment))
    assert session.current_activity.order == 0
    assert session.state == SessionState.ACTIVE


def test_ac01_full_lesson_without_llm(user, session):
    """A fresh user completes the whole lesson deterministically — no LLM key."""
    _drive(user, session)
    session.refresh_from_db()
    assert session.state == SessionState.ACTIVE
    assert session.current_activity.kind == "summary"

    summary = services.finish(user=user, session_id=session.id)
    counts = summary["counts"]
    assert counts["correct_independent"] == 11
    assert counts["incorrect"] == 0
    assert counts["skipped"] == 0
    assert summary["observations_count"] == 7
    # assessment reported separately from practice counts (spec 15)
    assert summary["assessment"]["grammar"]["tested"] == 2  # a2 + a3
    assert summary["assessment"]["grammar"]["correct_independent"] == 2
    assert summary["assessment"]["writing"]["correct_independent"] == 1  # a4
    assert summary["assessment"]["vocabulary"]["correct_independent"] == 1  # a1
    # assessment attempts exist but never leak into the practice total
    assert counts["correct_independent"] == 11  # 11 learning exercises only
    # directional review cards: 5 items × 2 directions (spec 12.1)
    assert summary["review_cards_new"] == 10
    assert ReviewCard.objects.filter(user=user).count() == 10
    # idempotent finish
    assert services.finish(user=user, session_id=session.id) == summary


def test_ac02_observation_is_not_a_correct_answer(user, session):
    _drive_to_first_exercise(user, session)  # observes orders 0 and 1
    _present_and_submit(session, 2, _answer_for(session, 2))
    services.advance(user=user, session_id=session.id)
    # the listening item follows the reading question
    _present_and_submit(session, 3, _answer_for(session, 3))
    services.advance(user=user, session_id=session.id)
    session.refresh_from_db()
    assert session.current_activity.order == 4  # first vocab intro

    services.observe_activity(user=user, session_id=session.id, order=4, payload={"confirmed_ready": True})
    vocab_activity = session.activities.get(order=4)
    assert vocab_activity.state == ActivityState.COMPLETED
    assert vocab_activity.result == ""  # observations carry no result category
    assert not Attempt.objects.filter(activity=vocab_activity).exists()
    event = ActivityEvent.objects.filter(activity=vocab_activity, event_type="vocab_seen").get()
    assert event.kind == "observation"
    assert session.events.filter(kind="observation").count() == 3  # objectives + dialog + vocab


def test_ac09_duplicate_submit_returns_original(user, session):
    """Same form submitted twice (double click / flaky retry): the original
    evaluation is returned, only one attempt exists."""
    _drive_to_first_exercise(user, session)
    presentation = services.present_activity(user=user, session_id=session.id, order=2)
    key = uuid.uuid4().hex
    answer = _answer_for(session, 2)
    first, dup1 = services.submit_attempt(
        user=user, session_id=session.id, order=2,
        presentation_id=str(presentation.id), idempotency_key=key, answer=answer,
    )
    # exact same payload (same presentation id, same key) — like a double click
    second, dup2 = services.submit_attempt(
        user=user, session_id=session.id, order=2,
        presentation_id=str(presentation.id), idempotency_key=key, answer=answer,
    )
    assert dup1 is False and dup2 is True
    assert first.id == second.id
    assert Attempt.objects.filter(session=session, idempotency_key=key).count() == 1


@pytest.mark.parametrize("state_change", ["pause", "advance"])
def test_ac09_replay_survives_session_state_change(user, session, state_change):
    _drive_to_first_exercise(user, session)
    presentation = services.present_activity(user=user, session_id=session.id, order=2)
    key = uuid.uuid4().hex
    answer = _answer_for(session, 2)
    first, _ = services.submit_attempt(
        user=user, session_id=session.id, order=2,
        presentation_id=str(presentation.id), idempotency_key=key, answer=answer,
    )
    if state_change == "pause":
        services.pause(user=user, session_id=session.id)
    else:
        services.advance(user=user, session_id=session.id)

    replay, duplicate = services.submit_attempt(
        user=user, session_id=session.id, order=2,
        presentation_id=str(presentation.id), idempotency_key=key, answer=answer,
    )

    assert duplicate is True
    assert replay.id == first.id
    assert Attempt.objects.filter(session=session, idempotency_key=key).count() == 1


def test_ac10_same_key_different_payload_conflicts(user, session):
    _drive_to_first_exercise(user, session)
    presentation = services.present_activity(user=user, session_id=session.id, order=2)
    key = uuid.uuid4().hex
    correct = _answer_for(session, 2)
    services.submit_attempt(
        user=user, session_id=session.id, order=2,
        presentation_id=str(presentation.id), idempotency_key=key, answer=correct,
    )
    with pytest.raises(services.ConflictError):
        services.submit_attempt(
            user=user, session_id=session.id, order=2,
            presentation_id=str(presentation.id), idempotency_key=key,
            answer={"type": "text", "value": "چیز دیگری"},
        )
    attempt = Attempt.objects.get(session=session, idempotency_key=key)
    assert attempt.answer == correct  # original preserved


def test_ac11_two_tabs_same_presentation_single_valid_answer(user, session):
    _drive_to_first_exercise(user, session)
    presentation = services.present_activity(user=user, session_id=session.id, order=2)
    answer = _answer_for(session, 2)
    services.submit_attempt(
        user=user, session_id=session.id, order=2,
        presentation_id=str(presentation.id), idempotency_key=uuid.uuid4().hex, answer=answer,
    )
    with pytest.raises(services.ConflictError):
        services.submit_attempt(
            user=user, session_id=session.id, order=2,
            presentation_id=str(presentation.id), idempotency_key=uuid.uuid4().hex, answer=answer,
        )
    assert Attempt.objects.filter(activity=session.activities.get(order=2)).count() == 1


def test_ac12_stale_presentation_and_old_order_rejected(user, session):
    _drive_to_first_exercise(user, session)
    stale_presentation = services.present_activity(user=user, session_id=session.id, order=2)
    services.submit_attempt(
        user=user, session_id=session.id, order=2,
        presentation_id=str(stale_presentation.id), idempotency_key=uuid.uuid4().hex,
        answer=_answer_for(session, 2),
    )
    services.advance(user=user, session_id=session.id)
    attempts_before = Attempt.objects.filter(session=session).count()
    results_before = list(session.activities.order_by("order").values_list("order", "result"))

    # replay the same (now closed) presentation
    with pytest.raises(services.ConflictError):
        services.submit_attempt(
            user=user, session_id=session.id, order=2,
            presentation_id=str(stale_presentation.id), idempotency_key=uuid.uuid4().hex,
            answer=_answer_for(session, 2),
        )
    # an old presentation bound to a non-current activity
    with pytest.raises(services.ServiceError):
        services.submit_attempt(
            user=user, session_id=session.id, order=3,
            presentation_id=str(stale_presentation.id), idempotency_key=uuid.uuid4().hex,
            answer={"type": "text", "value": "der Name"},
        )
    assert Attempt.objects.filter(session=session).count() == attempts_before
    assert list(session.activities.order_by("order").values_list("order", "result")) == results_before


def test_ac13_refresh_restores_checkpoint_and_feedback(user, session):
    _drive_to_first_exercise(user, session)
    _present_and_submit(session, 2, _answer_for(session, 2))
    version_before = session.state_version

    snapshot = services.get_snapshot(user=user, session_id=session.id)
    assert snapshot["current"]["order"] == 2
    assert snapshot["current"]["state"] == "evaluated"
    assert snapshot["feedback"]["result"] == ResultCategory.CORRECT_INDEPENDENT
    assert snapshot["feedback"]["user_answer"] == _answer_for(session, 2)
    assert session.state_version == version_before  # GET must not mutate


def test_ac14_cancel_preserves_done_work_and_never_grades_unanswered(user, session):
    services.observe_activity(user=user, session_id=session.id, order=0, payload={})
    services.observe_activity(user=user, session_id=session.id, order=1, payload={})
    _present_and_submit(session, 2, _answer_for(session, 2))
    services.advance(user=user, session_id=session.id)

    services.cancel(user=user, session_id=session.id)
    session.refresh_from_db()
    assert session.state == SessionState.ABANDONED
    answered = session.activities.get(order=2)
    assert answered.result == ResultCategory.CORRECT_INDEPENDENT  # done work kept
    unanswered = session.activities.get(order=3)
    assert unanswered.result == ""  # unanswered ≠ incorrect
    assert not any(a.result == ResultCategory.SKIPPED for a in session.activities.all())
    # a fresh session can be started for the same lesson afterwards
    new_session, created = services.start_lesson_session(user=user, lesson=session.lesson)
    assert created is True


def test_finish_force_marks_unanswered_skipped(user, session):
    services.observe_activity(user=user, session_id=session.id, order=0, payload={})
    services.observe_activity(user=user, session_id=session.id, order=1, payload={})
    _present_and_submit(session, 2, _answer_for(session, 2))
    services.advance(user=user, session_id=session.id)

    summary = services.finish(user=user, session_id=session.id, force=True)
    assert summary["counts"]["correct_independent"] == 1
    assert summary["counts"]["incorrect"] == 0
    assert summary["counts"]["skipped"] >= 9  # exercises not answered → skipped, not wrong
    skipped = session.activities.get(order=3)
    assert skipped.result == ResultCategory.SKIPPED
    assert ReviewCard.objects.filter(user=user).count() == 10


def test_advance_requires_evaluated_item(user, session):
    _drive_to_first_exercise(user, session)
    services.present_activity(user=user, session_id=session.id, order=2)
    with pytest.raises(services.ConflictError):
        services.advance(user=user, session_id=session.id)
    _present_and_submit(session, 2, _answer_for(session, 2))
    services.advance(user=user, session_id=session.id)
    session.refresh_from_db()
    assert session.current_activity.order == 3


def test_snapshot_never_leaks_answer_keys(user, session):
    _drive_to_first_exercise(user, session)
    services.present_activity(user=user, session_id=session.id, order=2)
    snapshot = services.get_snapshot(user=user, session_id=session.id)
    data = str(snapshot)
    assert "is_correct" not in data
    assert '"accepted"' not in data
    assert "correct_option" not in data
    assert "require_article" not in data
