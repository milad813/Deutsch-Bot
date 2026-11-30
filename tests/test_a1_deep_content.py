"""Deep content contract: rich teach cards and enough mobile practice."""
import csv
import json
from pathlib import Path

import pytest

from apps.curriculum.content.a1_self_study import build_self_study_pack
from apps.curriculum.content.tutorpack import load_pack

ROOT = Path("content_packs/starten_a1")
TRANSCRIPTS = ROOT / "self_study_transcripts.json"


@pytest.fixture(scope="module")
def deep_packs():
    if not TRANSCRIPTS.is_file():
        pytest.skip("private Starten Wir transcripts are unavailable")
    transcripts = json.loads(TRANSCRIPTS.read_text(encoding="utf-8"))
    with Path("data/startenA1Final.csv").open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    return [
        build_self_study_pack(
            load_pack(ROOT / f"lek{number:02d}" / "pack.json"),
            transcripts,
            [row for row in rows if int(row["lesson_number"]) == number],
        )
        for number in range(1, 13)
    ]


def test_every_lesson_has_deep_teach_cards(deep_packs):
    for pack in deep_packs:
        number = pack["lektion"]["number"]
        teaches = [
            beat for night in pack["nights"] for beat in night["beats"] if beat["type"] == "teach"
        ]
        goals = [beat for beat in teaches if (beat.get("payload") or {}).get("study_goal")]
        assert len(goals) == 4, f"L{number}: expected four goal cards"
        for beat in goals:
            payload = beat["payload"]
            assert len(payload.get("examples") or []) >= 6, f"L{number}: few examples"
            assert len(payload.get("sections") or []) >= 3, f"L{number}: few sections"
            assert len(payload.get("pitfalls") or []) >= 3, f"L{number}: few pitfalls"
            assert payload.get("table"), f"L{number}: missing table"
            teaching_text = (payload.get("body_fa") or "") + "".join(
                section.get("body_fa", "") for section in payload.get("sections") or []
            )
            assert len(teaching_text) >= 650, f"L{number}: thin teaching text"
        summary = next(beat for beat in teaches if not (beat.get("payload") or {}).get("study_goal"))
        assert summary["payload"].get("table")
        assert len(summary["payload"].get("examples") or []) >= 4


def test_every_lesson_has_enough_active_practice(deep_packs):
    for pack in deep_packs:
        number = pack["lektion"]["number"]
        by_key = {item["key"]: item for item in pack["exercises"]}
        for night in pack["nights"]:
            assert 40 <= night["estimated_minutes"] <= 60, f"L{number}: night minutes"
            active = [beat.get("exercise_key") for beat in night["beats"] if beat.get("exercise_key")]
            assert len(active) >= 10, f"L{number} night {night['number']}: few items"
        active_items = [
            by_key[beat["exercise_key"]]
            for night in pack["nights"]
            for beat in night["beats"]
            if beat.get("exercise_key") in by_key
        ]
        touch = sum(item["policy"]["answer_kind"] in {"option", "token_order"} for item in active_items)
        assert touch / len(active_items) >= 0.8, f"L{number}: touch ratio {touch}/{len(active_items)}"


def test_every_lesson_has_listening_and_extra_reading(deep_packs):
    for pack in deep_packs:
        number = pack["lektion"]["number"]
        listening = [
            item
            for item in pack["exercises"]
            if item["skill"] == "listening" and item["key"].startswith(f"a1-mobile-{number:02d}-")
        ]
        assert len(listening) >= 4, f"L{number}: missing TTS listening"
        reading = [
            item
            for item in pack["exercises"]
            if item["skill"] == "reading" and item["key"].startswith(f"a1-mobile-{number:02d}-xtra-")
        ]
        assert len(reading) == 2, f"L{number}: missing extra reading pair"
        reviews = [
            item
            for item in pack["exercises"]
            if item["key"].startswith(f"a1-mobile-{number:02d}-review-")
        ]
        assert len(reviews) >= 6, f"L{number}: missing review items"
