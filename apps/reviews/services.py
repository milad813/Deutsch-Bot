"""Review scheduling and card management (spec 12).

Card generation policy (which targets get cards, first due date) is kept
separate from the scheduling engine: the engine is the versioned py-fsrs
adapter in ``fsrs_adapter`` (ADR-0002). Swapping the engine must never
require rewriting lesson content.
"""
from django.conf import settings
from django.db import transaction
from django.db.models import Count, Q
from django.utils import timezone

from apps.content.models import Phrase, Sense
from apps.curriculum.models import Lesson

from . import fsrs_adapter
from .models import GRAMMAR_SKILLS, ReviewCard, ReviewCardState, ReviewDirection, ReviewEvent, ReviewTargetType

from apps.learning.models import ResultCategory  # noqa: F401  (re-exported for callers)

_POLICY = settings.REVIEW_SCHEDULER_POLICY
NEW_CARDS_PER_NIGHT = 12


def policy_label() -> str:
    return fsrs_adapter.engine_label()


@transaction.atomic
def _create_cards(user, targets, *, now, limit: int | None, start_now: bool) -> int:
    created = 0
    new_items = 0
    seen: set[tuple[str, object]] = set()
    for target in targets:
        target_type, target_id = target[0], target[1]
        role = target[2] if len(target) > 2 else "target"
        if target_id is None or (target_type, target_id) in seen:
            continue
        seen.add((target_type, target_id))
        if limit is not None and new_items >= limit:
            break
        due_at = now if start_now else fsrs_adapter.new_card_due(now=now)
        created_for_item = 0
        directions = (
            (ReviewDirection.RECOGNITION,)
            if role == "recognition"
            else (ReviewDirection.RECOGNITION, ReviewDirection.PRODUCTION)
        )
        for direction in directions:
            _, was_created = ReviewCard.objects.get_or_create(
                user=user,
                target_type=target_type,
                target_id=target_id,
                direction=direction,
                skill="vocabulary",
                defaults={
                    "due_at": due_at,
                    "algorithm": fsrs_adapter.ALGORITHM,
                    "algorithm_version": _POLICY["version"],
                },
            )
            created_for_item += 1 if was_created else 0
        created += created_for_item
        if created_for_item:
            new_items += 1
    return created


def ensure_cards_for_lesson(user, lesson: Lesson, *, now=None, limit: int | None = None) -> int:
    """Create directional cards for a lesson's vocabulary (once per target).

    ``limit`` caps how many *new* vocabulary items get cards in this call, so
    a lesson linked to a textbook chapter can grow the review queue gradually
    instead of dumping a whole chapter at once. Existing cards are left
    untouched — an earlier due date is preserved (spec 10.3). Returns the
    number of newly created cards.
    """
    now = now or timezone.now()
    targets = []
    for item in lesson.vocabulary.select_related("lexeme", "phrase").order_by("order"):
        if item.lexeme_id:
            sense = (
                item.lexeme.senses.filter(status="published").order_by("created_at").first()
                or item.lexeme.senses.first()
            )
            if sense is None:
                continue
            targets.append((ReviewTargetType.SENSE, sense.id, item.role))
        else:
            targets.append((ReviewTargetType.PHRASE, item.phrase_id, item.role))
    return _create_cards(user, targets, now=now, limit=limit, start_now=False)


def ensure_cards_for_night(
    user, lesson: Lesson, night_number: int, *, now=None, limit: int | None = None
) -> int:
    """Create cards for the words taught in one Starten-Wir night.

    Night-scoped links are the source of truth: a lesson may contain far more
    words than one night can teach. Target words are created first so a tight
    budget never hides the productive vocabulary behind recognition-only
    words. Existing cards and due dates are preserved.
    """
    if not night_number:
        return 0
    now = now or timezone.now()
    scoped = lesson.vocabulary.filter(night_number=night_number)
    if not scoped.exists():
        # Older/demo lessons predate night-scoped vocabulary links. Keep them
        # usable without pretending unrelated words belong to this night.
        scoped = lesson.vocabulary.filter(night_number__isnull=True)
    items = scoped.select_related("lexeme", "phrase").order_by("order")
    targets = []
    for item in items:
        if item.lexeme_id:
            sense = (
                item.lexeme.senses.filter(status="published").order_by("created_at").first()
                or item.lexeme.senses.first()
            )
            if sense is None:
                continue
            targets.append((ReviewTargetType.SENSE, sense.id, item.role))
        elif item.phrase_id:
            targets.append((ReviewTargetType.PHRASE, item.phrase_id, item.role))
    targets.sort(key=lambda target: target[2] == "recognition")
    return _create_cards(user, targets, now=now, limit=limit, start_now=False)


def ensure_cards_for_chapter(
    user, chapter, *, now=None, limit: int | None = None, start_now: bool = True
) -> int:
    """Create cards for a word-list chapter's active entries (no lesson needed).

    Word-list chapters without a curriculum lesson have no ``LessonVocabulary``
    rows, so ``ensure_cards_for_lesson`` cannot see them. Manual chapter review
    starts immediately instead of resting a day.
    """
    now = now or timezone.now()
    targets = []
    for entry in (
        chapter.entries.filter(is_active=True)
        .select_related("sense", "lexeme", "phrase")
        .prefetch_related("lexeme__senses")
        .order_by("order")
    ):
        if entry.sense_id:
            targets.append((ReviewTargetType.SENSE, entry.sense_id))
        elif entry.lexeme_id:
            senses = sorted(entry.lexeme.senses.all(), key=lambda s: s.created_at)
            published = next((s for s in senses if s.status == "published"), None)
            sense = published or (senses[0] if senses else None)
            if sense is None:
                continue
            targets.append((ReviewTargetType.SENSE, sense.id))
        elif entry.phrase_id:
            targets.append((ReviewTargetType.PHRASE, entry.phrase_id))
    return _create_cards(user, targets, now=now, limit=limit, start_now=start_now)


def due_cards(user, *, now=None, limit=None):
    qs = ReviewCard.objects.filter(
        user=user, due_at__lte=now or timezone.now()
    ).exclude(state=ReviewCardState.SUSPENDED).exclude(skill__in=GRAMMAR_SKILLS).order_by("due_at")
    return qs[:limit] if limit else qs


_STATE_HARDNESS = {
    ReviewCardState.NEW: 0, ReviewCardState.LEARNING: 1, ReviewCardState.REVIEW: 2,
}


def due_cards_for_session(user, *, now=None, limit=None):
    """Due cards with one card per target, keeping the harder direction.

    Recognition and production cards for the same sense share a due date, so
    adding both verbatim made the same word appear twice in a row. Prefer the
    card with more misses, then the less-stable state, then production.
    """
    cards = due_cards(user, now=now).annotate(
        misses=Count("events", filter=Q(events__result=ResultCategory.INCORRECT)),
    )
    chosen = {}
    for card in cards:
        key = (card.target_type, card.target_id)
        current = chosen.get(key)
        rank = (card.misses, -_STATE_HARDNESS.get(card.state, 3),
                card.direction == ReviewDirection.PRODUCTION)
        if current is None or rank > current[0]:
            chosen[key] = (rank, card)
    rows = sorted((card for _, card in chosen.values()), key=lambda card: (card.due_at, str(card.id)))
    return rows[:limit] if limit else rows


def cards_for_vocabulary_entry(user, entry):
    """Both directional cards for an entry's sense/phrase, if they exist."""
    if entry.sense_id:
        target_type, target_id = ReviewTargetType.SENSE, entry.sense_id
    elif entry.phrase_id:
        target_type, target_id = ReviewTargetType.PHRASE, entry.phrase_id
    else:
        return ReviewCard.objects.none()
    return ReviewCard.objects.filter(
        user=user,
        target_type=target_type,
        target_id=target_id,
        skill="vocabulary",
    )


@transaction.atomic
def suspend_cards(user, cards, *, reason: str = "learned_by_user") -> int:
    """Mark cards learned by removing them from the due queue.

    This is a personal scheduling decision, not evidence of learning: no
    ReviewEvent is written and no accuracy/streak metric changes.
    """
    ids = [card.pk for card in cards if str(card.user_id) == str(user.pk)]
    if not ids:
        return 0
    return ReviewCard.objects.filter(user=user, pk__in=ids).update(
        state=ReviewCardState.SUSPENDED,
        suspended_reason=reason,
        updated_at=timezone.now(),
    )


@transaction.atomic
def reset_cards(user, cards, *, now=None) -> int:
    """Return suspending cards to the new queue without fabricating history."""
    ids = [card.pk for card in cards if str(card.user_id) == str(user.pk)]
    if not ids:
        return 0
    now = now or timezone.now()
    return ReviewCard.objects.filter(user=user, pk__in=ids).update(
        state=ReviewCardState.NEW,
        fsrs_state=None,
        last_result="",
        due_at=now,
        suspended_reason="",
        updated_at=now,
    )


@transaction.atomic
def apply_result(card: ReviewCard, result: str, *, attempt=None, now=None) -> ReviewCard:
    """Apply one graded review attempt: log + reschedule in one transaction.

    An immediate correct answer after an error is still only practice data —
    resolving *mistakes* is the mistakes app's delayed policy (spec 13).
    The FSRS mapping (independent ≤ Good, wrong = Again, assisted never an
    independent success) lives in the versioned rating map (spec 12.3).
    """
    return fsrs_adapter.apply_result(card, result, attempt=attempt, now=now)


def _canonical_example(sense):
    """First canonical example (fallback: any example) — prefetch cache friendly."""
    examples = list(sense.examples.all())
    return next((e for e in examples if e.is_canonical), examples[0] if examples else None)


def review_target_details(cards) -> dict:
    """Resolve the targets for a queue or session in batches."""
    from apps.content.models import Phrase, Sense
    from apps.curriculum.models import LearningObjective

    details = {}
    sense_ids = {c.target_id for c in cards if c.target_type == ReviewTargetType.SENSE}
    phrase_ids = {c.target_id for c in cards if c.target_type == ReviewTargetType.PHRASE}
    senses = {
        s.id: s for s in Sense.objects.select_related("lexeme").prefetch_related("examples").filter(pk__in=sense_ids)
    }
    phrases = {p.id: p for p in Phrase.objects.filter(pk__in=phrase_ids)}
    objective_ids = {c.target_id for c in cards if c.target_type == ReviewTargetType.OBJECTIVE}
    objectives = dict(LearningObjective.objects.filter(pk__in=objective_ids).values_list("pk", "description_fa"))
    for card in cards:
        if card.target_type == ReviewTargetType.SENSE:
            sense = senses.get(card.target_id)
            if sense is None:
                continue
            lexeme = sense.lexeme
            example = _canonical_example(sense)
            details[card.id] = {
                "kind": "sense",
                "sense_id": str(sense.id),
                "meaning_fa": sense.meaning_fa,
                "meaning_en": sense.meaning_en,
                "base_form": lexeme.base_form,
                "article": lexeme.article or "",
                "plural_form": lexeme.plural_form or "",
                "pos": lexeme.part_of_speech,
                "example_de": example.text_de if example else "",
                "example_en": example.text_en if example else "",
                "speak_text": f"{lexeme.article} {lexeme.base_form}" if lexeme.article else lexeme.base_form,
            }
        elif card.target_type == ReviewTargetType.PHRASE:
            phrase = phrases.get(card.target_id)
            if phrase is None:
                continue
            details[card.id] = {
                "kind": "phrase",
                "phrase_id": str(phrase.id),
                "meaning_fa": phrase.meaning_fa,
                "meaning_en": phrase.meaning_en,
                "base_form": phrase.surface,
                "article": "",
                "plural_form": "",
                "pos": "phrase",
                "speak_text": phrase.surface,
            }
        elif description := objectives.get(card.target_id):
            details[card.id] = {"kind": "objective", "meaning_fa": description, "base_form": ""}
    return details


def review_target_detail(card: ReviewCard):
    """Resolve the card target to display + grading data (server-side)."""
    if card.target_type == ReviewTargetType.SENSE:
        sense = (
            Sense.objects.select_related("lexeme").prefetch_related("examples").filter(pk=card.target_id).first()
        )
        if sense is None:
            return None
        lexeme = sense.lexeme
        example = _canonical_example(sense)
        return {
            "kind": "sense",
            "sense_id": str(sense.id),
            "meaning_fa": sense.meaning_fa,
            "meaning_en": sense.meaning_en,
            "base_form": lexeme.base_form,
            "article": lexeme.article or "",
            "plural_form": lexeme.plural_form or "",
            "pos": lexeme.part_of_speech,
            "example_de": example.text_de if example else "",
            "example_en": example.text_en if example else "",
            "speak_text": f"{lexeme.article} {lexeme.base_form}" if lexeme.article else lexeme.base_form,
        }
    if card.target_type == ReviewTargetType.PHRASE:
        phrase = Phrase.objects.filter(pk=card.target_id).first()
        if phrase is None:
            return None
        return {
            "kind": "phrase",
            "phrase_id": str(phrase.id),
            "meaning_fa": phrase.meaning_fa,
            "meaning_en": phrase.meaning_en,
            "base_form": phrase.surface,
            "article": "",
            "plural_form": "",
            "pos": "phrase",
            "speak_text": phrase.surface,
        }
    return None
