"""B1 media filename parsing and ref/destination conventions."""
import importlib.util
from pathlib import Path


def _load():
    path = Path(__file__).resolve().parent.parent / "scripts" / "import_starten_b1_media.py"
    spec = importlib.util.spec_from_file_location("import_starten_b1_media", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


media = _load()


def test_kb_track_keeps_section_code():
    info = media.parse(Path("1_01_Starten wir!_B1_L1_A_2_3.mp3"), "KB")
    assert info["ref"] == "starten-b1:KB:L01:A_2_3"
    assert info["dest"] == "starten_b1/kb/l01/1_01-a-2-3.mp3"


def test_kb_without_section_letter():
    info = media.parse(Path("1_02_Starten wir!_B1_L1_2a.mp3"), "KB")
    assert info["ref"] == "starten-b1:KB:L01:2A"


def test_kb_xtra_track():
    info = media.parse(Path("3_22_Starten wir!_B1_L12_Xtra_Pruefung_Hoeren_1.mp3"), "KB")
    assert info["ref"] == "starten-b1:KB:L12:XTRA_PRUEFUNG_HOEREN_1"


def test_ab_code_drops_section_and_keeps_letters():
    info = media.parse(Path("05_Starten wir_B1_L1_D_10a_c.mp3"), "AB")
    assert info["ref"] == "starten-b1:AB:L01:10A_C"
    assert info["dest"] == "starten_b1/ab/l01/05-d-10a-c.mp3"


def test_ab_lesson_token_typo_is_tolerated():
    info = media.parse(Path("04_Starten wir_B1_1_C_6b.mp3"), "AB")
    assert info["ref"] == "starten-b1:AB:L01:6B"


def test_unknown_names_are_ignored():
    assert media.parse(Path("random.mp3"), "KB") is None
