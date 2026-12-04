"""Compose standalone lesson and review sessions."""
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.curriculum.models import Lesson
from apps.exercises.models import ExerciseKind, ExerciseRevision, LessonExercise
from apps.learning.models import ActivityKind, ActivityState, LearningSession, SessionActivity, SessionMode, SessionState
from apps.learning.review_items import (
    add_review_activity,
    first_published_sense,
    lesson_sense_pool,
    make_activity,
    review_pools,
)
from apps.learning.session_state import InvalidError, NotFoundError, existing_open_session, exercise_title
from apps.reviews import services as review_services

MAX_WARMUP_ITEMS = 3
LEGACY_STARTEN_UNITS = {
    "stell-dich-vor": 1, "zahlen-und-buchstabieren": 1, "meine-familie": 2,
    "essen-und-trinken": 3, "kaufen-und-preise": 3, "arbeit-und-alltag": 4,
    "zeit-und-termine": 5, "wohnen-und-zimmer": 6, "stadt-und-weg": 8,
    "verkehr-und-fahrkarten": 8, "gesundheit-basics": 11, "nachricht-und-anfrage": 12,
}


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
            "meaning_en": phrase.meaning_en,
            "note_fa": phrase.note_fa,
        }
    lexeme = item.lexeme
    sense = first_published_sense(lexeme)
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
        "meaning_en": sense.meaning_en if sense else "",
        "register": sense.register if sense else "neutral",
        "note_fa": sense.contextual_note_fa if sense else "",
        "example_de": example.text_de if example else "",
        "example_fa": example.text_fa if example else "",
        "example_en": example.text_en if example else "",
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


def published_revision_map(exercises) -> dict:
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


@transaction.atomic
def start_lesson_session(*, user, lesson: Lesson, time_budget_minutes: int | None = None):
    """Start (or resume) a lesson session for the user (spec 10.1)."""
    if not lesson.is_published:
        raise NotFoundError("این درس منتشر نشده است.")
    existing = existing_open_session(user, lesson=lesson)
    if existing is not None:
        return existing, False
    if lesson.slug in LEGACY_STARTEN_UNITS and lesson.unit.course.slug == "a1-foundation":
        replacement = Lesson.objects.filter(
            unit__course__slug="starten-wir-a1", unit__order=LEGACY_STARTEN_UNITS[lesson.slug],
            status="published", nights__beats__payload__has_key="mobile_version",
        ).distinct().first()
        if replacement:
            lesson = replacement
    night_numbers = list(lesson.nights.order_by("number").values_list("number", flat=True))
    if night_numbers:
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
        next_night = next((number for number in night_numbers if number not in completed), None)
        if next_night is None:
            raise InvalidError(f"این درس کامل شده؛ از نقشهٔ {lesson.level or 'A1'} یک شب انتخاب کن.")
        return tutor_services.start_night_session(user=user, lesson=lesson, night_number=next_night)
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
    # gets no warmup (never invented prior stats, spec 27 / AC02). Warmups do
    # not repeat a word that this lesson is about to teach.
    taught_targets = set()
    for vocab in lesson.vocabulary.filter(role="target").select_related("lexeme"):
        if vocab.lexeme_id:
            taught_targets.update(vocab.lexeme.senses.values_list("id", flat=True))
    due = [
        card for card in review_services.due_cards_for_session(user, limit=MAX_WARMUP_ITEMS * 2)
        if card.target_id not in taught_targets
    ][:MAX_WARMUP_ITEMS]
    pool = lesson_sense_pool(lesson)
    for card in due:
        order = add_review_activity(session, card, order, pool=pool, buffer=pending)

    # Put comprehension questions before the vocabulary introduction.
    links = list(lesson.exercises.select_related("exercise").order_by("order"))
    pre_vocab_kinds = {ExerciseKind.READING_QUESTION, ExerciseKind.CLOZE_CHOICE, ExerciseKind.LISTENING_CHOICE}
    learn_links = [l for l in links if l.stage == LessonExercise.Stage.LEARN]
    assessment_links = [l for l in links if l.stage == LessonExercise.Stage.ASSESSMENT]
    pre_links = [l for l in learn_links if l.exercise.kind in pre_vocab_kinds]
    post_links = [l for l in learn_links if l.exercise.kind not in pre_vocab_kinds]
    revision_map = published_revision_map([l.exercise for l in links])
    dialog = _dialog_payload(lesson)
    inline_dialog = dialog and any(
        link.exercise.kind == ExerciseKind.READING_QUESTION and revision.prompt.get("dialogue_inline")
        for link in pre_links if (revision := _revision_from_map(link.exercise, revision_map)) is not None
    )
    if dialog and not inline_dialog:
        add(order, ActivityKind.DIALOG_READING, payload=dialog)
        order += 1

    for link in pre_links:
        revision = _revision_from_map(link.exercise, revision_map)
        if revision is None:
            continue  # suspended / unpublished content never enters sessions (spec 22.1)
        payload = {"schema_version": 1, "title_fa": exercise_title(revision)}
        if inline_dialog and link.exercise.kind == ExerciseKind.READING_QUESTION and revision.prompt.get("dialogue_inline"):
            payload["reading_dialogue"] = dialog
        add(
            order,
            ActivityKind.EXERCISE,
            exercise=link.exercise,
            revision=revision,
            payload=payload,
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
            payload={"schema_version": 1, "title_fa": exercise_title(revision)},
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
            payload={"schema_version": 1, "title_fa": exercise_title(revision)},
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
    cards = list(review_services.due_cards_for_session(user, limit=limit))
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
    pools = review_pools(cards)
    for card in cards:
        order = add_review_activity(
            session, card, order, pool=pools.get(card.id), detail=details.get(card.id), buffer=pending
        )
    make_activity(session, order=order, kind=ActivityKind.SUMMARY, payload={"schema_version": 1}, buffer=pending)
    SessionActivity.objects.bulk_create(pending)
    session.current_activity = next(row for row in pending if row.state != ActivityState.UNAVAILABLE)
    session.save(update_fields=["current_activity", "updated_at"])
    return session, True
