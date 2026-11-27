"""TutorPack contract tests (plan §6). No database needed."""
from copy import deepcopy

from apps.curriculum.content.tutorpack import spec_from_pack, validate_pack


def _pack() -> dict:
    return {
        "schema_version": 1,
        "course": {"slug": "starten-wir-a1", "title_fa": "Starten Wir A1"},
        "lektion": {
            "number": 1,
            "unit_title_fa": "سلام",
            "slug": "sw-test-l01",
            "title_fa": "Lektion 1",
            "topic": "سلام",
            "summary_fa": "خلاصه",
            "minutes": 300,
            "objectives": [["sw-test-1", "سلام کنم."], ["sw-test-2", "معرفی کنم."]],
        },
        "vocab": [
            {"kind": "lexeme", "pos": "noun", "base_form": "Name", "article": "der", "meaning_fa": "نام"},
        ],
        "exercises": [
            {
                "key": "d1",
                "kind": "cloze_typed",
                "skill": "grammar",
                "prompt": {"source_de": "Ich ___ gut."},
                "policy": {"answer_kind": "text", "accepted": ["bin"]},
            },
        ],
        "media": [],
        "nights": [
            {
                "number": number,
                "title_fa": f"شب {number}",
                "estimated_minutes": 60,
                "beats": [
                    {"stable_key": f"n{number}-teach", "type": "teach", "minutes": 5,
                     "payload": {"title_fa": "title", "body_fa": "body"}},
                    {"stable_key": f"n{number}-input", "type": "input", "minutes": 5,
                     "payload": {"title_fa": "input", "lines": [
                         {"speaker": "A", "de": "Hallo."}, {"speaker": "B", "de": "Hi."}]}},
                    {"stable_key": f"n{number}-drill", "type": "drill", "minutes": 2, "exercise_key": "d1"},
                    {"stable_key": f"n{number}-wrap", "type": "wrap", "minutes": 2,
                     "payload": {"summary_fa": "خلاصه"}},
                ],
            }
            for number in range(1, 6)
        ],
    }


def test_valid_pack_has_no_errors():
    assert validate_pack(_pack()) == []


def test_all_five_nights_required():
    pack = _pack()
    pack["nights"] = pack["nights"][:4]
    errors = validate_pack(pack)
    assert any("پنج شب" in error for error in errors)


def test_answer_keys_forbidden_in_beat_payload():
    pack = _pack()
    pack["nights"][0]["beats"][0]["payload"]["accepted"] = ["bin"]
    errors = validate_pack(pack)
    assert any("کلید-پاسخ" in error for error in errors)


def test_duplicate_exercise_key_rejected():
    pack = _pack()
    pack["exercises"].append(deepcopy(pack["exercises"][0]))
    errors = validate_pack(pack)
    assert any("تکراری" in error for error in errors)


def test_drill_must_reference_known_exercise():
    pack = _pack()
    pack["nights"][2]["beats"][2]["exercise_key"] = "missing"
    errors = validate_pack(pack)
    assert any("در exercises نیست" in error for error in errors)


def test_text_policy_can_use_patterns_instead_of_accepted():
    pack = _pack()
    pack["exercises"][0]["kind"] = "guided_production"
    pack["exercises"][0]["skill"] = "writing"
    pack["exercises"][0]["policy"] = {
        "answer_kind": "text",
        "patterns": [{"segments": [["ich", "bin"]], "slots": 1}],
    }
    assert validate_pack(pack) == []


def test_spec_from_pack_maps_course_and_lesson():
    spec = spec_from_pack(_pack())
    assert spec["slug"] == "sw-test-l01"
    assert spec["unit_order"] == 1
    assert spec["course_title_fa"] == "Starten Wir A1"
    assert spec["objectives"] == [("sw-test-1", "سلام کنم."), ("sw-test-2", "معرفی کنم.")]


def test_guided_production_pattern_must_be_unambiguous():
    pack = _pack()
    pack["exercises"][0].update({
        "kind": "guided_production",
        "skill": "writing",
        "policy": {
            "answer_kind": "text",
            "patterns": [{"segments": [["ich", "spreche"]], "slots": 2}],
        },
    })
    errors = validate_pack(pack)
    assert any("الگوی پاسخ نامعتبر" in error for error in errors)
