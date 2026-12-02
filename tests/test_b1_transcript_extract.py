"""B1 transcript splitting rules (no PDF needed)."""
import importlib.util
from pathlib import Path


def _load():
    path = Path(__file__).resolve().parent.parent / "scripts" / "extract_starten_b1_transcripts.py"
    spec = importlib.util.spec_from_file_location("extract_starten_b1_transcripts", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


extract = _load()


def test_clean_lines_drops_footers_and_page_numbers():
    raw = "\n".join([
        "Transkriptionen Kursbuch", "Lektion 1", "7", "Aufgabe 2", "Hallo",
        "Starten wir! B, Transkriptionen Kursbuch | ISBN 978-x", "Germanbase",
    ])
    assert extract.clean_lines(raw) == ["Lektion 1", "Aufgabe 2", "Hallo"]


def test_ab_code_groups_shared_numbers():
    assert extract.ab_code("10a und 10c") == "10A_C"
    assert extract.ab_code("9 und 10") == "9_10"
    assert extract.ab_code("13c und 13d") == "13C_D"
    assert extract.ab_code("6a") == "6A"


def test_kb_blocks_split_including_comma_start():
    lines = ["Lektion 1", "Starten wir, Aufgabe 1 und 2", "Hallo",
             "Aufgabe 4", "Welt", "Xtra-Prüfung Hören, Aufgabe 2", "Radio"]
    data = extract.kb_blocks(lines)
    assert data[1][0] == (("1", "2"), "Hallo")
    assert data[1][1] == (("4",), "Welt")
    assert data[1][2] == (("2",), "Radio")


def test_ab_blocks_key_by_uebung_code():
    lines = ["Lektion 3", "Übung 13c und 13d", "Text", "Übung 6a", "Hallo"]
    data = extract.ab_blocks(lines)
    assert data[3]["13C_D"] == "Text"
    assert data[3]["6A"] == "Hallo"
