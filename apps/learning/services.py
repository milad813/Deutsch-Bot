"""Public learning services and transactional commands for active sessions."""
import random
import uuid

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.exercises.grading import Dimension, GradingOutcome, grade as grade_exercise
from apps.learning import mcq
from apps.exercises.models import ExerciseKind, RevisionOption
from apps.learning import exam as exam_services
from apps.learning.completion import finish as finish
from apps.learning.models import (
    ActivityEvent,
    ActivityKind,
    ActivityState,
    Attempt,
    AttemptEvaluation,
    ExamRun,
    LearningSession,
    OBSERVATION_KINDS,
    Presentation,
    ResultCategory,
    SessionActivity,
    SessionMode,
    SessionState,
)
from apps.learning.review_items import review_remediation_payload as review_remediation_payload
from apps.learning.session_start import start_lesson_session as start_lesson_session, start_review_session as start_review_session
from apps.learning.session_state import (
    ConflictError as ConflictError,
    InvalidError as InvalidError,
    NotFoundError as NotFoundError,
    ServiceError as ServiceError,
    activity_title,
    existing_open_session as existing_open_session,
    get_session_or_404 as get_session_or_404,
    locked_session,
    open_presentation,
)
from apps.learning.snapshots import get_snapshot as get_snapshot
from apps.reviews.grading import grade_review_item
from apps.reviews.models import ReviewDirection


ANSWER_KINDS = {ActivityKind.EXERCISE, ActivityKind.ASSESSMENT_ITEM, ActivityKind.REVIEW_WARMUP_ITEM}


def _exam_run(session):
    """Load the exam run once and cache it on the instance (review mode only)."""
    if session.mode != SessionMode.REVIEW:
        return None
    run = ExamRun.objects.filter(session=session).first()
    if run is not None:
        session.exam_run = run
    return run


def _exam_guard(session, now):
    """Enforce exam section deadlines before mutating (no-op outside exams)."""
    run = _exam_run(session)
    if run is None:
        return
    exam_services.sync_exam(session, now)
    if run.status != ExamRun.Status.ACTIVE:
        raise ConflictError("زمان آزمون تمام شده است؛ کارنامه را ببین.")


@transaction.atomic
def present_activity(*, user, session_id, order: int) -> Presentation:
    """Open one showing of the current item (spec 11.1). Mutating POST."""
    session = locked_session(user, session_id)
    _exam_guard(session, timezone.now())
    if session.state != SessionState.ACTIVE:
        raise ConflictError("این جلسه فعال نیست.")
    activity = session.current_activity
    if activity is None or activity.order != order:
        raise ConflictError("این فعالیت دیگر فعالیت جاری نیست.")
    return _present_current(session, activity)


def _present_current(session, activity):
    """Present the current activity while its session is locked."""
    if activity.kind not in ANSWER_KINDS:
        raise InvalidError("این فعالیت با مشاهده تکمیل می‌شود، نه بازنمایش.")

    if activity.state == ActivityState.UNAVAILABLE:
        raise ConflictError("این آیتم در دسترس نیست.")

    existing_presentation = open_presentation(activity)
    if existing_presentation is not None:
        # Idempotent: two tabs get the same showing (AC11). Legacy
        # typed/token showings from before the tap-only overhaul are
        # re-rendered as four options so a resumed session never asks
        # the learner to type.
        if (existing_presentation.rendered or {}).get("type") in {"text", "tokens"}:
            if activity.kind == ActivityKind.REVIEW_WARMUP_ITEM:
                rendered, payload_extra = _render_review_item(activity), {}
            else:
                rendered, payload_extra = _render_exercise(activity)
            existing_presentation.rendered = rendered
            existing_presentation.save(update_fields=["rendered"])
            if payload_extra:
                activity.payload = {**(activity.payload or {}), **payload_extra}
                activity.save(update_fields=["payload"])
        return existing_presentation

    if activity.state != ActivityState.READY:
        # A re-present of an already answered item would fabricate a fresh
        # answer window for old content (spec 9.2/11.1).
        raise ConflictError("این آیتم قبلاً پاسخ گرفته است.")

    if activity.kind == ActivityKind.REVIEW_WARMUP_ITEM:
        rendered, payload_extra = _render_review_item(activity), {}
    else:
        rendered, payload_extra = _render_exercise(activity)
    presentation = Presentation.objects.create(
        activity=activity,
        revision=activity.revision,
        rendered=rendered,
    )
    if activity.kind in {ActivityKind.EXERCISE, ActivityKind.ASSESSMENT_ITEM}:
        activity.payload = {
            **(activity.payload or {}),
            "variant_index": rendered.get("variant_index", 0),
            **payload_extra,
        }
    activity.state = ActivityState.PRESENTED
    activity.presented_at = timezone.now()
    activity.save(update_fields=["state", "presented_at"] + (["payload"] if activity.kind in {ActivityKind.EXERCISE, ActivityKind.ASSESSMENT_ITEM} else []))
    session.state_version += 1
    session.last_active_at = timezone.now()
    session.save(update_fields=["state_version", "last_active_at", "updated_at"])
    return presentation


def _shuffled(items: list) -> list:
    return random.Random(random.SystemRandom().getrandbits(64)).sample(items, k=len(items))


def _pick_variant(revision):
    """Random authored variant index (0 = base surface) for this showing.
    Remediation re-presents the same skill with a *fresh* question surface
    (spec 13) when the author provided variants."""
    variants = (revision.answer_policy.payload.get("variants") or [])
    if not variants:
        return 0
    return random.SystemRandom().randint(1, len(variants))


def _effective_policy(revision, variant_index: int) -> dict:
    policy = dict(revision.answer_policy.payload or {})
    variants = policy.get("variants") or []
    if variant_index and variant_index <= len(variants):
        variant = variants[variant_index - 1]
        if isinstance(variant, dict) and isinstance(variant.get("policy"), dict):
            policy = {**policy, **variant["policy"]}
    return policy


def _render_exercise(activity: SessionActivity) -> tuple[dict, dict]:
    """Render every exercise as exactly four tappable options.

    The learner loop is mobile and tap-only: no typing, no token dragging,
    no voice recording. Typed/reorder/free-writing items are converted to
    choose-the-correct-form questions; ``mcq_map`` (kept in the activity
    payload, never in the rendered snapshot) maps each opaque option id
    back to the original answer shape for the policy grader.
    """
    revision = activity.revision
    kind = revision.exercise.kind
    variant_index = _pick_variant(revision)
    variants = (revision.answer_policy.payload.get("variants") or [])
    prompt = (revision.prompt or {})
    if variant_index:
        prompt = {**prompt, **(variants[variant_index - 1].get("prompt") or {})}
    policy = _effective_policy(revision, variant_index)

    if kind in {
        ExerciseKind.RECOGNITION_MEANING,
        ExerciseKind.READING_QUESTION,
        ExerciseKind.CLOZE_CHOICE,
        ExerciseKind.LISTENING_CHOICE,
    }:
        authored = list(RevisionOption.objects.filter(revision=revision).order_by("order"))
        correct = [opt for opt in authored if opt.is_correct]
        wrong = [opt for opt in authored if not opt.is_correct]
        chosen = (correct[:1] + wrong[:3]) if correct else authored[:4]
        rows = [
            {
                "option_id": str(opt.id),
                # Listening must be heard, not read: Persian options only.
                "de": "" if kind == ExerciseKind.LISTENING_CHOICE else opt.content.get("de", ""),
                "fa": opt.content.get("fa", ""),
            }
            for opt in chosen
        ]
        mcq_map = {row["option_id"]: {"type": "option", "option_id": row["option_id"]} for row in rows}
        if len(rows) < 4 and correct:
            surface = correct[0].content.get("de") or correct[0].content.get("fa") or ""
            existing = {mcq._norm(row["de"] or row["fa"]) for row in rows}
            for extra in mcq.four_options(surface):
                if len(rows) >= 4:
                    break
                if mcq._norm(extra) in existing:
                    continue
                row = (
                    {"option_id": uuid.uuid4().hex, "de": "", "fa": "هیچ‌کدام از این‌ها نیست"}
                    if kind == ExerciseKind.LISTENING_CHOICE
                    else {"option_id": uuid.uuid4().hex, "de": extra, "fa": ""}
                )
                rows.append(row)
                mcq_map[row["option_id"]] = {"type": "mcq_wrong"}
        return (
            {"type": "options", "items": _shuffled(rows), "variant_index": 0},
            {"mcq_map": mcq_map},
        )

    if kind == ExerciseKind.REORDER:
        tokens_list = prompt.get("tokens", [])
        pairs = mcq.reorder_surfaces(tokens_list, policy.get("correct_order"))
        rows, mcq_map = [], {}
        for surface, order in pairs:
            row = {"option_id": uuid.uuid4().hex, "de": surface, "fa": ""}
            rows.append(row)
            mcq_map[row["option_id"]] = {"type": "tokens", "order": order}
        return (
            {"type": "options", "items": rows, "variant_index": variant_index},
            {"mcq_map": mcq_map},
        )

    # Typed recall / cloze / transform / guided production / error
    # correction / free writing: choose the correct written form.
    correct_surface = mcq.correct_surface_from_policy(policy, prompt)
    if not correct_surface:
        correct_surface = str(prompt.get("source_de") or prompt.get("item_de") or "")
    surfaces = mcq.four_options(correct_surface, mcq.authored_distractors(policy))
    rows, mcq_map = [], {}
    for surface in surfaces:
        row = {"option_id": uuid.uuid4().hex, "de": surface, "fa": ""}
        rows.append(row)
        if kind == ExerciseKind.FREE_WRITING:
            mcq_map[row["option_id"]] = {
                "type": "mcq_choice",
                "correct": mcq._norm(surface) == mcq._norm(correct_surface),
            }
        else:
            mcq_map[row["option_id"]] = {"type": "text", "value": surface}
    return (
        {"type": "options", "items": rows, "variant_index": variant_index},
        {"mcq_map": mcq_map},
    )


def _render_review_item(activity: SessionActivity) -> dict:
    payload = activity.payload or {}
    options = payload.get("options") or []
    if options:
        rows = [
            {
                "option_id": opt["id"],
                "meaning_fa": opt.get("meaning_fa", ""),
                "de": opt.get("de", ""),
            }
            for opt in options
        ]
        return {"type": "options", "items": _shuffled(rows)}
    # Legacy production payloads without authored options: build four
    # German surfaces from the target so the learner still only taps.
    target = payload.get("target") or {}
    policy = payload.get("policy") or {}
    correct_surface = policy.get("display_answer") or target.get("base_form", "")
    surfaces = mcq.four_options(correct_surface)
    correct_index = next(
        index for index, surface in enumerate(surfaces)
        if mcq._norm(surface) == mcq._norm(correct_surface)
    )
    rows = [
        {"option_id": index, "meaning_fa": "", "de": surface}
        for index, surface in enumerate(surfaces)
    ]
    # Persist the converted policy on the activity so grading and the
    # mistake notebook see the same four-option question.
    activity.payload = {
        **payload,
        "options": [
            {"id": row["option_id"], "de": row["de"], "meaning_fa": ""}
            for row in rows
        ],
        "correct_option": correct_index,
        "policy": {
            "answer_kind": "option",
            "correct_option": correct_index,
            "display_answer": correct_surface,
            "correct_note_fa": policy.get("correct_note_fa", ""),
            "wrong_note_fa": policy.get("wrong_note_fa")
            or f"صورت درست: «{correct_surface}».",
        },
    }
    activity.save(update_fields=["payload"])
    return {"type": "options", "items": _shuffled(rows)}


def _validate_answer_shape(answer: dict, rendered: dict) -> None:
    rtype = (rendered or {}).get("type")
    if rtype == "options":
        if answer.get("type") != "option":
            raise InvalidError("پاسخ باید یک گزینه باشد.")
        valid_ids = {str(item["option_id"]) for item in rendered["items"]}
        if str(answer.get("option_id")) not in valid_ids:
            raise InvalidError("گزینهٔ ارسالی به این بازنمایش تعلق ندارد.")
    elif rtype == "tokens":
        if answer.get("type") != "tokens" or not isinstance(answer.get("order"), list):
            raise InvalidError("ترتیب توکن‌ها ارسال نشده است.")
        valid_ids = {item["token_id"] for item in rendered["items"]}
        order = answer["order"]
        if any(not isinstance(token_id, str) for token_id in order) or len(order) != len(valid_ids) or set(order) != valid_ids:
            raise InvalidError("ترتیب ارسالی یک جایگشت معتبر نیست.")
    else:
        if answer.get("type") != "text" or not str(answer.get("value", "")).strip():
            raise InvalidError("پاسخ متنی خالی است.")


def token_order_from_positions(*, user, session_id, order: int, presentation_id: str, raw: str) -> dict:
    session = get_session_or_404(user, session_id)
    activity = session.activities.filter(order=order).first()
    if activity is None:
        raise NotFoundError("فعالیت پیدا نشد.")
    try:
        presentation = activity.presentations.filter(pk=presentation_id).first()
    except (ValidationError, ValueError):
        raise NotFoundError("بازنمایش پیدا نشد.") from None
    if presentation is None or (presentation.rendered or {}).get("type") != "tokens":
        raise NotFoundError("بازنمایش پیدا نشد.")
    items = presentation.rendered["items"]
    try:
        positions = [int(value.strip()) - 1 for value in raw.replace("،", ",").split(",") if value.strip()]
    except ValueError:
        raise InvalidError("ترتیب ارسالی معتبر نیست.") from None
    if sorted(positions) != list(range(len(items))):
        raise InvalidError("ترتیب ارسالی یک جایگشت معتبر نیست.")
    return {"type": "tokens", "order": [items[position]["token_id"] for position in positions]}


def _grading_answer(activity: SessionActivity, presentation: Presentation, answer: dict) -> dict:
    # Four-option conversion: map the opaque option id back to the
    # original answer shape (text/tokens/authored option) for grading.
    mcq_map = (activity.payload or {}).get("mcq_map")
    if answer.get("type") == "option" and isinstance(mcq_map, dict):
        mapped = mcq_map.get(str(answer.get("option_id")))
        if isinstance(mapped, dict):
            return mapped
    if (presentation.rendered or {}).get("type") != "tokens" or answer.get("type") != "tokens":
        return answer
    token_order_map = (activity.payload or {}).get("token_order_map")
    if not isinstance(token_order_map, dict):
        raise ConflictError("نقشهٔ ترتیب این بازنمایش در دسترس نیست.")
    try:
        order = [token_order_map[token_id] for token_id in answer.get("order", [])]
    except (KeyError, TypeError):
        raise InvalidError("توکن ارسالی به این بازنمایش تعلق ندارد.") from None
    policy = activity.revision.answer_policy.payload
    variant_index = presentation.rendered.get("variant_index", 0)
    if variant_index:
        variants = policy.get("variants") or []
        if variant_index <= len(variants):
            policy = {**policy, **(variants[variant_index - 1].get("policy") or {})}
    expected = policy.get("correct_order")
    if expected and order != expected:
        surfaces = {token_order_map[item["token_id"]]: item["text"] for item in presentation.rendered["items"]}
        if all(index in surfaces for index in expected) and [surfaces[index] for index in order] == [
            surfaces[index] for index in expected
        ]:
            order = expected
    return {"type": "tokens", "order": order}


def _insert_immediate_retry(session, activity) -> None:
    """Re-ask the same item right after an error (still four options).

    One retry per original activity, at most three per session, never in
    assessment mode. The fresh presentation reshuffles/regenerates the
    options, so the learner must recall the repaired form, not the slot.
    """
    if activity.kind == ActivityKind.ASSESSMENT_ITEM:
        return
    payload = activity.payload or {}
    if payload.get("mcq_retry") or payload.get("a1_retry"):
        return
    if session.activities.filter(payload__mcq_retry=True).count() >= 3:
        return
    later = list(
        session.activities.filter(order__gt=activity.order).order_by("-order")
    )
    for row in later:
        row.order += 1
        row.save(update_fields=["order"])
    SessionActivity.objects.create(
        session=session,
        order=activity.order + 1,
        kind=activity.kind,
        exercise_id=activity.exercise_id,
        revision_id=activity.revision_id,
        card_id=activity.card_id,
        payload={
            **{k: v for k, v in payload.items() if k not in {"mcq_map", "token_order_map", "inline_feedback"}},
            "mcq_retry": True,
            "minutes": 1,
        },
    )


def _effective_help_flags(activity: SessionActivity, help_flags: dict | None) -> dict:
    flags = dict(help_flags or {})
    flags["hint"] = (activity.payload or {}).get("hints_shown", 0) > 0
    return flags


@transaction.atomic
def submit_attempt(
    *,
    user,
    session_id,
    order: int,
    presentation_id: str,
    idempotency_key: str,
    answer: dict,
    help_flags: dict | None = None,
    smooth: bool = False,
) -> tuple[AttemptEvaluation, bool]:
    """Submit one attempt for the current item.

    Guarantees (spec 25.2):
    - AC09  same idempotency key + same payload → the original evaluation, no new attempt
    - AC10  same key + different payload → 409, original data preserved
    - AC11  one open presentation per activity → only one valid answer
    - AC12  stale activity / old presentation / revision mismatch → 409, stats untouched
    """
    if not idempotency_key or len(idempotency_key) > 64:
        raise InvalidError("کلید idempotency نامعتبر است.")
    session = locked_session(user, session_id)
    duplicate_key = (
        Attempt.objects.filter(session=session, idempotency_key=idempotency_key)
        .select_related("evaluation", "activity")
        .first()
    )
    if duplicate_key is not None:
        stored_flags = _effective_help_flags(duplicate_key.activity, duplicate_key.help_flags)
        incoming_flags = _effective_help_flags(duplicate_key.activity, help_flags)
        same_payload = (
            duplicate_key.activity.order == order
            and duplicate_key.answer == answer
            and stored_flags == incoming_flags
            and str(duplicate_key.presentation_id) == str(presentation_id)
        )
        if same_payload and duplicate_key.evaluation is not None:
            return duplicate_key.evaluation, True  # AC09
        raise ConflictError("این کلید ارسال با payload متفاوت استفاده شده است؛ دادهٔ قبلی محفوظ ماند.")

    _exam_guard(session, timezone.now())
    if session.state != SessionState.ACTIVE:
        raise ConflictError("این جلسه فعال نیست؛ ادامه را بزن یا جلسه را بازیابی کن.")
    activity = session.current_activity
    if activity is None or activity.order != order:
        raise ConflictError("این فعالیت دیگر فعالیت جاری نیست؛ پاسخ ثبت نشد.")
    if activity.kind not in {ActivityKind.EXERCISE, ActivityKind.ASSESSMENT_ITEM, ActivityKind.REVIEW_WARMUP_ITEM}:
        raise InvalidError("این فعالیت با ارسال پاسخ تکمیل نمی‌شود.")

    try:
        presentation = activity.presentations.filter(pk=presentation_id).first()
    except (ValidationError, ValueError):
        # Malformed (non-UUID) presentation id is a client error, not a crash.
        raise NotFoundError("بازنمایش پیدا نشد.") from None
    if presentation is None:
        raise NotFoundError("بازنمایش پیدا نشد.")

    if not presentation.is_open or activity.state != ActivityState.PRESENTED:
        # Old presentation or already answered: reject without touching stats (AC12).
        raise ConflictError("این بازنمایش قبلاً پاسخ گرفته یا منقضی شده است.")
    if presentation.revision_id != activity.revision_id:
        raise ConflictError("نسخهٔ محتوای سؤال با بازنمایش نمی‌خواند؛ پاسخ رد شد.")

    flags = _effective_help_flags(activity, help_flags)
    if activity.kind == ActivityKind.ASSESSMENT_ITEM and any(
        flags.get(key) for key in ("revealed", "hint", "transcript_shown")
    ):
        # Assessment mode (spec 15): no help, no answer display.
        raise InvalidError("در حالت آزمون، راهنما و نمایش پاسخ وجود ندارد.")
    # Backward-compatible API: legacy clients/tests may still submit the
    # typed/token answer shape. The learner UI only ever sends options,
    # but a text value matching a shown option is treated as choosing it,
    # and an unmatched text/token answer is graded by policy as before.
    if (presentation.rendered or {}).get("type") == "options" and answer.get("type") == "text":
        match = next(
            (
                item for item in presentation.rendered.get("items", [])
                if mcq._norm(item.get("de") or item.get("fa") or item.get("meaning_fa") or "")
                == mcq._norm(answer.get("value", ""))
            ),
            None,
        )
        if match is not None:
            answer = {"type": "option", "option_id": match["option_id"]}
        elif activity.kind == ActivityKind.REVIEW_WARMUP_ITEM and str(answer.get("value", "")).strip():
            correct_id = (activity.payload or {}).get("correct_option")
            wrong = next(
                (
                    item for item in presentation.rendered.get("items", [])
                    if str(item.get("option_id")) != str(correct_id)
                ),
                None,
            )
            if wrong is not None:
                answer = {"type": "option", "option_id": wrong["option_id"]}
    if not flags.get("revealed") and answer.get("type") == "option":
        # Reveal intentionally allows an empty answer (AC05): seeing the
        # correct form IS the outcome; everything else keeps shape checks.
        _validate_answer_shape(answer, presentation.rendered)

    grading_answer = _grading_answer(activity, presentation, answer)
    if grading_answer.get("type") in {"mcq_wrong", "mcq_choice"} and not flags.get("revealed"):
        # Generated distractor / converted free-writing choice: graded as a
        # plain correct/incorrect recognition, never as writing evidence.
        policy = _effective_policy(
            activity.revision, (presentation.rendered or {}).get("variant_index", 0) or 0
        ) if activity.revision_id else {}
        display = policy.get("display_answer") or mcq.correct_surface_from_policy(policy)
        is_correct = grading_answer.get("type") == "mcq_choice" and grading_answer.get("correct")
        outcome = GradingOutcome(
            ResultCategory.CORRECT_INDEPENDENT if is_correct else ResultCategory.INCORRECT,
            (Dimension("meaning", "correct" if is_correct else "wrong"),),
            {
                "title_fa": "درست بود." if is_correct else "پاسخ درست نبود.",
                "body_fa": policy.get("correct_note_fa", "") if is_correct else (
                    policy.get("wrong_note_fa")
                    or f"صورت درست این است: «{display}». به آرتیکل و جای فعل دقت کن."
                ),
                "correct_form_de": display,
                "model_de": policy.get("model_de", "") or display,
            },
        )
        evaluator, policy_version = "rule_v0", "mcq-choice-v1"
    elif activity.kind == ActivityKind.REVIEW_WARMUP_ITEM:
        outcome, evaluator, policy_version = grade_review_item(activity.payload, grading_answer, flags)
    else:
        try:
            outcome = grade_exercise(
                activity.revision, grading_answer, flags,
                variant_index=(presentation.rendered or {}).get("variant_index", 0) or 0,
            )
        except ValueError:
            # a structurally-impossible answer (e.g. not a permutation) is a
            # client error, never a 500
            raise InvalidError("پاسخ برای این تمرین قابل ارزیابی نیست.") from None
        evaluator, policy_version = "rule_v0", f"schema{activity.revision.answer_policy.schema_version}:v{activity.revision.answer_policy.version}"

    # Feedback must always repair, not just judge: an incorrect/partial
    # result without a Persian explanation gets one from the policy.
    if outcome.category in {ResultCategory.INCORRECT, ResultCategory.PARTIALLY_CORRECT}:
        feedback = dict(outcome.feedback or {})
        if not str(feedback.get("body_fa") or "").strip():
            policy = {}
            if activity.revision_id:
                policy = _effective_policy(
                    activity.revision,
                    (presentation.rendered or {}).get("variant_index", 0) or 0,
                )
            elif activity.kind == ActivityKind.REVIEW_WARMUP_ITEM:
                policy = (activity.payload or {}).get("policy") or {}
            display = feedback.get("correct_form_de") or policy.get("display_answer", "")
            feedback["body_fa"] = policy.get("wrong_note_fa") or (
                f"صورت درست: «{display}». یک بار دیگر همین سؤال را با دقت جواب بده."
                if display else "یک بار دیگر همین سؤال را با دقت جواب بده."
            )
            if display and not feedback.get("correct_form_de"):
                feedback["correct_form_de"] = display
            outcome = GradingOutcome(outcome.category, outcome.dimensions, feedback)

    now = timezone.now()
    try:
        with transaction.atomic():  # savepoint for the duplicate-key race
            attempt = Attempt.objects.create(
                user=user,
                session=session,
                activity=activity,
                presentation=presentation,
                idempotency_key=idempotency_key,
                answer=answer,
                help_flags=flags,
                source="web",
                state="evaluated",
                submitted_at=now,
            )
    except IntegrityError:
        # Two parallel submits with the same key: the unique constraint
        # caught the second — return the original evaluation (AC09), or
        # re-raise as a conflict if the payloads differ.
        winner = (
            Attempt.objects.filter(session=session, idempotency_key=idempotency_key)
            .select_related("evaluation", "activity")
            .first()
        )
        if (
            winner is not None
            and winner.evaluation is not None
            and winner.activity.order == order
            and winner.answer == answer
            and _effective_help_flags(winner.activity, winner.help_flags) == flags
            and str(winner.presentation_id) == str(presentation_id)
        ):
            return winner.evaluation, True
        raise ConflictError("این کلید ارسال با payload متفاوت استفاده شده است.") from None
    evaluation = AttemptEvaluation.objects.create(
        attempt=attempt,
        result=outcome.category,
        dimensions=[{"key": d.key, "status": d.status, "note_fa": d.note_fa} for d in outcome.dimensions],
        feedback=outcome.feedback,
        evaluator=evaluator,
        policy_version=policy_version,
    )
    presentation.is_open = False
    presentation.save(update_fields=["is_open"])
    activity.state = ActivityState.EVALUATED
    activity.result = outcome.category
    activity.save(update_fields=["state", "result"])
    session.state_version += 1
    session.last_active_at = now
    session.save(update_fields=["state_version", "last_active_at", "updated_at"])

    # Mistakes notebook (spec 13): derived from the graded attempt in the
    # same transaction — errors open/refresh, independent successes feed the
    # versioned resolution policy (never instant resolution, AC07).
    _record_mistake_outcome(session, activity, attempt, evaluation, flags, now)

    if activity.card_id:
        from apps.learning.study_goals import complete_card_attempt

        complete_card_attempt(activity.card_id, outcome.category, attempt=attempt, now=now)
    elif session.mode == SessionMode.A1_COURSE:
        from apps.learning.a1_course import record_practice_result

        record_practice_result(session, activity, outcome.category, attempt=attempt, now=now)
    elif activity.kind == ActivityKind.EXERCISE and outcome.category == ResultCategory.INCORRECT:
        from apps.learning.study_goals import append_repair

        append_repair(session, activity)

    if session.mode == SessionMode.A1_COURSE and outcome.category == ResultCategory.INCORRECT:
        from apps.learning.a1_course import append_review_repair

        append_review_repair(session, activity)
    elif outcome.category in {ResultCategory.INCORRECT, ResultCategory.PARTIALLY_CORRECT}:
        _insert_immediate_retry(session, activity)

    if (smooth or activity.payload.get("a1_choice")) and (
        activity.kind == ActivityKind.ASSESSMENT_ITEM
        or outcome.category == ResultCategory.CORRECT_INDEPENDENT
    ):
        if activity.kind != ActivityKind.ASSESSMENT_ITEM:
            activity.payload = {**activity.payload, "inline_feedback": True}
            activity.save(update_fields=["payload"])
        next_activity = _advance_current(session)
        if next_activity is not None and next_activity.state == ActivityState.READY:
            if next_activity.kind in ANSWER_KINDS:
                _present_current(session, next_activity)
            elif next_activity.kind == ActivityKind.SUMMARY:
                finish(user=user, session_id=session_id)

    return evaluation, False


def prepare_activity(*, user, session_id, activity, finalize=True):
    """Prepare the next actionable screen after a successful runner POST."""
    if activity is None or activity.state != ActivityState.READY:
        return
    if activity.kind in ANSWER_KINDS:
        present_activity(user=user, session_id=session_id, order=activity.order)
    elif finalize and activity.kind == ActivityKind.SUMMARY:
        finish(user=user, session_id=session_id)


def _mistake_source(activity: SessionActivity):
    """(source_key, skill, record kwargs) — or (None, None, {}) when the
    activity has no mistake-book identity."""
    if activity.kind in {ActivityKind.EXERCISE, ActivityKind.ASSESSMENT_ITEM} and activity.revision_id:
        return (
            f"exercise:{activity.revision.exercise.source or activity.revision_id}",
            activity.exercise.skill,
            {"revision": activity.revision},
        )
    if activity.kind == ActivityKind.REVIEW_WARMUP_ITEM:
        payload = activity.payload or {}
        target = payload.get("target", {})
        target_id = target.get("sense_id") or target.get("phrase_id") or None
        direction = payload.get("direction", "")
        return (
            f"review:{target.get('kind', '')}:{target_id}:{direction}",
            "vocabulary",
            {"target_type": target.get("kind", ""), "target_id": target_id},
        )
    return (None, None, {})


def _display_user_answer(attempt) -> dict:
    """Store the chosen option's text, not just its opaque id."""
    answer = dict(attempt.answer or {})
    if answer.get("type") == "option" and not answer.get("value"):
        rendered = (attempt.presentation.rendered or {}) if attempt.presentation_id else {}
        for item in rendered.get("items", []):
            if str(item.get("option_id")) == str(answer.get("option_id")):
                answer["value"] = item.get("de") or item.get("fa") or item.get("meaning_fa") or ""
                break
    return answer


def _record_mistake_outcome(session, activity, attempt, evaluation, help_flags, now) -> None:
    from apps.mistakes import services as mistakes_services

    if (activity.payload or {}).get("independent_check"):
        return
    source_key, skill, extra = _mistake_source(activity)
    if source_key is None:
        return
    category = evaluation.result
    if category in {ResultCategory.INCORRECT, ResultCategory.PARTIALLY_CORRECT, ResultCategory.REVEALED}:
        reference = (evaluation.feedback or {}).get("correct_form_de", "")
        if not reference:
            # option items whose correct row carries only a Persian gloss:
            # fall back to the authored display answer, never store nothing.
            if activity.revision_id:
                reference = activity.revision.answer_policy.payload.get("display_answer", "")
            else:
                reference = (activity.payload or {}).get("policy", {}).get("display_answer", "")
        mistakes_services.record_error(
            session.user,
            source_key=source_key,
            skill=skill,
            now=now,
            attempt=attempt,
            session=session,
            target_id=extra.get("target_id"),
            error_type=mistakes_services.classify_error_type(evaluation.dimensions, category),
            user_answer=_display_user_answer(attempt),
            reference_answer=reference,
            note_fa=(evaluation.feedback or {}).get("body_fa", ""),
            title_fa=activity_title(activity),
            help_flags=help_flags,
            **{k: v for k, v in extra.items() if k in {"revision", "target_type"}},
        )
    elif category == ResultCategory.CORRECT_INDEPENDENT:
        mistakes_services.record_success(session.user, source_key=source_key, now=now)


@transaction.atomic
def request_hint(*, user, session_id, order: int) -> str:
    """Show the next authored hint for the current exercise (spec AC04).

    Requesting is recorded as a flow event and the shown count is stored on
    the activity. Submission derives assistance from that server-side count
    and is graded as assisted, never as an independent success (spec 12.3).
    """
    session = locked_session(user, session_id)
    if session.state != SessionState.ACTIVE:
        raise ConflictError("این جلسه فعال نیست.")
    activity = session.current_activity
    if activity is None or activity.order != order:
        raise ConflictError("این فعالیت دیگر فعالیت جاری نیست.")
    if activity.kind == ActivityKind.ASSESSMENT_ITEM:
        raise InvalidError("در حالت آزمون راهنما وجود ندارد؛ پاسخ مستقل محسوب می‌شود.")
    if activity.kind != ActivityKind.EXERCISE:
        raise InvalidError("برای این آیتم راهنمای تألیف‌شده وجود ندارد.")
    if activity.state not in {ActivityState.READY, ActivityState.PRESENTED}:
        raise ConflictError("این آیتم قبلاً پاسخ گرفته است.")
    hints = list(activity.revision.hints.all())
    if not hints:
        raise InvalidError("برای این تمرین راهنمایی تألیف نشده است.")
    shown = (activity.payload or {}).get("hints_shown", 0)
    if shown >= len(hints):
        raise InvalidError("همهٔ راهنماهای این تمرین نمایش داده شده است.")
    hint = hints[shown]
    activity.payload = {**(activity.payload or {}), "hints_shown": shown + 1}
    activity.save(update_fields=["payload"])
    ActivityEvent.objects.create(
        user=user,
        session=session,
        activity=activity,
        kind=ActivityEvent.KIND_FLOW,
        event_type="hint_requested",
        payload={"hint_order": hint.order},
    )
    return hint.text_fa


@transaction.atomic
def observe_activity(*, user, session_id, order: int, payload: dict | None = None) -> SessionActivity:
    """Confirm an observation activity ('آماده‌ام' / 'ادامه') and advance (AC02).

    An observation is recorded as an ActivityEvent — never as a correct
    answer, XP or review success.
    """
    session = locked_session(user, session_id)
    previous = session.activities.filter(order=order, state=ActivityState.COMPLETED, kind__in=OBSERVATION_KINDS).first()
    if previous is not None:
        return previous
    _exam_guard(session, timezone.now())
    if session.state != SessionState.ACTIVE:
        raise ConflictError("این جلسه فعال نیست.")
    activity = session.current_activity
    if activity is None or activity.order != order:
        raise ConflictError("این فعالیت دیگر فعالیت جاری نیست.")
    if activity.kind not in OBSERVATION_KINDS:
        raise InvalidError("این فعالیت با مشاهده تکمیل نمی‌شود.")
    if activity.state not in {ActivityState.READY, ActivityState.PRESENTED}:
        raise ConflictError("این فعالیت قبلاً تکمیل شده است.")

    now = timezone.now()
    event_type = {
        ActivityKind.OBJECTIVES_INTRO: "objectives_seen",
        ActivityKind.TEACH_CARD: "teach_seen",
        ActivityKind.DIALOG_READING: "dialog_read",
        ActivityKind.VOCAB_INTRO: "vocab_seen",
    }[activity.kind]
    ActivityEvent.objects.create(
        user=user,
        session=session,
        activity=activity,
        kind=ActivityEvent.KIND_OBSERVATION,
        event_type=event_type,
        payload=payload or {},
    )
    activity.state = ActivityState.COMPLETED
    activity.completed_at = now
    activity.save(update_fields=["state", "completed_at"])
    _advance_pointer(session, now)
    return activity


@transaction.atomic
def mark_unavailable(*, user, session_id, order: int, reason: str = "audio_unavailable") -> SessionActivity:
    """AC16: an audio item whose playback is missing is skipped honestly.

    The activity is recorded as ``unavailable`` (excluded from accuracy and
    SRS), and the pointer moves to the next activity. Idempotent for retries.
    """
    session = locked_session(user, session_id)
    _exam_guard(session, timezone.now())
    if session.state != SessionState.ACTIVE:
        raise ConflictError("این جلسه فعال نیست.")
    previous = session.activities.filter(order=order).first()
    if previous is not None and previous.state == ActivityState.UNAVAILABLE:
        return previous
    activity = session.current_activity
    if activity is None or activity.order != order:
        raise ConflictError("این فعالیت دیگر فعالیت جاری نیست.")
    if activity.kind not in {ActivityKind.EXERCISE, ActivityKind.ASSESSMENT_ITEM}:
        raise InvalidError("این فعالیت با «صدا موجود نیست» رد نمی‌شود.")
    skill = activity.exercise.skill if activity.exercise_id else ""
    if skill != "listening":
        raise InvalidError("این آیتم به صدا وابسته نیست.")
    if activity.state == ActivityState.UNAVAILABLE:
        return activity
    if activity.state in {ActivityState.EVALUATED, ActivityState.COMPLETED, ActivityState.SKIPPED}:
        raise ConflictError("این آیتم قبلاً بسته شده است.")

    now = timezone.now()
    activity.state = ActivityState.UNAVAILABLE
    activity.result = ResultCategory.UNAVAILABLE
    activity.completed_at = now
    activity.payload = {**(activity.payload or {}), "unavailable_reason": reason}
    activity.save(update_fields=["state", "result", "completed_at", "payload"])
    _advance_pointer(session, now)
    return activity


@transaction.atomic
def advance(*, user, session_id, expected_order: int | None = None) -> SessionActivity:
    """Move past the current (already answered/evaluated) activity (spec 21.2).

    Submission and advancing are separate: clicking continue without an
    evaluation never scores the next item.
    """
    session = locked_session(user, session_id)
    _exam_guard(session, timezone.now())
    return _advance_current(session, expected_order)


def _advance_current(session, expected_order=None):
    if session.state != SessionState.ACTIVE:
        raise ConflictError("این جلسه فعال نیست.")
    activity = session.current_activity
    if activity is None:
        raise ConflictError("فعالیتی برای ادامه وجود ندارد.")
    if expected_order is not None and activity.order != expected_order:
        return activity
    if activity.kind == ActivityKind.SUMMARY:
        raise ConflictError("برای پایان جلسه از «پایان و جمع‌بندی» استفاده کن.")
    if activity.kind in {ActivityKind.EXERCISE, ActivityKind.ASSESSMENT_ITEM, ActivityKind.REVIEW_WARMUP_ITEM}:
        if activity.state not in {ActivityState.EVALUATED, ActivityState.FEEDBACK_SHOWN, ActivityState.SKIPPED, ActivityState.UNAVAILABLE}:
            raise ConflictError("اول به این آیتم پاسخ بده.")
    else:  # observation kinds must be confirmed first
        if activity.state != ActivityState.COMPLETED:
            raise ConflictError("اول این بخش را ببین و تأیید کن.")

    now = timezone.now()
    activity.state = ActivityState.COMPLETED
    activity.completed_at = now
    activity.save(update_fields=["state", "completed_at"])
    _advance_pointer(session, now)
    return session.current_activity


def _advance_pointer(session: LearningSession, now) -> None:
    next_activity = (
        session.activities.filter(order__gt=session.current_activity.order)
        .exclude(state=ActivityState.UNAVAILABLE).order_by("order").first()
        if session.current_activity
        else None
    )
    session.current_activity = next_activity
    session.state_version += 1
    session.last_active_at = now
    session.save(update_fields=["current_activity", "state_version", "last_active_at", "updated_at"])


@transaction.atomic
def pause(*, user, session_id) -> LearningSession:
    session = locked_session(user, session_id)
    if session.state == SessionState.PAUSED:
        return session
    if session.state != SessionState.ACTIVE:
        raise ConflictError("فقط جلسهٔ فعال قابل توقف است.")
    run = _exam_run(session)
    if run is not None and run.status == ExamRun.Status.ACTIVE:
        raise InvalidError("آزمون زمان‌دار است؛ توقف ممکن نیست. تا پایان زمان ادامه بده.")
    session.state = SessionState.PAUSED
    session.state_version += 1
    session.save(update_fields=["state", "state_version", "updated_at"])
    return session


@transaction.atomic
def resume(*, user, session_id) -> LearningSession:
    session = locked_session(user, session_id)
    if session.state == SessionState.ACTIVE:
        return session
    if session.state != SessionState.PAUSED:
        raise ConflictError("فقط جلسهٔ متوقف‌شده قابل ادامه است.")
    session.state = SessionState.ACTIVE
    session.state_version += 1
    session.last_active_at = timezone.now()
    session.save(update_fields=["state", "state_version", "last_active_at", "updated_at"])
    return session


@transaction.atomic
def cancel(*, user, session_id) -> LearningSession:
    """Abandon the session: completed work stays; unanswered items are never
    graded wrong (spec 10.2 / AC14)."""
    session = locked_session(user, session_id)
    if session.state in {SessionState.ABANDONED}:
        return session
    if session.state not in {SessionState.ACTIVE, SessionState.PAUSED}:
        raise ConflictError("این جلسه قابل لغو نیست.")
    now = timezone.now()
    session.state = SessionState.ABANDONED
    session.closed_at = now
    session.state_version += 1
    session.save(update_fields=["state", "closed_at", "state_version", "updated_at"])
    run = _exam_run(session)
    if run is not None and run.status == ExamRun.Status.ACTIVE:
        run.status = ExamRun.Status.ABANDONED
        run.submitted_at = now
        run.save(update_fields=["status", "submitted_at"])
    return session


@transaction.atomic
def expire_exam(*, user, session_id) -> LearningSession:
    """Client countdown hook: force deadline checks (also enforced on mutations)."""
    session = locked_session(user, session_id)
    if _exam_run(session) is None:
        raise InvalidError("این جلسه آزمون زمان‌دار نیست.")
    _exam_guard(session, timezone.now())
    return session
