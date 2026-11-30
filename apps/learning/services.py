"""Public learning services and transactional commands for active sessions."""
import random
import uuid

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.exercises.grading import grade as grade_exercise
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
        # Idempotent: two tabs get the same showing (AC11).
        return existing_presentation

    if activity.state != ActivityState.READY:
        # A re-present of an already answered item would fabricate a fresh
        # answer window for old content (spec 9.2/11.1).
        raise ConflictError("این آیتم قبلاً پاسخ گرفته است.")

    if activity.kind == ActivityKind.REVIEW_WARMUP_ITEM:
        rendered = _render_review_item(activity)
        token_order_map = None
    else:
        rendered, token_order_map = _render_exercise(activity)
    presentation = Presentation.objects.create(
        activity=activity,
        revision=activity.revision,
        rendered=rendered,
    )
    if activity.kind in {ActivityKind.EXERCISE, ActivityKind.ASSESSMENT_ITEM}:
        activity.payload = {**(activity.payload or {}), "variant_index": rendered.get("variant_index", 0)}
        if token_order_map is not None:
            activity.payload["token_order_map"] = token_order_map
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


def _render_exercise(activity: SessionActivity) -> tuple[dict, dict | None]:
    revision = activity.revision
    kind = revision.exercise.kind
    variant_index = _pick_variant(revision)
    variants = (revision.answer_policy.payload.get("variants") or [])
    prompt = (revision.prompt or {})
    if variant_index:
        prompt = {**prompt, **(variants[variant_index - 1].get("prompt") or {})}
    if kind in {
        ExerciseKind.RECOGNITION_MEANING,
        ExerciseKind.READING_QUESTION,
        ExerciseKind.CLOZE_CHOICE,
        ExerciseKind.LISTENING_CHOICE,
    }:
        rows = [
            {"option_id": str(opt.id), "de": opt.content.get("de", ""), "fa": opt.content.get("fa", "")}
            for opt in RevisionOption.objects.filter(revision=revision).order_by("order")
        ]
        return {"type": "options", "items": _shuffled(rows), "variant_index": 0}, None
    if kind == ExerciseKind.REORDER:
        tokens_list = prompt.get("tokens", [])
        token_order_map = {}
        items = []
        for index, text in enumerate(tokens_list):
            token_id = uuid.uuid4().hex
            token_order_map[token_id] = index
            items.append({"token_id": token_id, "text": text})
        return {"type": "tokens", "items": _shuffled(items), "variant_index": variant_index}, token_order_map
    if kind == ExerciseKind.FREE_WRITING:
        policy = revision.answer_policy.payload
        return {
            "type": "text",
            "long_text": True,
            "min_words": int(policy.get("min_words") or 0),
            "checklist_fa": [str(item) for item in (policy.get("checklist_fa") or [])],
            "variant_index": variant_index,
        }, None
    return {"type": "text", "variant_index": variant_index}, None


def _render_review_item(activity: SessionActivity) -> dict:
    payload = activity.payload or {}
    if payload.get("direction") == ReviewDirection.RECOGNITION:
        options = [
            {"option_id": opt["id"], "meaning_fa": opt["meaning_fa"]}
            for opt in payload.get("options", [])
        ]
        return {"type": "options", "items": _shuffled(options)}
    return {"type": "text"}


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
    if not flags.get("revealed"):
        # Reveal intentionally allows an empty answer (AC05): seeing the
        # correct form IS the outcome; everything else keeps shape checks.
        _validate_answer_shape(answer, presentation.rendered)

    grading_answer = _grading_answer(activity, presentation, answer)
    if activity.kind == ActivityKind.REVIEW_WARMUP_ITEM:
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
            user_answer=attempt.answer,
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
