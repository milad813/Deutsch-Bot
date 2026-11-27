"""Contract tests for authored answer patterns and the curriculum validator.

These lock two authoring guarantees:
1. A pattern whose slot count cannot be resolved is a loud author error,
   never a silent never-match.
2. Free slots are bounded, so a word salad cannot pass as a sentence.
"""
import pytest

from apps.curriculum.content.a1 import LESSONS
from apps.exercises.grading import (
    CORRECT_INDEPENDENT,
    INCORRECT,
    _match_pattern,
    grade_with_policy,
    validate_pattern,
)


def _text(value, policy):
    return grade_with_policy({"type": "text", "value": value}, policy)


def _spec(slug):
    return next(spec for spec in LESSONS if spec["slug"] == slug)


def _exercise(slug, key):
    return next(ex for ex in _spec(slug)["exercises"] if ex["key"] == key)


def test_pattern_requires_separators_when_slots_exceed_anchors():
    with pytest.raises(ValueError):
        validate_pattern({"segments": [["ich", "habe"]], "slots": 2})
    validate_pattern({"segments": [["ich", "habe"]], "slots": 2, "slot_separators": [["und"]]})


def test_separator_splits_trailing_slots():
    pattern = {"segments": [["ich", "habe"]], "slots": 2, "slot_separators": [["und"]]}
    assert _match_pattern("Ich habe einen Bruder und eine Schwester", pattern) == [
        ["einen", "Bruder"],
        ["eine", "Schwester"],
    ]
    assert _match_pattern("Ich habe einen Bruder eine Schwester", pattern) is None


def test_trailing_slot_is_word_bounded():
    policy = {
        "answer_kind": "text",
        "patterns": [{"segments": [["am"]], "slots": 1}],
        "display_answer": "Am …",
    }
    assert _text("Am Montag", policy).category == CORRECT_INDEPENDENT
    assert _text("Am Zeit Montag habe ich Zeit", policy).category == INCORRECT


def test_interior_slot_is_word_bounded():
    policy = {
        "answer_kind": "text",
        "patterns": [{"segments": [["am"], ["habe", "ich", "zeit"]], "slots": 1}],
        "display_answer": "Am … habe ich Zeit",
    }
    assert _text("Am Montag habe ich Zeit", policy).category == CORRECT_INDEPENDENT
    assert _text("Am Zeit Montag Dienstag Mittwoch habe ich Zeit", policy).category == INCORRECT


def test_two_object_pattern_grades_a_real_sentence():
    """l03 e8: «Ich habe ___ und ___» must accept a well-formed answer.

    The authored pattern is one segment with two slots; without the connector
    anchor (or an explicit separator) it can never match — the bug this test
    guards against.
    """
    policy = {"answer_kind": "text", "require_slot_capitalization": False, **_exercise("meine-familie", "e8")["policy"]}
    outcome = _text("Ich habe einen Bruder und eine Schwester", policy)
    assert outcome.category == CORRECT_INDEPENDENT


def test_l06_variant_accepts_plural_moechten():
    """l06 e8 variant: «Wir ___ und ___» — correct German is «möchten»."""
    variant = _exercise("essen-und-trinken", "e8")["policy"]["variants"][0]["policy"]
    policy = {"answer_kind": "text", "require_slot_capitalization": False, **variant}
    outcome = _text("Wir möchten eine Suppe und ein Wasser", policy)
    assert outcome.category == CORRECT_INDEPENDENT


def test_all_authored_patterns_validate():
    from apps.curriculum.content.validator import validate_specs

    errors = []
    for spec in LESSONS:
        errors.extend(validate_specs([spec]))
    assert errors == []


@pytest.mark.parametrize(
    ("slug", "key", "answer"),
    [
        ("meine-familie", "e8", "Ich habe einen Bruder und eine Schwester"),
        ("zeit-und-termine", "e8", "Am Montag treffe ich Ali um 8 Uhr"),
        ("zeit-und-termine", "a4", "Hast du am Montag um 8 Uhr Zeit"),
        ("wohnen-und-zimmer", "e8", "In meiner Wohnung ist ein Bett und ein Buch ist auf dem Tisch"),
        ("arbeit-und-alltag", "e7", "Um 9 fange ich an"),
        ("verkehr-und-fahrkarten", "e8", "Ich nehme den Bus um 9 Uhr"),
        ("zahlen-und-buchstabieren", "e7", "Meine Telefonnummer ist null eins zwei drei vier fünf sechs sieben"),
        ("wohnen-und-zimmer", "e7", "Meine Wohnung hat zwei Zimmer und eine Küche"),
    ],
)
def test_guided_production_accepts_a_well_formed_answer(slug, key, answer):
    policy = {
        "answer_kind": "text",
        "require_slot_capitalization": False,
        **_exercise(slug, key)["policy"],
    }
    assert _text(answer, policy).category == CORRECT_INDEPENDENT

