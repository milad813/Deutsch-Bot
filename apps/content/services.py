"""Authoring operations for the shared vocabulary bank.

A ``VocabularyEntry`` is the learner-facing row; ``Lexeme/Sense/Phrase`` are
what practice and review actually target. These helpers keep both layers in
sync without deleting history: editing an entry never removes review cards,
attempts or mistakes, and a lexeme shared by another entry is never mutated.
"""
from django.db import transaction
from django.db.models import Max

from apps.curriculum.models import CEFRLevel, ContentStatus

from .models import (
    Example,
    LessonVocabulary,
    Lexeme,
    PartOfSpeech,
    Phrase,
    Sense,
    VocabularyEntry,
    WordForm,
)
from .parsing import POS_MAP, parse_article, parse_verb_forms


def _next_entry_order(chapter) -> int:
    current = chapter.entries.aggregate(Max("order"))["order__max"] or 0
    return current + 1


def _lexeme_is_shared(lexeme: Lexeme, entry: VocabularyEntry | None) -> bool:
    links = lexeme.vocab_entries.all()
    if entry is not None and entry.pk:
        links = links.exclude(pk=entry.pk)
    return links.exists()


def _pick_lexeme(entry: VocabularyEntry, pos: str, *, level: str) -> Lexeme:
    """Reuse a compatible lexeme, otherwise create a private one.

    A shared lexeme is reused only when the authored word and part of speech
    are unchanged; any rename/article change gets its own row so other
    entries and their review cards are not rewritten.
    """
    current = entry.lexeme
    if current is not None:
        shared = _lexeme_is_shared(current, entry)
        same_word = current.base_form == entry.german and current.part_of_speech == pos
        same_article = (current.article or "") == (entry.article or "")
        if not shared or (same_word and same_article):
            current.base_form = entry.german
            current.part_of_speech = pos
            current.article = entry.article
            current.plural_form = entry.plural
            current.status = ContentStatus.PUBLISHED
            current.save()
            return current

    lexeme = Lexeme.objects.filter(
        base_form=entry.german,
        part_of_speech=pos,
        article=entry.article,
    ).first()
    if lexeme is None:
        lexeme = Lexeme.objects.create(
            base_form=entry.german,
            part_of_speech=pos,
            article=entry.article,
            plural_form=entry.plural,
            level=level,
            status=ContentStatus.PUBLISHED,
        )
    return lexeme


def _pick_sense(lexeme: Lexeme, entry: VocabularyEntry) -> Sense:
    current = entry.sense
    if current is not None and current.lexeme_id == lexeme.id:
        shared = current.vocab_entries.exclude(pk=entry.pk).exists()
        if not shared:
            current.meaning_fa = entry.meaning_fa
            current.meaning_en = entry.meaning_en
            current.topic = entry.chapter.title_de
            current.contextual_note_fa = entry.collocation_fa
            current.status = ContentStatus.PUBLISHED
            current.save()
            return current
    sense, created = Sense.objects.get_or_create(
        lexeme=lexeme,
        meaning_fa=entry.meaning_fa,
        defaults={
            "meaning_en": entry.meaning_en,
            "topic": entry.chapter.title_de,
            "contextual_note_fa": entry.collocation_fa,
            "status": ContentStatus.PUBLISHED,
        },
    )
    if not created and entry.meaning_en and sense.meaning_en != entry.meaning_en:
        sense.meaning_en = entry.meaning_en
        sense.save(update_fields=["meaning_en"])
    return sense


def _sync_example(sense: Sense, entry: VocabularyEntry) -> None:
    if not entry.example_de:
        return
    example = sense.examples.filter(is_canonical=True).first()
    if example is None:
        Example.objects.create(
            sense=sense,
            text_de=entry.example_de,
            text_fa=entry.example_fa,
            text_en=entry.example_en,
            is_canonical=True,
            source="manual",
        )
        return
    example.text_de = entry.example_de
    example.text_fa = entry.example_fa
    example.text_en = entry.example_en
    example.save(update_fields=["text_de", "text_fa", "text_en"])


def _sync_forms(lexeme: Lexeme, entry: VocabularyEntry) -> None:
    for surface, label in parse_verb_forms(entry.verb_forms):
        WordForm.objects.get_or_create(
            lexeme=lexeme,
            surface=surface,
            defaults={"features": {"schema_version": 1, "gram": {"form": label, "raw": surface}}},
        )


def _sync_structured(entry: VocabularyEntry, pos: str) -> None:
    level = entry.chapter.book.level or CEFRLevel.A1
    if pos == PartOfSpeech.PHRASE:
        phrase = Phrase.objects.filter(surface=entry.german).first()
        if phrase is None:
            phrase = Phrase.objects.create(
                surface=entry.german,
                meaning_fa=entry.meaning_fa,
                meaning_en=entry.meaning_en,
                level=level,
                status=ContentStatus.PUBLISHED,
            )
        else:
            phrase.meaning_fa = entry.meaning_fa
            phrase.meaning_en = entry.meaning_en
            phrase.status = ContentStatus.PUBLISHED
            phrase.save(update_fields=["meaning_fa", "meaning_en", "status"])
        entry.phrase = phrase
        entry.lexeme = None
        entry.sense = None
        entry.save(update_fields=["phrase", "lexeme", "sense"])
        return

    entry.phrase = None
    lexeme = _pick_lexeme(entry, pos, level=level)
    sense = _pick_sense(lexeme, entry)
    _sync_example(sense, entry)
    _sync_forms(lexeme, entry)
    entry.lexeme = lexeme
    entry.sense = sense
    entry.save(update_fields=["lexeme", "sense", "phrase"])


def ensure_lesson_link(entry: VocabularyEntry) -> LessonVocabulary | None:
    """Add a review link for the chapter's lesson, after the target items.

    Cards are still created by ``ensure_cards_for_lesson`` at session start,
    so adding a word never dumps a whole chapter into a learner's queue.
    """
    lesson = entry.chapter.lesson
    if lesson is None or not (entry.lexeme_id or entry.phrase_id):
        return None
    links = lesson.vocabulary.all()
    if entry.lexeme_id:
        existing = links.filter(lexeme_id=entry.lexeme_id).first()
        target = {"lexeme_id": entry.lexeme_id, "phrase_id": None}
    else:
        existing = links.filter(phrase_id=entry.phrase_id).first()
        target = {"phrase_id": entry.phrase_id, "lexeme_id": None}
    if existing is not None:
        return existing
    current = links.aggregate(Max("order"))["order__max"] or 0
    link = LessonVocabulary(
        lesson=lesson,
        role=LessonVocabulary.ROLE_REVIEW,
        order=max(1000, current + 1),
        **target,
    )
    link.save()
    return link


@transaction.atomic
def save_entry(
    *,
    chapter,
    german: str,
    word_type: str,
    meaning_fa: str,
    article: str = "",
    plural: str = "",
    verb_forms: str = "",
    meaning_en: str = "",
    example_de: str = "",
    example_fa: str = "",
    example_en: str = "",
    collocation_de: str = "",
    collocation_fa: str = "",
    collocation_en: str = "",
    entry: VocabularyEntry | None = None,
    link_lesson: bool = True,
) -> VocabularyEntry:
    if entry is None:
        entry = VocabularyEntry(chapter=chapter, order=_next_entry_order(chapter))
    elif entry.chapter_id != chapter.id:
        entry.chapter = chapter
        entry.order = _next_entry_order(chapter)

    entry.german = german.strip()
    entry.word_type = word_type
    entry.article = parse_article(article, word_type=word_type, plural=plural)
    entry.plural = plural.strip()
    entry.verb_forms = verb_forms.strip()
    entry.meaning_fa = meaning_fa.strip()
    entry.meaning_en = meaning_en.strip()
    entry.example_de = example_de.strip()
    entry.example_fa = example_fa.strip()
    entry.example_en = example_en.strip()
    entry.collocation_de = collocation_de.strip()
    entry.collocation_fa = collocation_fa.strip()
    entry.collocation_en = collocation_en.strip()
    entry.is_active = True
    entry.save()

    _sync_structured(entry, POS_MAP.get(word_type, PartOfSpeech.OTHER))
    if link_lesson:
        ensure_lesson_link(entry)
    return entry


def hide_entry(entry: VocabularyEntry) -> VocabularyEntry:
    entry.is_active = False
    entry.save(update_fields=["is_active"])
    return entry


def restore_entry(entry: VocabularyEntry) -> VocabularyEntry:
    entry.is_active = True
    entry.save(update_fields=["is_active"])
    return entry
