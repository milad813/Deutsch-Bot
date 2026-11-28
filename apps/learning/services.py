"""Command services for the learning session state machine (spec 10, 21.2).

All state transitions go through these services — views, future API
endpoints and Telegram adapters call the same functions. Every command runs
in a transaction with a row lock on the session and optimistic
``state_version`` increments. No external I/O happens inside these
transactions.
"""
import json
import random
import uuid

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.utils import timezone

from apps.curriculum.models import Lesson
from apps.exercises.grading import grade as grade_exercise
from apps.exercises.models import ExerciseKind, ExerciseRevision, LessonExercise, RevisionOption
from apps.learning.models import (
    ActivityEvent,
    ActivityKind,
    ActivityState,
    Attempt,
    AttemptEvaluation,
    LearningSession,
    OBSERVATION_KINDS,
    Presentation,
    ResultCategory,
    SessionActivity,
    SessionMode,
    SessionState,
)
from apps.reviews import services as review_services
from apps.reviews.grading import grade_review_item
from apps.reviews.models import ReviewCard, ReviewDirection, ReviewTargetType

MAX_WARMUP_ITEMS = 3

_STAGE_LABELS = {
    "warmup": "مرور گرم",
    "review": "مرور",
    "teach": "آموزش",
    "input": "ورودی",
    "listening": "شنیدن",
    "practice": "تمرین",
    "production": "تولید",
    "assessment": "آزمون",
    "summary": "جمع‌بندی",
}
_PRODUCTION_KINDS = {"transform", "guided_production", "free_writing"}


class ServiceError(Exception):
    status = 400
    code = "service_error"

    def __init__(self, message_fa: str, code: str | None = None):
        super().__init__(message_fa)
        self.message_fa = message_fa
        self.code = code or self.code


class NotFoundError(ServiceError):
    status = 404
    code = "not_found"


class ConflictError(ServiceError):
    status = 409
    code = "conflict"


class InvalidError(ServiceError):
    status = 422
    code = "invalid"


# ---------------------------------------------------------------- helpers


def _published_revision(exercise):
    revision = exercise.published_revision
    if revision is None or revision.is_suspended:
        return None
    return revision


def _exercise_title(revision) -> str:
    prompt = revision.prompt or {}
    return prompt.get("title_fa") or revision.exercise.get_kind_display()


def _vocab_item_payload(item) -> dict:
    """Snapshot the vocab content at session start (spec 9.2: later edits must
    not change a running session). Uses the prefetch cache — callers must
    prefetch ``lexeme__senses__examples`` on the vocabulary queryset."""
    if item.phrase_id:
        phrase = item.phrase
        return {
            "schema_version": 1,
            "item_type": "phrase",
            "surface": phrase.surface,
            "speak_text": phrase.surface,
            "meaning_fa": phrase.meaning_fa,
            "note_fa": phrase.note_fa,
        }
    lexeme = item.lexeme
    sense = _first_published_sense(lexeme)
    example = None
    if sense is not None:
        examples = list(sense.examples.all())
        example = next((e for e in examples if e.is_canonical), examples[0] if examples else None)
    bank_entry = None
    if sense is not None:
        entries = list(lexeme.vocab_entries.all())
        bank_entry = next((entry for entry in entries if entry.sense_id == sense.id), entries[0] if entries else None)
    return {
        "schema_version": 1,
        "item_type": "lexeme",
        "base_form": lexeme.base_form,
        "speak_text": f"{lexeme.article} {lexeme.base_form}" if lexeme.article else lexeme.base_form,
        "part_of_speech": lexeme.part_of_speech,
        "article": lexeme.article or "",
        "plural_form": lexeme.plural_form or "",
        "forms": [form.surface for form in lexeme.forms.all()],
        "collocation_de": bank_entry.collocation_de if bank_entry else "",
        "collocation_fa": bank_entry.collocation_fa if bank_entry else "",
        "meaning_fa": sense.meaning_fa if sense else "",
        "register": sense.register if sense else "neutral",
        "note_fa": sense.contextual_note_fa if sense else "",
        "example_de": example.text_de if example else "",
        "example_fa": example.text_fa if example else "",
        "sense_id": str(sense.id) if sense else "",
    }


def _dialog_payload(lesson) -> dict | None:
    passage = lesson.passages.filter(status="published").first()
    if passage is None:
        return None
    return {
        "schema_version": 1,
        "passage_id": str(passage.id),
        "title_fa": passage.title_fa,
        "lines": passage.lines,
        "translation_fa": passage.translation_fa,
    }


def _review_item_payload(card: ReviewCard, *, pool_senses, correct_note_fa: str = "", detail=None) -> dict | None:
    """Build a review item from a card.

    Recognition MCQ needs authored-pool distractors (same-lesson senses) —
    never random bank picks (spec 9.1). With too few valid distractors the
    item is reported unavailable instead of lowering question quality.
    ``detail`` may be pre-resolved by the caller (batched session start).
    """
    if detail is None:
        detail = review_services.review_target_detail(card)
    if detail is None:
        return None
    payload = {
        "schema_version": 1,
        "card_id": str(card.id),
        "direction": card.direction,
        "target": detail,
    }
    if card.direction == ReviewDirection.RECOGNITION:
        distractors = [
            {"meaning_fa": s.meaning_fa}
            for s in pool_senses
            if s.id != card.target_id and s.meaning_fa != detail["meaning_fa"]
        ]
        distractors = distractors[:3]
        if len(distractors) < 2:
            return None
        options = [{"id": idx, "meaning_fa": detail["meaning_fa"]} for idx in [0]] + [
            {"id": idx + 1, "meaning_fa": d["meaning_fa"]} for idx, d in enumerate(distractors)
        ]
        rng = random.SystemRandom()
        rng.shuffle(options)
        correct = next(o for o in options if o["meaning_fa"] == detail["meaning_fa"])
        payload["options"] = options
        payload["correct_option"] = correct["id"]
        payload["policy"] = {
            "answer_kind": "option",
            "correct_option": correct["id"],
            "display_answer": detail["base_form"],
            "wrong_note_fa": f"معنی درست «{detail['base_form']}» در این بافت: «{detail['meaning_fa']}».",
        }
    else:
        require_article = None
        if detail["pos"] == "noun" and detail["article"]:
            require_article = {"article": detail["article"], "lemma": detail["base_form"]}
        display_answer = (
            f"{detail['article']} {detail['base_form']}" if require_article else detail["base_form"]
        )
        payload["policy"] = {
            "answer_kind": "text",
            "accepted": [detail["base_form"]],
            "case_insensitive": True,
            "terminal_punctuation_ok": True,
            "require_article": require_article,
            "display_answer": display_answer,
            "correct_note_fa": correct_note_fa,
            "wrong_note_fa": f"پاسخ درست: «{detail['base_form']}».",
        }
        # Retrieval in context (spec 10.3): when the canonical example carries
        # the exact expected surface, ask with a sentence blank instead of an
        # isolated word — otherwise fall back to the bare prompt.
        cloze_de = _cloze_from_example(detail.get("example_de", ""), display_answer)
        if cloze_de:
            payload["policy"]["cloze_de"] = cloze_de
    return payload


def _cloze_from_example(example_de: str, answer_surface: str) -> str:
    """Blank out the exact expected answer surface inside the canonical
    example; only an exact (case-insensitive) whole occurrence qualifies —
    conjugated forms never silently become the answer."""
    if not example_de or not answer_surface:
        return ""
    lowered = example_de.lower()
    needle = answer_surface.lower()
    pos = lowered.find(needle)
    if pos < 0:
        return ""
    before, after = example_de[:pos], example_de[pos + len(needle):]
    # word-boundary check on both sides
    if (before and (before[-1].isalnum() or before[-1] in "äöüßÄÖÜ")) or (
        after and (after[0].isalnum() or after[0] in "äöüßÄÖÜ")
    ):
        return ""
    return f"{before}___{after}"


def _lesson_sense_pool(lesson) -> list:
    """Published senses of the lesson's lexeme vocabulary."""
    senses = []
    for item in lesson.vocabulary.select_related("lexeme").prefetch_related("lexeme__senses").order_by("order"):
        lexeme = item.lexeme
        if lexeme is None:
            continue
        sense = _first_published_sense(lexeme)
        if sense:
            senses.append(sense)
    return senses


def _chapter_sense_pool(chapter) -> list:
    """Published senses owned by a word-list chapter's active entries."""
    from apps.content.models import VocabularyEntry

    senses = []
    entries = (
        VocabularyEntry.objects.filter(chapter=chapter, is_active=True)
        .select_related("sense", "lexeme")
        .prefetch_related("lexeme__senses")
        .order_by("order")
    )
    for entry in entries:
        if entry.sense is not None:
            senses.append(entry.sense)
        elif entry.lexeme is not None:
            sense = _first_published_sense(entry.lexeme)
            if sense:
                senses.append(sense)
    return senses


def _first_published_sense(lexeme):
    """First published sense by created_at (fallback: first sense), using the
    prefetch cache when available — ``lexeme.senses.all()`` never issues a
    query after ``prefetch_related``."""
    all_senses = sorted(lexeme.senses.all(), key=lambda s: s.created_at)
    for sense in all_senses:
        if sense.status == "published":
            return sense
    return all_senses[0] if all_senses else None


def _make_activity(session, *, order, kind, buffer=None, **kwargs) -> SessionActivity:
    """Create the activity row — or buffer it so the caller can bulk_create
    the whole session in one INSERT."""
    activity = SessionActivity(session=session, order=order, kind=kind, **kwargs)
    if buffer is None:
        activity.save()
        return activity
    buffer.append(activity)
    return activity


def _published_revision_map(exercises) -> dict:
    """{exercise_id: latest published revision} in one query — replaces the
    per-exercise ``published_revision`` property lookup."""
    revs = ExerciseRevision.objects.filter(
        exercise_id__in=[e.id for e in exercises], is_published=True
    ).order_by("exercise_id", "-revision_number")
    mapping: dict = {}
    for revision in revs:
        mapping.setdefault(revision.exercise_id, revision)
    return mapping


def _revision_from_map(exercise, revision_map: dict):
    """Latest published revision, or None when suspended (spec 22.1)."""
    revision = revision_map.get(exercise.id)
    if revision is None or revision.is_suspended:
        return None
    return revision


def existing_open_session(user, *, lesson=None):
    """The open session to resume — lesson mode keyed per lesson, flow modes
    keyed per user. select_for_update so two starts serialize."""
    qs = LearningSession.objects.filter(
        user=user, state__in=[SessionState.ACTIVE, SessionState.PAUSED]
    )
    if lesson is not None:
        qs = qs.filter(mode=SessionMode.LESSON, lesson=lesson)
    else:
        qs = qs.exclude(mode=SessionMode.LESSON)
    return qs.select_for_update().first()


# ---------------------------------------------------------------- start


@transaction.atomic
def start_lesson_session(*, user, lesson: Lesson, time_budget_minutes: int | None = None):
    """Start (or resume) a lesson session for the user (spec 10.1)."""
    if not lesson.is_published:
        raise NotFoundError("این درس منتشر نشده است.")
    if lesson.nights.exists():
        from . import tutor as tutor_services

        completed = set(
            LearningSession.objects.filter(
                user=user,
                lesson=lesson,
                mode=SessionMode.LESSON,
                state=SessionState.COMPLETED,
                night_number__isnull=False,
            ).values_list("night_number", flat=True)
        )
        next_night = next((number for number in range(1, 6) if number not in completed), None)
        if next_night is None:
            raise InvalidError("این درس کامل شده؛ از نقشهٔ A1 یک شب انتخاب کن.")
        return tutor_services.start_night_session(user=user, lesson=lesson, night_number=next_night)
    existing = existing_open_session(user, lesson=lesson)
    if existing is not None:
        return existing, False

    now = timezone.now()
    try:
        # Savepoint: a concurrent start wins the partial unique constraint
        # ("no row existed to lock" race); continue with the winner's session.
        with transaction.atomic():
            session = LearningSession.objects.create(
                user=user,
                lesson=lesson,
                mode=SessionMode.LESSON,
                state=SessionState.ACTIVE,
                time_budget_minutes=time_budget_minutes or lesson.estimated_minutes,
                started_at=now,
                last_active_at=now,
            )
    except IntegrityError:
        existing = existing_open_session(user, lesson=lesson)
        if existing is None:
            raise
        return existing, False

    pending: list[SessionActivity] = []

    def add(order, kind, **kwargs):
        pending.append(SessionActivity(session=session, order=order, kind=kind, **kwargs))

    order = 0
    objectives = [
        obj.objective.description_fa
        for obj in lesson.lesson_objectives.select_related("objective").order_by("order")
    ]
    add(
        order,
        ActivityKind.OBJECTIVES_INTRO,
        payload={
            "schema_version": 1,
            "title_fa": lesson.title_fa,
            "title_de": lesson.title_de,
            "minutes": session.time_budget_minutes,
            "objectives_fa": objectives,
            "summary_fa": lesson.summary_fa,
        },
    )
    order += 1

    # Due review items at the start — real cards only; a fresh user simply
    # gets no warmup (never invented prior stats, spec 27 / AC02).
    due = review_services.due_cards(user, limit=MAX_WARMUP_ITEMS)
    pool = _lesson_sense_pool(lesson)
    for card in due:
        order = _add_review_activity(session, card, order, pool=pool, buffer=pending)

    dialog = _dialog_payload(lesson)
    if dialog:
        add(order, ActivityKind.DIALOG_READING, payload=dialog)
        order += 1

    # Comprehension questions on the input come right after the dialog;
    # the rest of the exercises follow the vocabulary introduction (spec 27).
    links = list(lesson.exercises.select_related("exercise").order_by("order"))
    pre_vocab_kinds = {ExerciseKind.READING_QUESTION, ExerciseKind.CLOZE_CHOICE, ExerciseKind.LISTENING_CHOICE}
    learn_links = [l for l in links if l.stage == LessonExercise.Stage.LEARN]
    assessment_links = [l for l in links if l.stage == LessonExercise.Stage.ASSESSMENT]
    pre_links = [l for l in learn_links if l.exercise.kind in pre_vocab_kinds]
    post_links = [l for l in learn_links if l.exercise.kind not in pre_vocab_kinds]
    revision_map = _published_revision_map([l.exercise for l in links])

    for link in pre_links:
        revision = _revision_from_map(link.exercise, revision_map)
        if revision is None:
            continue  # suspended / unpublished content never enters sessions (spec 22.1)
        add(
            order,
            ActivityKind.EXERCISE,
            exercise=link.exercise,
            revision=revision,
            payload={"schema_version": 1, "title_fa": _exercise_title(revision)},
        )
        order += 1

    for vocab in (
        lesson.vocabulary.filter(role="target")
        .select_related("lexeme", "phrase")
        .prefetch_related("lexeme__senses__examples", "lexeme__forms", "lexeme__vocab_entries")
        .order_by("order")
    ):
        add(
            order,
            ActivityKind.VOCAB_INTRO,
            lexeme=vocab.lexeme,
            phrase=vocab.phrase,
            payload=_vocab_item_payload(vocab),
        )
        order += 1

    for link in post_links:
        revision = _revision_from_map(link.exercise, revision_map)
        if revision is None:
            continue
        add(
            order,
            ActivityKind.EXERCISE,
            exercise=link.exercise,
            revision=revision,
            payload={"schema_version": 1, "title_fa": _exercise_title(revision)},
        )
        order += 1

    # End-of-lesson assessment (spec 15): fresh items, no hints, graded per
    # skill separately from practice. Skipped entirely when nothing authored.
    for link in assessment_links:
        revision = _revision_from_map(link.exercise, revision_map)
        if revision is None:
            continue
        add(
            order,
            ActivityKind.ASSESSMENT_ITEM,
            exercise=link.exercise,
            revision=revision,
            payload={"schema_version": 1, "title_fa": _exercise_title(revision)},
        )
        order += 1

    add(order, ActivityKind.SUMMARY, payload={"schema_version": 1})

    SessionActivity.objects.bulk_create(pending)  # one INSERT for the whole session
    session.current_activity = pending[0]
    session.save(update_fields=["current_activity", "updated_at"])
    return session, True


@transaction.atomic
def start_review_session(*, user, limit: int = 10):
    """Build a review session from due cards (spec 12)."""
    existing = existing_open_session(user)
    if existing is not None:
        return existing, False
    cards = list(review_services.due_cards(user, limit=limit))
    if not cards:
        raise InvalidError("فعلاً مرور موعدداری نداری؛ درس بعدی را ادامه بده.")

    now = timezone.now()
    try:
        with transaction.atomic():  # savepoint against the concurrent-start race
            session = LearningSession.objects.create(
                user=user,
                mode=SessionMode.REVIEW,
                state=SessionState.ACTIVE,
                time_budget_minutes=10,
                started_at=now,
                last_active_at=now,
            )
    except IntegrityError:
        existing = existing_open_session(user)
        if existing is None:
            raise
        return existing, False

    pending: list[SessionActivity] = []
    order = 0
    details = review_services.review_target_details(cards)
    pools = _review_pools(cards)
    for card in cards:
        order = _add_review_activity(
            session, card, order, pool=pools.get(card.id), detail=details.get(card.id), buffer=pending
        )
    _make_activity(session, order=order, kind=ActivityKind.SUMMARY, payload={"schema_version": 1}, buffer=pending)
    SessionActivity.objects.bulk_create(pending)
    session.current_activity = pending[0]
    session.save(update_fields=["current_activity", "updated_at"])
    return session, True


def review_remediation_payload(card: ReviewCard) -> dict | None:
    detail = review_services.review_target_detail(card)
    if detail is None:
        return None
    return _review_item_payload(
        card,
        pool_senses=_card_distractor_pool(card, detail=detail),
        detail=detail,
    )


def _add_review_activity(session, card, order: int, *, pool=None, detail=None, buffer=None) -> int:
    """One review activity from a card; insufficient distractors become an
    honestly UNAVAILABLE item (spec 9.1) — never a degraded question."""
    if detail is None:
        detail = review_services.review_target_detail(card)
    if pool is None:
        pool = _card_distractor_pool(card, detail=detail)
    payload = _review_item_payload(card, pool_senses=pool, detail=detail)
    if payload is None:
        _make_activity(
            session,
            order=order,
            kind=ActivityKind.REVIEW_WARMUP_ITEM,
            card=card,
            payload={"schema_version": 1, "card_id": str(card.id), "unavailable_reason": "insufficient_options"},
            state=ActivityState.UNAVAILABLE,
            result=ResultCategory.UNAVAILABLE,
            buffer=buffer,
        )
    else:
        _make_activity(
            session, order=order, kind=ActivityKind.REVIEW_WARMUP_ITEM, card=card, payload=payload, buffer=buffer
        )
    return order + 1


def _review_pools(cards) -> dict:
    """{card_id: distractor sense pool} — home lessons and pools batched
    across all cards (a 10-card session costs one mapping query plus one
    pool per distinct home lesson, not per card). Cards from a word-list
    chapter without a lesson fall back to that chapter's senses."""
    from apps.content.models import LessonVocabulary, VocabularyChapter, VocabularyEntry

    sense_ids = [c.target_id for c in cards if c.target_type == ReviewTargetType.SENSE]
    phrase_ids = [c.target_id for c in cards if c.target_type == ReviewTargetType.PHRASE]
    target_lesson: dict = {}
    target_chapter: dict = {}
    if sense_ids or phrase_ids:
        rows = LessonVocabulary.objects.filter(
            Q(lexeme__senses__id__in=sense_ids) | Q(phrase_id__in=phrase_ids)
        ).values_list("lexeme__senses__id", "phrase_id", "lesson_id")
        for sense_id, phrase_id, lesson_id in rows:
            target = sense_id or phrase_id
            if target is not None and target not in target_lesson:
                target_lesson[target] = lesson_id
        chapter_rows = VocabularyEntry.objects.filter(
            Q(sense_id__in=sense_ids) | Q(phrase_id__in=phrase_ids)
        ).values_list("sense_id", "phrase_id", "chapter_id")
        for sense_id, phrase_id, chapter_id in chapter_rows:
            target = sense_id or phrase_id
            if target is not None and target not in target_chapter:
                target_chapter[target] = chapter_id

    pools_by_lesson: dict = {}
    pools_by_chapter: dict = {}
    pools: dict = {}
    for card in cards:
        lesson_id = target_lesson.get(card.target_id)
        if lesson_id is not None:
            if lesson_id not in pools_by_lesson:
                lesson = Lesson.objects.filter(pk=lesson_id).first()
                pools_by_lesson[lesson_id] = _lesson_sense_pool(lesson) if lesson else []
            pools[card.id] = pools_by_lesson[lesson_id]
            continue
        chapter_id = target_chapter.get(card.target_id)
        if chapter_id is None:
            pools[card.id] = []
            continue
        if chapter_id not in pools_by_chapter:
            chapter = VocabularyChapter.objects.filter(pk=chapter_id).first()
            pools_by_chapter[chapter_id] = _chapter_sense_pool(chapter) if chapter else []
        pools[card.id] = pools_by_chapter[chapter_id]
    return pools


def _card_distractor_pool(card, *, detail=None) -> list:
    """Distractor senses from the card's home lesson or word-list chapter."""
    if detail is None:
        detail = review_services.review_target_detail(card)
    if not detail:
        return []
    home_lessons = list(
        Lesson.objects.filter(
            Q(vocabulary__lexeme__senses__id=card.target_id) | Q(vocabulary__phrase__id=card.target_id)
        )[:1]
    )
    if home_lessons:
        return _lesson_sense_pool(home_lessons[0])
    from apps.content.models import VocabularyEntry

    entry = (
        VocabularyEntry.objects.filter(
            Q(sense_id=card.target_id) | Q(phrase_id=card.target_id)
        )
        .select_related("chapter")
        .first()
    )
    if entry is None:
        return []
    return _chapter_sense_pool(entry.chapter)


# ---------------------------------------------------------------- snapshot


def _stage_for_activity(activity, mode, *, tutor_night=False):
    if activity.kind == ActivityKind.SUMMARY:
        return "summary"
    if activity.kind == ActivityKind.REVIEW_WARMUP_ITEM:
        return "review" if mode in {SessionMode.REVIEW, SessionMode.REMEDIATION} else "warmup"
    if activity.kind == ActivityKind.TEACH_CARD:
        return "teach"
    if activity.kind == ActivityKind.DIALOG_READING and activity.payload.get("speaking"):
        return "production"
    if activity.kind in {
        ActivityKind.OBJECTIVES_INTRO,
        ActivityKind.DIALOG_READING,
        ActivityKind.VOCAB_INTRO,
    }:
        return "input"
    if activity.kind == ActivityKind.ASSESSMENT_ITEM:
        return "assessment"
    if activity.kind == ActivityKind.EXERCISE:
        if tutor_night and activity.exercise.skill == "listening":
            return "listening"
        if activity.exercise.skill == "writing" or activity.exercise.kind in _PRODUCTION_KINDS:
            return "production"
        return "practice"
    return "practice"


def _stage_payload(activities, current, mode, *, tutor_night=False):
    seen = []
    for activity in activities:
        key = _stage_for_activity(activity, mode, tutor_night=tutor_night)
        if key not in seen:
            seen.append(key)
    current_key = (
        _stage_for_activity(current, mode, tutor_night=tutor_night) if current else (seen[0] if seen else "none")
    )
    stages = [{"key": key, "label_fa": _STAGE_LABELS[key]} for key in seen]
    if tutor_night:
        open_stages = {
            _stage_for_activity(activity, mode, tutor_night=True)
            for activity in activities
            if activity.state not in {ActivityState.COMPLETED, ActivityState.SKIPPED, ActivityState.UNAVAILABLE}
        }
        for stage in stages:
            stage["complete"] = stage["key"] not in open_stages
    position = next((i + 1 for i, stage in enumerate(stages) if stage["key"] == current_key), 0)
    return {
        "stage_key": current_key,
        "stage_label_fa": _STAGE_LABELS.get(current_key, ""),
        "stage_position": position,
        "stage_count": len(stages),
        "stages": stages,
    }


def get_session_or_404(user, session_id) -> LearningSession:
    session = (
        LearningSession.objects.filter(pk=session_id).select_related("lesson", "current_activity").first()
    )
    if session is None or session.user_id != user.id:
        # Ownership probes must not distinguish "exists but not yours" (AC24).
        raise NotFoundError("جلسه پیدا نشد.")
    return session


def get_snapshot(*, user, session_id) -> dict:
    """Full server snapshot for the runner page.

    Answer keys (options.is_correct, accepted variants, correct option ids)
    are never included. The owner's own submitted answer and feedback are.
    """
    session = get_session_or_404(user, session_id)
    activities = list(session.activities.select_related("exercise").order_by("order"))
    done = sum(1 for a in activities if a.state in {ActivityState.COMPLETED, ActivityState.SKIPPED, ActivityState.UNAVAILABLE})
    summary_activity = next((a for a in activities if a.kind == ActivityKind.SUMMARY), None)
    lesson_title = session.lesson.title_fa if session.lesson else "مرور"

    current = next((activity for activity in activities if activity.id == session.current_activity_id), None)
    current_payload = None
    if current is not None:
        current_payload = _activity_snapshot(session, current)

    last_feedback = None
    if current is not None and current.state in {ActivityState.EVALUATED, ActivityState.FEEDBACK_SHOWN}:
        item = current_payload.get("exercise") or current_payload.get("review_item") or {}
        last_feedback = item.get("feedback")

    stage = _stage_payload(activities, current, session.mode, tutor_night=session.night_number is not None)
    lesson = session.lesson
    lesson_number = lesson.unit.order if lesson is not None and lesson.unit_id else None
    night = lesson.nights.filter(number=session.night_number).first() if lesson is not None and session.night_number else None
    current_index = next(
        (index + 1 for index, activity in enumerate(activities) if current is not None and activity.id == current.id),
        0,
    )
    remaining_minutes = sum(
        int((activity.payload or {}).get("minutes") or 1)
        for activity in activities
        if activity.state not in {ActivityState.COMPLETED, ActivityState.SKIPPED, ActivityState.UNAVAILABLE}
    )
    data = {
        "session": {
            "id": str(session.id),
            "mode": session.mode,
            "state": session.state,
            "lesson_id": str(session.lesson_id) if session.lesson_id else "",
            "lesson_title_fa": lesson_title,
            "lesson_number": lesson_number,
            "night_number": session.night_number,
            "night_title_fa": night.title_fa if night is not None else "",
            "night_title_de": night.title_de if night is not None else "",
            "time_budget_minutes": session.time_budget_minutes,
            "activity_index": current_index,
            "activity_total": len(activities),
            "estimated_remaining_minutes": remaining_minutes,
            "state_version": session.state_version,
            "progress_done": done,
            "progress_total": len(activities),
            **stage,
        },
        "activities": [
            {
                "order": a.order,
                "kind": a.kind,
                "state": a.state,
                "result": a.result or "",
            }
            for a in activities
        ],
        "current": current_payload,
        "feedback": last_feedback,
        "summary": summary_activity.payload.get("summary") if summary_activity else None,
    }
    return data


def _feedback_snapshot(activity: SessionActivity) -> dict | None:
    attempt_row = activity.attempts.select_related("evaluation", "presentation").order_by("-received_at").first()
    if attempt_row is None or attempt_row.evaluation is None:
        return None
    evaluation = attempt_row.evaluation
    if (activity.payload or {}).get("independent_check"):
        return {
            "result": "pending_evaluation" if evaluation.result == ResultCategory.PENDING_EVALUATION else "recorded",
            "feedback": {"title_fa": "پاسخ ثبت شد."},
            "dimensions": [],
            "user_answer": attempt_row.answer,
            "user_answer_text": attempt_row.answer.get("value", ""),
        }
    answer = attempt_row.answer
    items = attempt_row.presentation.rendered.get("items", [])
    if answer.get("type") == "option":
        chosen = next((item for item in items if item.get("option_id") == answer.get("option_id")), {})
        answer_text = chosen.get("de") or chosen.get("fa") or chosen.get("meaning_fa", "")
    elif answer.get("type") == "tokens":
        tokens = {item["token_id"]: item["text"] for item in items}
        answer_text = " ".join(tokens[token] for token in answer.get("order", []) if token in tokens)
    else:
        answer_text = answer.get("value", "")
    return {
        "result": evaluation.result,
        "feedback": evaluation.feedback,
        "dimensions": evaluation.dimensions,
        "user_answer": answer,
        "user_answer_text": answer_text,
    }


def _activity_snapshot(session, activity: SessionActivity) -> dict | None:
    base = {
        "order": activity.order,
        "kind": activity.kind,
        "state": activity.state,
        "result": activity.result or "",
    }
    if activity.kind in {ActivityKind.EXERCISE, ActivityKind.ASSESSMENT_ITEM}:
        return {**base, "exercise": _exercise_snapshot(activity)}
    if activity.kind == ActivityKind.REVIEW_WARMUP_ITEM:
        if activity.state == ActivityState.UNAVAILABLE:
            return {**base, "unavailable_reason": activity.payload.get("unavailable_reason", "")}
        return {**base, "review_item": _review_snapshot(activity)}
    if activity.kind == ActivityKind.SUMMARY:
        return {**base, "summary": activity.payload.get("summary")}
    # observation activities: content only
    content = {k: v for k, v in (activity.payload or {}).items() if k != "schema_version"}
    return {**base, "content": content}


def _open_presentation(activity: SessionActivity) -> Presentation | None:
    return activity.presentations.filter(is_open=True).first()


# Only display-facing prompt keys may leave the server. Everything else in a
# prompt (tokens = the correct order, accepted variants, patterns, …) is
# answer-key material and must never reach any client payload.
_PROMPT_DISPLAY_KEYS = {
    "source_de", "template_de", "item_de", "question_fa", "audio_de", "listen_note_fa",
    "text_de", "text_fa", "glossary", "task_fa", "situation_fa", "points_fa", "genre", "floor_plan",
}


def _exercise_snapshot(activity: SessionActivity) -> dict:
    revision = activity.revision
    prompt = revision.prompt or {}
    variant_index = (activity.payload or {}).get("variant_index", 0) or 0
    variants = (revision.answer_policy.payload.get("variants") or [])
    if variant_index and variant_index <= len(variants):
        prompt = {**prompt, **(variants[variant_index - 1].get("prompt") or {})}
    hints = list(revision.hints.all())
    shown = (activity.payload or {}).get("hints_shown", 0)
    assessment = activity.kind == ActivityKind.ASSESSMENT_ITEM
    answered = activity.state in {ActivityState.EVALUATED, ActivityState.FEEDBACK_SHOWN}
    prompt_display = {k: v for k, v in prompt.items() if k in _PROMPT_DISPLAY_KEYS}
    show_help = answered and not assessment
    if assessment or not prompt.get("reveal_translation", True) or (prompt.get("help_after_answer") and not answered):
        prompt_display.pop("text_fa", None)
        prompt_display.pop("glossary", None)
    media_ref = str(prompt.get("media_ref") or "").strip()
    if media_ref:
        from apps.content.models import MediaAsset

        asset = MediaAsset.objects.filter(source_ref=media_ref, kind=MediaAsset.Kind.AUDIO).first()
        transcript = ""
        if asset is not None and not assessment and prompt.get("reveal_transcript", True):
            if show_help or not prompt.get("help_after_answer"):
                transcript = asset.transcript_de.strip()
        available = (
            asset is not None and asset.file and asset.status == MediaAsset.AssetStatus.READY
            and (not asset.owner_id or asset.owner_id == activity.session.user_id)
        )
        prompt_display["media"] = {
            "url": asset.file.url if available else "",
            "book_ref": asset.book_ref if asset is not None else "",
            "missing": not available,
            "has_transcript": bool(transcript),
            "transcript_de": transcript,
        }
    data = {
        "exercise_kind": revision.exercise.kind,
        "skill": revision.exercise.skill,
        "activity_id": str(activity.id),
        "state": activity.state,
        "assessment": assessment,
        "title_fa": prompt.get("title_fa", ""),
        "prompt": prompt_display,
        "instructions_fa": revision.instructions_fa,
        "revision_number": revision.revision_number,
        "hints_total": len(hints),
        "hints_shown": shown,
        "hints": [h.text_fa for h in hints[:shown]],
        "presentation_id": None,
        "rendered": None,
        "feedback": None,
        "user_answer": None,
    }
    presentation = _open_presentation(activity)
    if presentation is not None and activity.state == ActivityState.PRESENTED:
        data["presentation_id"] = str(presentation.id)
        data["rendered"] = presentation.rendered
    elif activity.state in {ActivityState.EVALUATED, ActivityState.FEEDBACK_SHOWN}:
        data["feedback"] = _feedback_snapshot(activity)
    return data


def _review_snapshot(activity: SessionActivity) -> dict:
    payload = activity.payload or {}
    target = payload.get("target", {})
    direction = payload.get("direction")
    answered = activity.state in {ActivityState.EVALUATED, ActivityState.FEEDBACK_SHOWN}
    # Production prompt is the Persian meaning: the German form must not leak
    # before the user's own attempt (spec 10.3).
    show_target_form = direction == ReviewDirection.RECOGNITION or answered
    data = {
        "state": activity.state,
        "direction": direction,
        "target": {
            "meaning_fa": target.get("meaning_fa", ""),
            "base_form": target.get("base_form", "") if show_target_form else "",
        },
        "cloze_de": (payload.get("policy") or {}).get("cloze_de", ""),
        "presentation_id": None,
        "rendered": None,
        "feedback": None,
        "user_answer": None,
    }
    presentation = _open_presentation(activity)
    if presentation is not None and activity.state == ActivityState.PRESENTED:
        data["presentation_id"] = str(presentation.id)
        data["rendered"] = presentation.rendered
    elif answered:
        data["feedback"] = _feedback_snapshot(activity)
    return data


# ---------------------------------------------------------------- present


@transaction.atomic
def present_activity(*, user, session_id, order: int) -> Presentation:
    """Open one showing of the current item (spec 11.1). Mutating POST."""
    session = _locked_session(user, session_id)
    if session.state != SessionState.ACTIVE:
        raise ConflictError("این جلسه فعال نیست.")
    activity = session.current_activity
    if activity is None or activity.order != order:
        raise ConflictError("این فعالیت دیگر فعالیت جاری نیست.")
    if activity.kind not in {ActivityKind.EXERCISE, ActivityKind.ASSESSMENT_ITEM, ActivityKind.REVIEW_WARMUP_ITEM}:
        raise InvalidError("این فعالیت با مشاهده تکمیل می‌شود، نه بازنمایش.")

    if activity.state == ActivityState.UNAVAILABLE:
        raise ConflictError("این آیتم در دسترس نیست.")

    open_presentation = _open_presentation(activity)
    if open_presentation is not None:
        # Idempotent: two tabs get the same showing (AC11).
        return open_presentation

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


# ---------------------------------------------------------------- submit


def _canonical(payload) -> str:
    return json.dumps(payload, sort_keys=True, ensure_ascii=False)


def _locked_session(user, session_id) -> LearningSession:
    # Row lock on the session only — Postgres forbids FOR UPDATE on the
    # nullable side of an outer join, so related rows are fetched lazily.
    session = LearningSession.objects.select_for_update().filter(pk=session_id).first()
    if session is None or session.user_id != user.id:
        raise NotFoundError("جلسه پیدا نشد.")
    return session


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
    session = _locked_session(user, session_id)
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

    if activity.kind == ActivityKind.REVIEW_WARMUP_ITEM and activity.card_id:
        from apps.reviews.services import apply_result as apply_review_result

        apply_review_result(activity.card, outcome.category, attempt=attempt, now=now)

    return evaluation, False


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
            title_fa=_activity_title(activity),
            help_flags=help_flags,
            **{k: v for k, v in extra.items() if k in {"revision", "target_type"}},
        )
    elif category == ResultCategory.CORRECT_INDEPENDENT:
        mistakes_services.record_success(session.user, source_key=source_key, now=now)
    # correct_assisted / skipped / unavailable: neither an error nor a
    # resolution success (spec 12.3/13).


@transaction.atomic
def request_hint(*, user, session_id, order: int) -> str:
    """Show the next authored hint for the current exercise (spec AC04).

    Requesting is recorded as a flow event and the shown count is stored on
    the activity. Submission derives assistance from that server-side count
    and is graded as assisted, never as an independent success (spec 12.3).
    """
    session = _locked_session(user, session_id)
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


# ---------------------------------------------------------------- flow


@transaction.atomic
def observe_activity(*, user, session_id, order: int, payload: dict | None = None) -> SessionActivity:
    """Confirm an observation activity ('آماده‌ام' / 'ادامه') and advance (AC02).

    An observation is recorded as an ActivityEvent — never as a correct
    answer, XP or review success.
    """
    session = _locked_session(user, session_id)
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
    session = _locked_session(user, session_id)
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
def advance(*, user, session_id) -> SessionActivity:
    """Move past the current (already answered/evaluated) activity (spec 21.2).

    Submission and advancing are separate: clicking continue without an
    evaluation never scores the next item.
    """
    session = _locked_session(user, session_id)
    if session.state != SessionState.ACTIVE:
        raise ConflictError("این جلسه فعال نیست.")
    activity = session.current_activity
    if activity is None:
        raise ConflictError("فعالیتی برای ادامه وجود ندارد.")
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
        session.activities.filter(order__gt=session.current_activity.order).order_by("order").first()
        if session.current_activity
        else None
    )
    session.current_activity = next_activity
    session.state_version += 1
    session.last_active_at = now
    session.save(update_fields=["current_activity", "state_version", "last_active_at", "updated_at"])


@transaction.atomic
def pause(*, user, session_id) -> LearningSession:
    session = _locked_session(user, session_id)
    if session.state == SessionState.PAUSED:
        return session
    if session.state != SessionState.ACTIVE:
        raise ConflictError("فقط جلسهٔ فعال قابل توقف است.")
    session.state = SessionState.PAUSED
    session.state_version += 1
    session.save(update_fields=["state", "state_version", "updated_at"])
    return session


@transaction.atomic
def resume(*, user, session_id) -> LearningSession:
    session = _locked_session(user, session_id)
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
    session = _locked_session(user, session_id)
    if session.state in {SessionState.ABANDONED}:
        return session
    if session.state not in {SessionState.ACTIVE, SessionState.PAUSED}:
        raise ConflictError("این جلسه قابل لغو نیست.")
    session.state = SessionState.ABANDONED
    session.closed_at = timezone.now()
    session.state_version += 1
    session.save(update_fields=["state", "closed_at", "state_version", "updated_at"])
    return session


@transaction.atomic
def finish(*, user, session_id, force: bool = False) -> dict:
    """Complete the session once; repeated calls return the same summary.

    Unanswered items become ``skipped`` (never ``incorrect``). Lesson
    vocabulary gets directional review cards due the next day; finalization
    is idempotent so a retry never duplicates cards or counts (AC09/AC14).
    """
    session = _locked_session(user, session_id)
    now = timezone.now()
    if session.state == SessionState.COMPLETED:
        summary_activity = session.activities.filter(kind=ActivityKind.SUMMARY).first()
        return (summary_activity.payload or {}).get("summary", {}) if summary_activity else {}
    if session.state not in {SessionState.ACTIVE, SessionState.PAUSED}:
        raise ConflictError("این جلسه قابل پایان‌دادن نیست.")

    activities = list(session.activities.order_by("order"))
    # An evaluated/feedback-shown activity already has a real result; force
    # finishing must never turn it into "skipped" (spec 11.1 / AC14).
    answered_states = {
        ActivityState.COMPLETED,
        ActivityState.EVALUATED,
        ActivityState.FEEDBACK_SHOWN,
        ActivityState.SKIPPED,
        ActivityState.UNAVAILABLE,
    }
    pending = [
        activity
        for activity in activities
        if activity.kind != ActivityKind.SUMMARY and activity.state not in answered_states
    ]
    if pending and not force:
        raise ConflictError(
            f"{len(pending)} فعالیت بی‌پاسخ مانده است؛ برای پایان دادن، پایان را دوباره با تأیید «ثبت بدون پاسخ» بفرست."
        )
    skipped_titles: list[str] = []
    skipped_rows: list[SessionActivity] = []
    for activity in activities:
        if activity.kind == ActivityKind.SUMMARY:
            continue
        if activity.state in answered_states:
            continue
        title = ""
        if activity.kind in {ActivityKind.EXERCISE, ActivityKind.REVIEW_WARMUP_ITEM}:
            title = _activity_title(activity)
        else:
            title = (activity.payload or {}).get("title_fa") or (activity.payload or {}).get("surface") or ""
        skipped_titles.append(title)
        activity.state = ActivityState.SKIPPED
        activity.result = ResultCategory.SKIPPED
        activity.completed_at = now
        skipped_rows.append(activity)
    if skipped_rows:
        SessionActivity.objects.bulk_update(skipped_rows, ["state", "result", "completed_at"])

    # real counts from recorded results — no invented numbers (spec 16.2)
    results = [a.result for a in activities if a.kind in {ActivityKind.EXERCISE, ActivityKind.REVIEW_WARMUP_ITEM} and a.result]
    skills_tested = {}
    for activity in activities:
        if activity.kind == ActivityKind.EXERCISE and activity.result not in {
            "", None, ResultCategory.UNAVAILABLE, ResultCategory.PENDING_EVALUATION, ResultCategory.SKIPPED,
        }:
            skill = activity.exercise.skill
            skills_tested.setdefault(skill, {"tested": 0, "correct_independent": 0})
            skills_tested[skill]["tested"] += 1
            if activity.result == ResultCategory.CORRECT_INDEPENDENT:
                skills_tested[skill]["correct_independent"] += 1

    summary = {
        "schema_version": 1,
        "mode": session.mode,
        "counts": {
            "correct_independent": results.count(ResultCategory.CORRECT_INDEPENDENT),
            "correct_assisted": results.count(ResultCategory.CORRECT_ASSISTED),
            "partially_correct": results.count(ResultCategory.PARTIALLY_CORRECT),
            "incorrect": results.count(ResultCategory.INCORRECT),
            "revealed": results.count(ResultCategory.REVEALED),
            "pending_evaluation": results.count(ResultCategory.PENDING_EVALUATION),
            "skipped": results.count(ResultCategory.SKIPPED),
            "unavailable": results.count(ResultCategory.UNAVAILABLE),
        },
        "observations_count": session.events.filter(kind=ActivityEvent.KIND_OBSERVATION).count(),
        "skills_tested": skills_tested,
        "skipped_titles": [t for t in skipped_titles if t],
        "finished_at": now.isoformat(),
    }
    answered_total = sum(
        summary["counts"][key]
        for key in ("correct_independent", "correct_assisted", "partially_correct", "incorrect", "revealed")
    )
    summary["answered_total"] = answered_total
    summary["accuracy_percent"] = (
        round(100 * summary["counts"]["correct_independent"] / answered_total) if answered_total else 0
    )

    cards_created = 0
    answered = [r for r in results if r and r not in {ResultCategory.SKIPPED, ResultCategory.UNAVAILABLE}]
    if session.mode == SessionMode.LESSON and session.lesson_id and answered:
        if session.night_number:
            cards_created = review_services.ensure_cards_for_night(
                user,
                session.lesson,
                session.night_number,
                now=now,
                limit=review_services.NEW_CARDS_PER_NIGHT,
            )
            if session.night_number == session.lesson.nights.count():
                # Final night: sweep every remaining word so the whole
                # Lektion ends with at least one card per CSV word.
                cards_created += review_services.ensure_cards_for_lesson(
                    user, session.lesson, now=now, limit=None
                )
        else:
            cards_created = review_services.ensure_cards_for_lesson(
                user, session.lesson, now=now, limit=getattr(user, "daily_goal_new_words", None)
            )

    # End-of-lesson assessment (spec 15): per-skill score from fresh items,
    # kept separate from practice counts — a repeated in-session question is
    # never presented as an assessment result.
    assessment = {}
    for activity in activities:
        if activity.kind == ActivityKind.ASSESSMENT_ITEM and activity.result:
            skill = activity.exercise.skill
            entry = assessment.setdefault(skill, {"tested": 0, "correct_independent": 0, "results": {}})
            entry["results"][activity.result] = entry["results"].get(activity.result, 0) + 1
            if activity.result in {ResultCategory.UNAVAILABLE, ResultCategory.PENDING_EVALUATION, ResultCategory.SKIPPED}:
                continue
            entry["tested"] += 1
            if activity.result == ResultCategory.CORRECT_INDEPENDENT:
                entry["correct_independent"] += 1

    summary["assessment"] = assessment
    spoken_tasks = [
        activity.payload["task_slug"] for activity in activities
        if activity.kind == ActivityKind.DIALOG_READING and activity.payload.get("task_slug")
    ]
    if spoken_tasks:
        from apps.speaking.models import SpeakingAttempt

        summary["spoken_recordings"] = SpeakingAttempt.objects.filter(
            user=user, task__slug__in=spoken_tasks, asset__isnull=False, created_at__gte=session.started_at,
        ).values("task_id").distinct().count()
    # Versioned threshold (policy, not science): a tested skill under 50%
    # independent success gets a *recommendation*, never a failure label.
    summary["assessment_recommendations"] = [
        skill
        for skill, entry in assessment.items()
        if entry["tested"] and entry["correct_independent"] / entry["tested"] < 0.5
    ]
    if session.mode == SessionMode.LESSON and session.lesson_id and session.night_number:
        done_nights = set(
            LearningSession.objects.filter(
                user=user,
                lesson=session.lesson,
                mode=SessionMode.LESSON,
                state=SessionState.COMPLETED,
                night_number__isnull=False,
            ).values_list("night_number", flat=True)
        )
        done_nights.add(session.night_number)
        next_night = session.lesson.nights.exclude(number__in=done_nights).order_by("number").first()
        summary["lesson_number"] = session.lesson.unit.order if session.lesson.unit_id else None
        summary["lesson_slug"] = session.lesson.slug
        summary["night_number"] = session.night_number
        summary["night_total"] = session.lesson.nights.count()
        summary["lesson_complete"] = next_night is None
        summary["next_night"] = (
            {
                "number": next_night.number,
                "title_fa": next_night.title_fa,
                "title_de": next_night.title_de,
                "focus_fa": next_night.focus_fa,
                "minutes": next_night.estimated_minutes,
                "lesson_slug": session.lesson.slug,
                "lesson_number": session.lesson.unit.order if session.lesson.unit_id else None,
            }
            if next_night is not None
            else None
        )

        current_night = session.lesson.nights.filter(number=session.night_number).first()
        if current_night is not None:
            teach = current_night.beats.filter(beat_type="teach").first()
            words = []
            if teach is not None:
                words = [
                    {"de": word.get("de", ""), "fa": word.get("fa", "")}
                    for word in (teach.payload or {}).get("words") or []
                    if isinstance(word, dict)
                    and word.get("role") != "recognition"
                    and word.get("de")
                ][:6]
            summary["recap"] = {
                "grammar_fa": (teach.payload or {}).get("title_fa", "") if teach is not None else "",
                "words": words,
            }

    summary["review_cards_new"] = cards_created
    summary_activity = next((a for a in activities if a.kind == ActivityKind.SUMMARY), None)
    if summary_activity is None:  # defensive: complete without a summary card
        session.state = SessionState.COMPLETED
        session.completed_at = now
        session.current_activity = None
        session.state_version += 1
        session.save(update_fields=["state", "completed_at", "current_activity", "state_version", "updated_at"])
        return summary
    summary_activity.payload = {**summary_activity.payload, "summary": summary}
    summary_activity.state = ActivityState.COMPLETED
    summary_activity.completed_at = now
    summary_activity.save(update_fields=["payload", "state", "completed_at"])

    session.state = SessionState.COMPLETED
    session.completed_at = now
    session.current_activity = summary_activity
    session.state_version += 1
    session.save(update_fields=["state", "completed_at", "current_activity", "state_version", "updated_at"])
    return summary


def _activity_title(activity: SessionActivity) -> str:
    if activity.kind == ActivityKind.EXERCISE and activity.revision:
        return _exercise_title(activity.revision)
    payload = activity.payload or {}
    target = payload.get("target", {})
    return target.get("base_form", payload.get("card_id", ""))
