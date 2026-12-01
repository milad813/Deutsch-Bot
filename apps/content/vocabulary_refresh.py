"""Update the authored A1 word bank in place, preserving review history."""
from django.db import transaction

from .models import Example, LessonVocabulary, Lexeme, Phrase, Sense, VocabularyBook, VocabularyEntry, WordForm
from .parsing import A1_RENAMED_WORDS, parse_article, parse_verb_forms
from apps.reviews.models import ReviewCard, ReviewCardState, ReviewTargetType


class VocabularyRefreshError(ValueError):
    pass


@transaction.atomic
def refresh_a1(book, rows, *, dry_run):
    VocabularyBook.objects.select_for_update().get(pk=book.pk)
    entries = list(
        VocabularyEntry.objects.filter(chapter__book=book)
        .select_related("chapter", "lexeme", "sense", "phrase").order_by("chapter__order", "order")
    )
    if len(entries) != len(rows) or any(
        entry.chapter.order != row["lesson_number"]
        or row["german"] not in {entry.german, A1_RENAMED_WORDS.get(entry.german)}
        or entry.word_type != row["word_type"]
        for entry, row in zip(entries, rows)
    ):
        raise VocabularyRefreshError("ترتیب یا هویت واژه‌های A1 با فایل رسمی یکسان نیست.")

    changed = 0
    for entry, row in zip(entries, rows):
        fields = {
            "german": row["german"],
            "article": parse_article(row["article"], word_type=row["word_type"], plural=row["plural"]),
            "plural": row["plural"],
            "verb_forms": row["verb_forms"],
            "meaning_fa": row["persian"],
            "meaning_en": row["english"],
            "example_de": row["example_de"],
            "example_fa": row["example_fa"],
            "example_en": row.get("example_en", ""),
            "collocation_de": row["collocation_de"],
            "collocation_fa": row["collocation_fa"],
            "collocation_en": row.get("collocation_en", ""),
        }
        updates = {name: value for name, value in fields.items() if getattr(entry, name) != value}
        if not updates:
            continue
        changed += 1
        if dry_run:
            continue
        if entry.phrase_id:
            _refresh_phrase(entry, fields, updates)
        elif entry.lexeme_id and entry.sense_id:
            _refresh_lexeme(entry, fields, updates, book.source)
        VocabularyEntry.objects.filter(pk=entry.pk).update(**updates)
    return changed

def _refresh_phrase(entry, fields, updates):
    phrase = entry.phrase
    if "german" in updates and phrase.surface != fields["german"]:
        canonical = Phrase.objects.filter(surface=fields["german"]).first()
        if canonical:
            # Keep historical attempts and review events even if both spellings already have a card.
            cards = ReviewCard.objects.filter(target_type=ReviewTargetType.PHRASE, target_id=phrase.pk)
            for card in cards:
                duplicate = ReviewCard.objects.filter(
                    target_type=card.target_type, target_id=canonical.pk, user_id=card.user_id,
                    direction=card.direction, skill=card.skill,
                ).exists()
                if duplicate:
                    cards.filter(pk=card.pk).update(state=ReviewCardState.SUSPENDED, suspended_reason="اصلاح املای عبارت")
                else:
                    cards.filter(pk=card.pk).update(target_id=canonical.pk)
            LessonVocabulary.objects.filter(phrase=phrase).update(phrase=canonical)
            updates["phrase"] = canonical
            phrase = canonical
    if {"german", "meaning_fa", "meaning_en"} & updates.keys():
        Phrase.objects.filter(pk=phrase.pk).update(
            surface=fields["german"], meaning_fa=fields["meaning_fa"], meaning_en=fields["meaning_en"]
        )

def _refresh_lexeme(entry, fields, updates, source):
    lexeme_fields = {
        field: updates[key]
        for key, field in (("german", "base_form"), ("article", "article"), ("plural", "plural_form"))
        if key in updates
    }
    if lexeme_fields:
        Lexeme.objects.filter(pk=entry.lexeme_id).update(**lexeme_fields)
    if "meaning_fa" in updates:
        Sense.objects.filter(pk=entry.sense_id, meaning_fa=entry.meaning_fa).update(meaning_fa=fields["meaning_fa"])
    if "meaning_en" in updates:
        Sense.objects.filter(pk=entry.sense_id).update(meaning_en=fields["meaning_en"])
    if "collocation_fa" in updates:
        Sense.objects.filter(pk=entry.sense_id, contextual_note_fa=entry.collocation_fa).update(
            contextual_note_fa=fields["collocation_fa"],
        )
    if {"example_de", "example_fa", "example_en"} & updates.keys():
        Example.objects.filter(sense_id=entry.sense_id, text_de=entry.example_de, source=source).update(
            text_de=fields["example_de"], text_fa=fields["example_fa"], text_en=fields["example_en"],
        )
    if "verb_forms" in updates:
        old = dict(parse_verb_forms(entry.verb_forms))
        new = dict(parse_verb_forms(fields["verb_forms"]))
        WordForm.objects.filter(lexeme_id=entry.lexeme_id, surface__in=old.keys() - new.keys()).delete()
        for surface, label in new.items():
            WordForm.objects.update_or_create(
                lexeme_id=entry.lexeme_id, surface=surface,
                defaults={"features": {"schema_version": 1, "gram": {"form": label, "raw": surface}}},
            )
