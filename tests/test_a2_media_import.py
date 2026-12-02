"""A2 media filename parsing and ref/destination conventions."""
import importlib.util
from pathlib import Path


def _load():
    path = Path(__file__).resolve().parent.parent / "scripts" / "import_starten_a2_media.py"
    spec = importlib.util.spec_from_file_location("import_starten_a2_media", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


media = _load()


def test_start_track_becomes_start_ref():
    info = media.parse(Path("Starten Wir A2 KB CD1 Track 02 Lektion 01 Starten wir 1.mp3"))
    assert info["ref"] == "starten-a2:KB:L01:START"
    assert info["dest"] == "starten_a2/kb/l01/02-starten-wir-1.mp3"


def test_combined_kb_task_keeps_numeric_suffix():
    info = media.parse(Path("Starten Wir A2 KB CD2 Track 40 Lektion 05 B4_5.mp3"))
    assert info["ref"] == "starten-a2:KB:L05:4_5"
    assert info["dest"] == "starten_a2/kb/l05/40-b4-5.mp3"


def test_ab_task_drops_part_letter_and_keeps_suffix():
    info = media.parse(Path("Starten Wir A2 AB CD1 Track 07 Lektion 03 A13a_13b.mp3"))
    assert info["ref"] == "starten-a2:AB:L03:13A_13B"
    assert info["dest"] == "starten_a2/ab/l03/07-a13a-13b.mp3"


def test_xtra_lesen_track():
    info = media.parse(Path("Starten Wir A2 KB CD3 Track 12 Lektion 10 XTRA Lesen 4_5_6.mp3"))
    assert info["ref"] == "starten-a2:KB:L10:XTRA_LESEN_4_5_6"


def test_unknown_names_are_ignored():
    assert media.parse(Path("random.mp3")) is None
