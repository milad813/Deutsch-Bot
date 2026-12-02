"""A2 L1 pack contract — runs once the private pack is generated."""
import json
from pathlib import Path

import pytest

PACK_V2 = Path("content_packs/starten_a2/lek01/pack_v2.json")
PACK_V1 = Path("content_packs/starten_a2/lek01/pack.json")
PACK_L12 = Path("content_packs/starten_a2/lek12/pack_v2.json")

pytestmark = pytest.mark.skipif(
    not PACK_V2.exists(), reason="A2 L1 pack_v2 not built yet"
)


def test_pack_v2_valid_for_a2_course():
    from apps.curriculum.content.a2_self_study import self_study_gaps
    from apps.curriculum.content.tutorpack import validate_pack

    pack = json.loads(PACK_V2.read_text(encoding="utf-8"))
    assert validate_pack(pack, course_slug="starten-wir-a2") == []
    assert self_study_gaps(pack) == []
    assert pack["course"]["slug"] == "starten-wir-a2"
    assert pack["lektion"]["number"] == 1
    assert pack["learning_schema_version"] == 2
    assert len(pack["nights"]) == 5


def test_pack_media_refs_have_files_and_transcripts():
    pack = json.loads(PACK_V2.read_text(encoding="utf-8"))
    transcripts = json.loads(
        (PACK_V2.parent.parent / "self_study_transcripts.json").read_text(encoding="utf-8")
    )
    audio = [item for item in pack.get("media") or [] if item["kind"] == "audio"]
    assert audio
    for item in audio:
        assert (Path("media") / item["file"]).exists(), item["file"]
        assert item["source_ref"] in transcripts
        assert item.get("transcript_source") == "book"


@pytest.mark.skipif(not PACK_L12.exists(), reason="A2 L12 pack_v2 not built yet")
def test_l12_exam_items_match_pack_assessment_exercises():
    from apps.curriculum.content.a2_mobile import final_assessment_items

    pack = json.loads(PACK_L12.read_text(encoding="utf-8"))
    by_key = {item["key"]: item for item in pack["exercises"]}
    items = final_assessment_items()
    assert len(items) == 12
    for item in items:
        assert item["key"] in by_key, item["key"]
        exercise = by_key[item["key"]]
        assert exercise.get("stage") == "assessment"
        sections = ("media_ref", "text_de", "free_text")
        assert any(key in (exercise.get("prompt") or {}) or key in (exercise.get("policy") or {}) for key in sections)
