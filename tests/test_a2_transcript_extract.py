"""A2 transcript splitting rules (no PDF needed)."""
import importlib.util
from pathlib import Path


def _load():
    path = Path(__file__).resolve().parent.parent / "scripts" / "extract_starten_a2_transcripts.py"
    spec = importlib.util.spec_from_file_location("extract_starten_a2_transcripts", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


extract = _load()


def test_clean_lines_drops_footers_and_page_numbers():
    raw = "\n".join([
        "Transkriptionen Kursbuch", "Lektion 1", "7", "Aufgabe 2", "Hallo",
        "Starten wir! A2, Transkriptionen Kursbuch | ISBN 978-x", "Germanbase",
    ])
    assert extract.clean_lines(raw) == ["Lektion 1", "Aufgabe 2", "Hallo"]


def test_kb_split_including_combined_and_start():
    lines = ["Lektion 1", "Aufgabe 2", "Hallo", "Aufgabe 4 und 5", "Welt",
             "Starten wir! Aufgabe 2", "Servus"]
    data = extract.split_transcripts("KB", lines)
    assert data[(1, "2")] == "Hallo"
    assert data[(1, "4_5")] == "Welt"
    assert data[(1, "START")] == "Servus"


def test_ab_split_joins_numbers():
    lines = ["Lektion 3", "Übung 13a und 13b", "Text"]
    data = extract.split_transcripts("AB", lines)
    assert data[(3, "13A_13B")] == "Text"
