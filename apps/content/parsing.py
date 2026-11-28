"""Shared CSV parsing helpers for vocabulary authoring.

The source CSV uses coloured article markers (``🔵 der``) and a pipe-separated
verb-form column. Both the management command and the web importer must read
those exactly the same way, so the parsing lives here instead of in a command.
"""
import re

from .models import Article, PartOfSpeech

ARTICLE_RE = re.compile(r"\b(der|die|das)\b", re.IGNORECASE)

POS_MAP = {
    "Noun": PartOfSpeech.NOUN,
    "Verb": PartOfSpeech.VERB,
    "Phrase": PartOfSpeech.PHRASE,
}

VERB_FORM_LABELS = ["praeteritum", "partizip_ii", "third_form"]

A1_RENAMED_WORDS = {
    **{word: word.lower() for word in ("Wer", "Wie", "Wo", "Woher", "Wann")},
    "Skialpin": "alpine Skifahren",
    '''"Wie geht' s?"''': "Wie geht's?",
    '''"Was darf' s denn sein?"''': "Was darf's denn sein?",
}


def parse_article(raw: str, *, word_type: str, plural: str) -> str:
    match = ARTICLE_RE.search(raw or "")
    if match:
        return match.group(1).lower()
    # plural-only nouns (Eltern, Möbel, …) still take the plural article
    if word_type == "Noun" and (plural or "").strip().lower().startswith("die "):
        return Article.DIE
    return ""


def parse_verb_forms(raw: str) -> list[tuple[str, str]]:
    parts = [part.strip() for part in (raw or "").split("|") if part.strip()]
    return [
        (surface, VERB_FORM_LABELS[index] if index < len(VERB_FORM_LABELS) else "form")
        for index, surface in enumerate(parts)
    ]
