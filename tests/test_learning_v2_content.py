"""v2 content contract: tables, listening, teach-before-practice, full CSV list."""
import csv
import json
from pathlib import Path

import pytest

from apps.curriculum.content.tutorpack import validate_pack

PACK_DIR = Path("content_packs/starten_a1")
PACKS = sorted(PACK_DIR.glob("lek*/pack.json"))
CSV_PATH = Path("data/startenA1Final.csv")


@pytest.mark.skipif(not PACKS, reason="private content packs are not present")
@pytest.mark.parametrize("path", PACKS, ids=[p.parent.name for p in PACKS])
def test_private_pack_is_v2_valid(path):
    pack = json.loads(path.read_text(encoding="utf-8"))
    assert validate_pack(pack) == []
    teach = [beat for night in pack["nights"] for beat in night["beats"] if beat["type"] == "teach"]
    assert all((beat.get("payload") or {}).get("table") for beat in teach)
    for night in pack["nights"]:
        listening = [
            pack_exercise
            for pack_exercise in pack["exercises"]
            if pack_exercise.get("kind") == "listening_choice"
            and any(
                beat.get("exercise_key") == pack_exercise.get("key")
                for beat in night["beats"]
            )
        ]
        assert listening, f"night {night['number']} has no listening item"
    if any(night["number"] == 5 for night in pack["nights"]):
        night_five = next(night for night in pack["nights"] if night["number"] == 5)
        assert not any(beat.get("introduces") for beat in night_five["beats"] if beat["type"] == "teach")


@pytest.mark.skipif(not CSV_PATH.exists(), reason="private CSV is not present")
def test_csv_covers_all_831_words():
    with CSV_PATH.open(encoding="utf-8-sig", newline="") as handle:
        rows = [row for row in csv.DictReader(handle) if (row.get("german") or "").strip()]
    assert len(rows) == 831
    assert {int(row["lesson_number"]) for row in rows} == set(range(1, 13))
    assert all(row["persian"].strip() for row in rows)


def _teach_payload(pack, night_number):
    for night in pack["nights"]:
        if night["number"] == night_number:
            for beat in night["beats"]:
                if beat["type"] == "teach":
                    return beat["payload"]
    raise AssertionError(f"teach card missing for night {night_number}")


@pytest.mark.skipif(not PACKS, reason="private content packs are not present")
def test_repaired_teach_tables_match_the_lesson_body():
    expected = {
        4: (4, ["den Tarif", "die Maus", "das Handy"]),
        5: (1, ["in den Park", "in die Stadt", "ins Kino"]),
        11: (3, ["darf", "muss", "dürfen", "müssen"]),
        12: (2, ["vor dem Frühstück", "nach der Arbeit"]),
    }
    for lesson_number, (night_number, markers) in expected.items():
        path = PACK_DIR / f"lek{lesson_number:02d}" / "pack.json"
        pack = json.loads(path.read_text(encoding="utf-8"))
        table = _teach_payload(pack, night_number)["table"]
        serialized = json.dumps(table, ensure_ascii=False)
        for marker in markers:
            assert marker in serialized, (lesson_number, marker)
        if lesson_number == 4:
            assert "aufstehen" not in serialized
        if lesson_number == 12:
            assert "hatte" not in serialized
