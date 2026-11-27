"""Pure tests for answer normalization (spec 11.2)."""
from apps.exercises import normalization as N


def test_normalize_composes_unicode_to_nfc():
    decomposed = "Na\u0308me"  # N + combining diaeresis
    assert N.normalize(decomposed) == "Näme"


def test_normalize_collapses_whitespace_and_nbsp():
    assert N.normalize("  der   Name\u00a0") == "der Name"


def test_strip_terminal_punctuation_variants():
    assert N.strip_terminal_punctuation("der Name.") == "der Name"
    assert N.strip_terminal_punctuation("Wie heißt du?") == "Wie heißt du"
    assert N.strip_terminal_punctuation("Ich wohne in Shiraz...") == "Ich wohne in Shiraz"
    assert N.strip_terminal_punctuation("Berlin") == "Berlin"


def test_lower_key_keeps_sz_distinct_from_ss():
    # casefold() would map ß → ss; our lower key must not.
    assert N.lower_key("Straße") == "straße"
    assert N.lower_key("Straße") != N.lower_key("strasse")
    assert "straße".casefold() == "strasse"  # documents why casefold is avoided


def test_minor_typo_suggestion():
    assert N.is_minor_typo("Nahme", "Name")
    assert not N.is_minor_typo("Termin", "Name")
    assert not N.is_minor_typo("Name", "Name")  # identical is not a typo
