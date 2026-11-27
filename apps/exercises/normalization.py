"""Answer normalization helpers (spec 11.2).

Rules implemented here:
- Unicode NFC, trim, collapse internal whitespace.
- Terminal-punctuation tolerance only when the item policy allows it.
- ``lower()`` for case-insensitive German comparison — never ``casefold()``,
  because casefold maps ``ß`` to ``ss`` and umlaut/ß spelling stays significant.
- No automatic ae/oe/ue/ss fallback; that exists only as an explicit policy
  (not enabled in Phase A).
"""
import unicodedata
from functools import lru_cache

_TERMINALS = ".!?؟…"


def normalize(value: str | None) -> str:
    """NFC + trim + collapse whitespace (including NBSP)."""
    if value is None:
        return ""
    text = unicodedata.normalize("NFC", str(value))
    text = text.replace("\u00a0", " ").replace("\u200c", "\u200c")  # NBSP collapsed, ZWNJ preserved
    return " ".join(text.split())


def strip_terminal_punctuation(value: str) -> str:
    text = value.rstrip()
    while text and text[-1] in _TERMINALS:
        text = text[:-1].rstrip()
    return text


def lower_key(value: str) -> str:
    """Case-insensitive key that keeps ß distinct from ss."""
    return value.lower()


def tokens(value: str) -> list[str]:
    return normalize(value).split()


@lru_cache(maxsize=None)
def _levenshtein(a: str, b: str) -> int:
    if not a:
        return len(b)
    if not b:
        return len(a)
    head_a, tail_a = a[0], a[1:]
    head_b, tail_b = b[0], b[1:]
    if head_a == head_b:
        return _levenshtein(tail_a, tail_b)
    return 1 + min(
        _levenshtein(tail_a, tail_b),
        _levenshtein(tail_a, b),
        _levenshtein(a, tail_b),
    )


def is_minor_typo(candidate: str, expected: str, max_distance: int = 1) -> bool:
    """Fuzzy distance is used only to suggest, never to accept (spec 11.2)."""
    if candidate == expected:
        return False
    return _levenshtein(lower_key(candidate), lower_key(expected)) <= max_distance
