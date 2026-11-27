"""Pure tests for the deterministic grader (spec 11, 27 acceptance)."""
from apps.exercises.grading import (
    CORRECT_ASSISTED,
    CORRECT_INDEPENDENT,
    INCORRECT,
    PARTIALLY_CORRECT,
    REVEALED,
    grade_with_policy,
)


def _text(value, policy):
    return grade_with_policy({"type": "text", "value": value}, policy)


def _dims(outcome):
    return {d.key: d.status for d in outcome.dimensions}


TYPED_NAME = {
    "answer_kind": "text",
    "require_article": {"article": "der", "lemma": "Name"},
    "accepted": ["der Name"],
    "case_insensitive": True,
    "terminal_punctuation_ok": True,
    "display_answer": "der Name",
}

TRANSFORM = {
    "answer_kind": "text",
    "accepted": ["Wie heißt du"],
    "case_insensitive": True,
    "terminal_punctuation_ok": True,
    "register": {"wrong_register_variants": ["Wie heißen Sie"]},
    "display_answer": "Wie heißt du?",
}


def test_typed_recall_full_correct():
    outcome = _text("der Name", TYPED_NAME)
    assert outcome.category == CORRECT_INDEPENDENT
    dims = _dims(outcome)
    assert dims["meaning"] == "correct"
    assert dims["article"] == "correct"


def test_typed_recall_article_missing_keeps_word_evidence():
    """«Name» alone: meaning correct, article missing — per-dimension result (spec 27)."""
    outcome = _text("Name", TYPED_NAME)
    assert outcome.category == PARTIALLY_CORRECT
    dims = _dims(outcome)
    assert dims["meaning"] == "correct"
    assert dims["article"] == "missing"
    assert "der" in outcome.feedback["body_fa"]


def test_typed_recall_article_wrong():
    outcome = _text("die Name", TYPED_NAME)
    assert outcome.category == PARTIALLY_CORRECT
    assert _dims(outcome)["article"] == "wrong"
    assert _dims(outcome)["meaning"] == "correct"


def test_typed_recall_lowercase_noun_soft_error():
    outcome = _text("der name", TYPED_NAME)
    assert outcome.category == CORRECT_INDEPENDENT
    assert _dims(outcome)["spelling"] == "soft_error"


def test_typed_recall_wrong_word():
    outcome = _text("das Buch", TYPED_NAME)
    assert outcome.category == INCORRECT
    assert _dims(outcome)["meaning"] == "wrong"


def test_typed_recall_close_typo_suggested_not_accepted():
    outcome = _text("der Nahme", TYPED_NAME)
    assert outcome.category == INCORRECT
    assert "Name" in outcome.feedback["body_fa"]  # suggestion, not acceptance


def test_transform_punctuation_and_case_tolerated():
    assert _text("Wie heißt du?", TRANSFORM).category == CORRECT_INDEPENDENT
    assert _text("wie heißt du", TRANSFORM).category == CORRECT_INDEPENDENT


def test_transform_wrong_register_is_explained_not_spelling_error():
    outcome = _text("Wie heißen Sie?", TRANSFORM)
    assert outcome.category == INCORRECT
    assert _dims(outcome)["register"] == "wrong"
    assert _dims(outcome)["meaning"] == "correct"


def test_umlaut_substitution_not_auto_accepted():
    """ae/oe/ue/ss fallback is off — «heisst» ≠ «heißt» (spec 11.2)."""
    outcome = _text("Wie heisst du", TRANSFORM)
    assert outcome.category == INCORRECT


def test_transform_yes_no_question_is_not_the_target():
    outcome = _text("Heißt du Sara?", TRANSFORM)
    assert outcome.category == INCORRECT


def test_reorder_token_order():
    policy = {"answer_kind": "token_order", "correct_order": [0, 1, 2, 3], "display_answer": "Ich wohne in Berlin."}
    ok = grade_with_policy({"type": "tokens", "order": [0, 1, 2, 3]}, policy)
    assert ok.category == CORRECT_INDEPENDENT
    bad = grade_with_policy({"type": "tokens", "order": [1, 0, 2, 3]}, policy)
    assert bad.category == INCORRECT


PROD_CITY = {
    "answer_kind": "text",
    "patterns": [
        {"segments": [["ich", "wohne", "in"]], "slots": 1},
        {"segments": [["in"]], "slots": 1},
    ],
    "forbidden_slot_words": ["berlin"],
    "require_slot_capitalization": True,
    "morphology_notes": {"ich wohnen": "صرف فعل برای ich «wohne» است."},
    "display_answer": "Ich wohne in …",
}


def test_production_pattern_and_inversion_both_accepted():
    assert _text("Ich wohne in Shiraz.", PROD_CITY).category == CORRECT_INDEPENDENT
    inverted = _text("In Shiraz wohne ich.", PROD_CITY)
    assert inverted.category == CORRECT_INDEPENDENT


def test_production_lowercase_slot_soft_error():
    outcome = _text("ich wohne in shiraz", PROD_CITY)
    assert outcome.category == CORRECT_INDEPENDENT
    assert _dims(outcome)["spelling"] == "soft_error"


def test_production_repeated_example_rejected():
    outcome = _text("Ich wohne in Berlin.", PROD_CITY)
    assert outcome.category == INCORRECT
    assert "تکرار" in outcome.feedback["title_fa"] or "تکرار" in outcome.feedback["body_fa"]


def test_production_morphology_error_keeps_meaning_note():
    """«Ich wohnen in …» → morphology wrong, meaning preserved (spec 27)."""
    outcome = _text("Ich wohnen in Shiraz", PROD_CITY)
    assert outcome.category == INCORRECT
    dims = _dims(outcome)
    assert dims["morphology"] == "wrong"
    assert dims["meaning"] == "correct"


def test_production_pattern_tolerates_attached_punctuation():
    policy = {
        "answer_kind": "text",
        "patterns": [{"segments": [["hallo", "ich", "bin"], ["wie", "geht's"]],
                      "slots": 2, "trailing_max_words": 4}],
        "require_slot_capitalization": False,
        "display_answer": "Hallo, ich bin … . Wie geht's? — Danke, gut. Und dir?",
    }
    outcome = _text("Hallo, ich bin Reza. Wie geht's? Danke, gut. Und dir?", policy)
    assert outcome.category == CORRECT_INDEPENDENT


def test_transfer_compound_pattern():
    policy = {
        "answer_kind": "text",
        "patterns": [{"segments": [["ich", "heiße"], ["und", "ich", "wohne", "in"]], "slots": 2}],
        "forbidden_slot_words": ["sara", "amir", "berlin"],
        "require_slot_capitalization": True,
        "display_answer": "Ich heiße … und ich wohne in …",
    }
    ok = _text("Ich heiße Reza und ich wohne in Tabriz.", policy)
    assert ok.category == CORRECT_INDEPENDENT
    assert _text("Ich heiße Sara und ich wohne in Tabriz.", policy).category == INCORRECT
    assert _text("Ich heiße Reza und ich wohne in Berlin.", policy).category == INCORRECT
    assert _text("Ich heiße Reza und ich wohne in", policy).category == INCORRECT


def test_help_flags_map_to_assisted_or_revealed():
    flags = {"revealed": True}
    outcome = grade_with_policy({"type": "text", "value": "der Name"}, TYPED_NAME, flags)
    assert outcome.category == REVEALED

    outcome = grade_with_policy({"type": "text", "value": "der Name"}, TYPED_NAME, {"hint": True})
    assert outcome.category == CORRECT_ASSISTED

    # a wrong answer stays wrong regardless of help
    outcome = grade_with_policy({"type": "text", "value": "das Buch"}, TYPED_NAME, {"hint": True})
    assert outcome.category == INCORRECT
