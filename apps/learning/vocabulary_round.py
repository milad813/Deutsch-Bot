"""Deliver course practice rounds and replay browser progress through the learning ledger."""

import random

from django.db import transaction

from apps.exercises.models import ExerciseKind, ExerciseRevision

from . import a1_course, services
from .models import ActivityKind, ActivityState, Attempt, SessionMode, SessionState
from .session_state import ConflictError, InvalidError, NotFoundError, get_session_or_404, locked_session

PRACTICE_ACTIONS = {"vocab", "vocab-path", "vocab-repair", "grammar", "grammar-extra"}
TEACHING_KINDS = {ActivityKind.VOCAB_INTRO, ActivityKind.TEACH_CARD}
MAX_BATCH = 12
MAX_STEPS = 160


def _practice_action(study_key):
    parts = study_key.split(":")
    if len(parts) == 3 and parts[1] in PRACTICE_ACTIONS:
        return parts[1]
    return None


def _supports_round(session):
    return (
        session.mode == SessionMode.A1_COURSE and session.lesson_id
        and session.study_key.startswith(f"{session.lesson.slug}:") and _practice_action(session.study_key)
    )


def _question(revision):
    if revision.exercise.kind != ExerciseKind.CLOZE_CHOICE:
        return None
    options = list(revision.options.all())
    correct = [option for option in options if option.is_correct]
    if len(correct) != 1 or len(options) < 2:
        return None
    random.SystemRandom().shuffle(options)
    policy = revision.answer_policy.payload
    wrong_notes = policy.get("wrong_option_notes_fa", {})
    return {
        "revision": str(revision.pk),
        "prompt": revision.prompt,
        "options": [{
            "id": str(option.pk), "de": option.content.get("de", ""), "fa": option.content.get("fa", ""),
            "correct": option.is_correct,
            "note": policy.get("correct_note_fa", "") if option.is_correct else
            (wrong_notes.get(option.content.get("de") or option.content.get("fa")) or policy.get("wrong_note_fa", "")),
        } for option in options],
    }


def package(user, snapshot):
    metadata = snapshot["session"]
    if metadata["state"] != SessionState.ACTIVE or not _practice_action(metadata["study_key"]):
        return None
    session = get_session_or_404(user, metadata["id"])
    current = session.current_activity
    if not _supports_round(session) or current is None or current.state not in {
        ActivityState.READY, ActivityState.PRESENTED,
    }:
        return None

    # Load the whole plan so the browser has the same repair history and tail as the ledger.
    activities = list(session.activities.exclude(kind=ActivityKind.SUMMARY).select_related(
        "revision__exercise", "revision__answer_policy",
    ).prefetch_related("revision__options").order_by("order"))
    if not activities or activities[-1].order + a1_course.PRACTICE_REPAIRS > MAX_STEPS:
        return None

    steps, repairs = [], {}
    for activity in activities:
        if activity.order < current.order:
            continue
        if activity.kind in TEACHING_KINDS:
            steps.append({"order": activity.order, "observation": {"kind": activity.kind, "content": activity.payload}})
            continue
        if activity.kind != ActivityKind.EXERCISE or activity.revision is None:
            return None
        question = _question(activity.revision)
        if question is None:
            return None
        steps.append({"order": activity.order, **question})
        repair = a1_course.repair_details(activity)
        if repair:
            repairs[activity.order] = repair
    if not steps:
        return None

    candidates = {pk for repair in repairs.values() for pk in repair["candidates"]}
    repair_questions = []
    for revision in ExerciseRevision.objects.filter(pk__in=candidates).select_related(
        "exercise", "answer_policy",
    ).prefetch_related("options"):
        question = _question(revision)
        if question is None:
            return None
        repair_questions.append(question)
    if len(repair_questions) != len(candidates):
        return None

    pictures = {
        step.get("prompt", {}).get("a1_picture")
        or step.get("observation", {}).get("content", {}).get("picture")
        for step in [*steps, *repair_questions]
    } - {"", None}
    return {
        "steps": steps, "repair_questions": repair_questions,
        "preload_weather": "weather" in pictures, "preload_scene": bool(pictures - {"weather"}),
        "plan": {
            "repairs": repairs, "limit": a1_course.PRACTICE_REPAIRS,
            "targets": [activity.payload["a1_retry_target"] for activity in activities
                        if activity.payload.get("a1_retry_target")],
            "tail": [str(activity.revision_id) for activity in activities if activity.revision_id][-2:],
            "batch_size": MAX_BATCH,
        },
    }


@transaction.atomic
def sync(*, user, session_id, answers):
    if not isinstance(answers, list) or not 1 <= len(answers) <= MAX_BATCH:
        raise InvalidError("تعداد رویدادهای این راند نامعتبر است.")
    previous_order = 0
    for row in answers:
        if (
            not isinstance(row, dict) or type(row.get("order")) is not int
            or not previous_order < row["order"] <= MAX_STEPS
            or not isinstance(row.get("idempotency_key"), str) or not 1 <= len(row["idempotency_key"]) <= 64
        ):
            raise InvalidError("رویدادهای راند به ترتیب فعالیت‌ها ارسال نشده‌اند یا نامعتبرند.")
        if row.get("observation") is not True and (
            not isinstance(row.get("option_id"), str) or not 1 <= len(row["option_id"]) <= 64
            or type(row.get("used_transcript")) is not bool
        ):
            raise InvalidError("پاسخ سؤال نامعتبر است.")
        previous_order = row["order"]

    session = locked_session(user, session_id)
    if not _supports_round(session):
        raise NotFoundError("راند تمرین درس پیدا نشد.")
    for row in answers:
        if row.get("observation") is True:
            _replay_observation(user, session, row["order"])
        else:
            _replay_answer(user, session, row)
    session.refresh_from_db(fields=["state"])
    return {"complete": session.state == SessionState.COMPLETED}


def _replay_observation(user, session, order):
    if not session.activities.filter(order=order, kind__in=TEACHING_KINDS).exists():
        raise ConflictError("این کارت آموزشی در راند پیدا نشد.")
    services.observe_activity(user=user, session_id=session.pk, order=order, payload={"confirmed_ready": True})
    session.refresh_from_db(fields=["current_activity", "state"])
    if session.state == SessionState.ACTIVE:
        services.prepare_activity(user=user, session_id=session.pk, activity=session.current_activity)


def _replay_answer(user, session, row):
    order = row["order"]
    key = row["idempotency_key"]
    prior = Attempt.objects.filter(session=session, idempotency_key=key).first()
    if prior:
        presentation_id = prior.presentation_id
    else:
        session.refresh_from_db(fields=["current_activity", "state"])
        current = session.current_activity
        if (
            session.state != SessionState.ACTIVE or current is None or current.order != order
            or current.kind != ActivityKind.EXERCISE or current.revision.exercise.kind != ExerciseKind.CLOZE_CHOICE
        ):
            raise ConflictError("این راند در دستگاه یا صفحهٔ دیگری جلو رفته است.")
        presentation_id = services.present_activity(user=user, session_id=session.pk, order=order).id

    services.submit_attempt(
        user=user, session_id=session.pk, order=order, presentation_id=str(presentation_id),
        idempotency_key=key, answer={"type": "option", "option_id": row["option_id"]},
        help_flags={"hint": False, "revealed": False, "transcript_shown": row["used_transcript"]},
    )
    session.refresh_from_db(fields=["current_activity", "state"])
    if session.state == SessionState.ACTIVE and session.current_activity and session.current_activity.order == order:
        next_activity = services.advance(user=user, session_id=session.pk, expected_order=order)
        services.prepare_activity(user=user, session_id=session.pk, activity=next_activity)
