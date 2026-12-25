"""Build review activities with distractors from the learner's course."""
import random

from django.db.models import Q

from apps.curriculum.models import Lesson
from apps.learning.models import ActivityKind, ActivityState, ResultCategory, SessionActivity
from apps.reviews import services as review_services
from apps.reviews.models import ReviewCard, ReviewDirection, ReviewTargetType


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
        meanings = list(dict.fromkeys(
            sense.meaning_fa
            for sense in pool_senses
            if sense.id != card.target_id and sense.meaning_fa and sense.meaning_fa != detail["meaning_fa"]
        ))[:3]
        if len(meanings) < 3:
            # Four-option contract: never present a 2-3 option question.
            return None
        options = [
            {"id": index, "meaning_fa": meaning}
            for index, meaning in enumerate([detail["meaning_fa"], *meanings])
        ]
        random.SystemRandom().shuffle(options)
        payload["options"] = options
        payload["correct_option"] = 0
        payload["policy"] = {
            "answer_kind": "option",
            "correct_option": 0,
            "display_answer": detail["base_form"],
            "wrong_note_fa": f"معنی درست «{detail['base_form']}» در این بافت: «{detail['meaning_fa']}».",
        }
    else:
        # Production direction, tap-only: choose the correct German form
        # (with article for nouns) from four options. Distractors are
        # same-pool German forms; for nouns the other-article variants of
        # the same lemma are preferred because article choice is exactly
        # what a Persian speaker must automatize.
        display_answer = (
            f"{detail['article']} {detail['base_form']}"
            if detail["pos"] == "noun" and detail["article"]
            else detail["base_form"]
        )
        distractors: list[str] = []
        if detail["pos"] == "noun" and detail["article"]:
            distractors.extend(
                f"{article} {detail['base_form']}"
                for article in ("der", "die", "das")
                if article != detail["article"]
            )
            distractors.append(detail["base_form"])
        for sense in pool_senses:
            if len(distractors) >= 3:
                break
            if sense.id == card.target_id:
                continue
            lexeme = getattr(sense, "lexeme", None)
            if lexeme is None:
                continue
            surface = (
                f"{lexeme.article} {lexeme.base_form}"
                if lexeme.part_of_speech == "noun" and lexeme.article
                else lexeme.base_form
            )
            if surface and surface != display_answer and surface not in distractors:
                distractors.append(surface)
        if len(distractors) < 3:
            from apps.learning import mcq as _mcq

            for surface in _mcq.four_options(display_answer):
                if len(distractors) >= 3:
                    break
                if surface != display_answer and surface not in distractors:
                    distractors.append(surface)
        surfaces = [display_answer, *distractors[:3]]
        options = [
            {"id": index, "de": surface, "meaning_fa": ""}
            for index, surface in enumerate(surfaces)
        ]
        random.SystemRandom().shuffle(options)
        payload["options"] = options
        payload["correct_option"] = 0
        plural_note = (
            f" جمع آن: «{detail['plural_form']}»." if detail.get("plural_form") else ""
        )
        payload["policy"] = {
            "answer_kind": "option",
            "correct_option": 0,
            "display_answer": display_answer,
            "correct_note_fa": correct_note_fa,
            "wrong_note_fa": (
                f"صورت درست: «{display_answer}» یعنی «{detail['meaning_fa']}»."
                f"{plural_note} اسم را همیشه با آرتیکلش یاد بگیر."
            ),
        }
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


def lesson_sense_pool(lesson) -> list:
    """Published senses of the lesson's lexeme vocabulary."""
    senses = []
    for item in lesson.vocabulary.select_related("lexeme").prefetch_related("lexeme__senses").order_by("order"):
        lexeme = item.lexeme
        if lexeme is None:
            continue
        sense = first_published_sense(lexeme)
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
            sense = first_published_sense(entry.lexeme)
            if sense:
                senses.append(sense)
    return senses


def first_published_sense(lexeme):
    """First published sense by created_at (fallback: first sense), using the
    prefetch cache when available — ``lexeme.senses.all()`` never issues a
    query after ``prefetch_related``."""
    all_senses = sorted(lexeme.senses.all(), key=lambda s: s.created_at)
    for sense in all_senses:
        if sense.status == "published":
            return sense
    return all_senses[0] if all_senses else None


def make_activity(session, *, order, kind, buffer=None, **kwargs) -> SessionActivity:
    """Create the activity row — or buffer it so the caller can bulk_create
    the whole session in one INSERT."""
    activity = SessionActivity(session=session, order=order, kind=kind, **kwargs)
    if buffer is None:
        activity.save()
        return activity
    buffer.append(activity)
    return activity


def review_remediation_payload(card: ReviewCard) -> dict | None:
    detail = review_services.review_target_detail(card)
    if detail is None:
        return None
    return _review_item_payload(
        card,
        pool_senses=_card_distractor_pool(card, detail=detail),
        detail=detail,
    )


def add_review_activity(session, card, order: int, *, pool=None, detail=None, buffer=None) -> int:
    """One review activity from a card; insufficient distractors become an
    honestly UNAVAILABLE item (spec 9.1) — never a degraded question."""
    if card.target_type == ReviewTargetType.OBJECTIVE:
        from apps.learning.study_goals import add_goal_review

        rows = buffer if buffer is not None else []
        result = add_goal_review(session, card, order, rows)
        if buffer is None and rows:
            rows[0].save()
        return result
    if detail is None:
        detail = review_services.review_target_detail(card)
    if pool is None:
        pool = _card_distractor_pool(card, detail=detail)
    payload = _review_item_payload(card, pool_senses=pool, detail=detail)
    if payload is None:
        make_activity(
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
        make_activity(
            session, order=order, kind=ActivityKind.REVIEW_WARMUP_ITEM, card=card, payload=payload, buffer=buffer
        )
    return order + 1


def review_pools(cards) -> dict:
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
                pools_by_lesson[lesson_id] = lesson_sense_pool(lesson) if lesson else []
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
        return lesson_sense_pool(home_lessons[0])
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
