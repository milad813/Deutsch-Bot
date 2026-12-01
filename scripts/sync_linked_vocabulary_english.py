"""Sync lesson-linked senses/examples with the audited vocabulary bank."""
from __future__ import annotations

from django.db import transaction

from apps.content.models import Example, LessonVocabulary, Phrase, VocabularyEntry

@transaction.atomic
def main() -> None:
    senses = 0
    examples = 0
    for link in LessonVocabulary.objects.filter(lexeme__isnull=False).select_related("lesson", "lexeme"):
        bank = (
            VocabularyEntry.objects.filter(
                chapter__lesson_id=link.lesson_id, lexeme_id=link.lexeme_id, is_active=True
            ).exclude(meaning_en="").first()
            or VocabularyEntry.objects.filter(lexeme_id=link.lexeme_id, is_active=True).exclude(meaning_en="").first()
            or VocabularyEntry.objects.filter(german=link.lexeme.base_form, is_active=True).exclude(meaning_en="").first()
        )
        if bank is None or not bank.meaning_en:
            continue
        for sense in link.lexeme.senses.filter(meaning_en=""):
            sense.meaning_fa = bank.meaning_fa
            sense.meaning_en = bank.meaning_en
            sense.save(update_fields=["meaning_fa", "meaning_en"])
            senses += 1
            if bank.example_de:
                example = sense.examples.filter(is_canonical=True).first() or sense.examples.first()
                if example is None:
                    Example.objects.create(
                        sense=sense, text_de=bank.example_de, text_fa=bank.example_fa,
                        text_en=bank.example_en, is_canonical=True, source="vocabulary-bank",
                    )
                    examples += 1
                else:
                    example.text_de = bank.example_de
                    example.text_fa = bank.example_fa
                    example.text_en = bank.example_en
                    example.save(update_fields=["text_de", "text_fa", "text_en"])
                    examples += 1
    phrases = 0
    for link in LessonVocabulary.objects.filter(phrase__isnull=False).select_related("phrase"):
        if link.phrase.meaning_en:
            continue
        bank = (
            VocabularyEntry.objects.filter(phrase=link.phrase, is_active=True).first()
            or VocabularyEntry.objects.filter(german=link.phrase.surface, is_active=True).first()
        )
        if bank is not None and bank.meaning_en:
            link.phrase.meaning_en = bank.meaning_en
            link.phrase.save(update_fields=["meaning_en"])
            phrases += 1
    print(f"synced senses={senses} examples={examples} phrases={phrases}")


if __name__ == "__main__":
    main()
