"""Order the Goethe B1 Wortliste by its first appearance in Starten wir B1.

Kursbuch and Arbeitsbuch pages are read per lesson, tokenized with a small
OCR-tolerant normalizer, and each Wortliste headword is assigned to the first
lesson (and position) where it occurs. Words already used in the A1/A2 CSV
word lists are skipped; headwords that never occur in the B1 books are
collected as the "extra words" pool for editorial placement.

Outputs (gitignored build folder):
    build/b1/vocab_plan.json   entries with lesson/order or bucket=extra
    build/b1/csv_skeleton.csv  authoring skeleton in the A1/A2 CSV schema
    build/b1/extras.json       extra-word pool for placement

Run:
    .venv/Scripts/python.exe scripts/build_b1_vocabulary.py
"""
import argparse
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

SOURCE = Path(r"D:\Deutsch\Starten wir\B1\Bücher")
WORTLISTE = Path("build/b1/wortliste.json")
A_CSVS = (Path("data/startenA1Final.csv"), Path("data/startenA2Final.csv"))
OUT_DIR = Path("build/b1")

LESSON_TITLES = {
    1: "Fremde Sprachen", 2: "Paare, Serien & mehr", 3: "Auch anders schön",
    4: "Wetter, Sport und Extreme", 5: "Leben und Arbeiten", 6: "Urban und grün",
    7: "Stark im Leben", 8: "Chancen und Gefahren", 9: "Ich bin dann mal weg!",
    10: "Kommunikation und Medien", 11: "Dabei sein", 12: "Beste Freunde",
}
COLUMNS = [
    "book_name", "level", "lesson_number", "lesson_title", "article",
    "german", "word_type", "persian", "english", "plural", "verb_forms",
    "example_de", "example_fa", "collocation_de", "collocation_fa",
]
# Printed page starts: Kursbuch L1 S.9 (PDF = printed - 3), 12 pages per
# lesson; Arbeitsbuch L1 S.5 (PDF = printed - 2), 16 pages per lesson.
KB_FIRST_PRINTED, KB_SPAN = 9, 12
AB_FIRST_PRINTED, AB_SPAN = 5, 16
KB_OFFSET, AB_OFFSET = -3, -2

TOKEN_RE = re.compile(r"[a-zäöüß]{2,}")
OCR_FIXES = str.maketrans({"ê": "ö", "ë": "ö", "ô": "ö", "î": "i", "û": "ü", "ä": "ä"})


def book_text(pdf: Path, first_pdf_page: int, pages: int) -> str:
    result = subprocess.run(
        ["pdftotext", "-enc", "UTF-8", "-f", str(first_pdf_page), "-l", str(first_pdf_page + pages - 1), str(pdf), "-"],
        capture_output=True, check=True,
    )
    return result.stdout.decode("utf-8", errors="replace")


def norm(text: str) -> str:
    text = fold(text)
    text = re.sub(r"^(der|die|das)\s+", "", text)
    return " ".join(re.sub(r"[^a-z ]", " ", text).split())


def tokens(text: str) -> list[str]:
    lowered = fold(text.translate(OCR_FIXES))
    return TOKEN_RE.findall(lowered)


def fold(text: str) -> str:
    text = text.casefold().replace("ß", "ss")
    for source, target in (("ä", "a"), ("ö", "o"), ("ü", "u")):
        text = text.replace(source, target)
    return text


def a_used_lemmas() -> set[str]:
    used: set[str] = set()
    for path in A_CSVS:
        if not path.exists():
            continue
        with path.open(encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                used.add(norm(row["german"]))
    return used


def verb_tokens(forms: str) -> list[str]:
    parts = []
    for chunk in forms.split(","):
        for word in TOKEN_RE.findall(fold(chunk)):
            if word not in {"hat", "ist", "sich"} and len(word) >= 4:
                parts.append(word)
    return parts


def match_tokens(entry: dict) -> list[str]:
    lemma = norm(entry["german"])
    words = [lemma]
    if entry["kind"] == "Verb":
        words.extend(verb_tokens(entry.get("verb_forms", "")))
        if lemma.endswith(("en", "n", "ern", "eln")):
            stem = lemma[:-2] if lemma.endswith("en") else lemma[:-1]
            if len(stem) >= 4:
                words.append(stem)
    elif entry["kind"] == "Adjective":
        for suffix in ("e", "en", "er", "em", "es", "ste", "sten"):
            if lemma.endswith(suffix) and len(lemma) - len(suffix) >= 4:
                words.append(lemma[: -len(suffix)])
    return list(dict.fromkeys(word for word in words if word))


def find(token_list: list[str], entry: dict) -> tuple[int, int] | None:
    """Return (position, count) of the lemma's first occurrence, if any."""
    candidates = match_tokens(entry)
    lemma = candidates[0]
    kind = entry["kind"]
    for index, token in enumerate(token_list):
        for candidate in candidates:
            if token == candidate:
                return index, 1
            if kind == "Noun" and len(candidate) >= 4 and (
                token.startswith(candidate) or token.endswith(candidate)
            ):
                return index, 1
            if kind == "Verb" and len(candidate) >= 4 and token.startswith(candidate):
                return index, 1
            if kind == "Adjective" and len(candidate) >= 4 and token.startswith(candidate):
                return index, 1
    return None


EXTRAS_THEME = {
    1: ("sprache", "lernen", "wort", "kurs", "prüfung", "kenntnis", "übersetzen", "dolmetsch"),
    2: ("serie", "fernseh", "film", "paar", "streit", "plan", "zukunft", "programm"),
    3: ("schön", "mode", "kleid", "frisur", "aussehen", "stil", "foto"),
    4: ("wetter", "sport", "unfall", "regen", "schnee", "extrem", "berg", "musik"),
    5: ("arbeit", "beruf", "job", "bewerbung", "firma", "kolleg", "praktikum", "studium"),
    6: ("wohn", "haus", "zimmer", "möbel", "miete", "haushalt", "stadt", "grün"),
    7: ("umwelt", "sozial", "held", "hilfe", "spenden", "sucht", "obdachlos", "nachhaltig"),
    8: ("technik", "gefahr", "chance", "gerät", "drohne", "netz", "medien", "sicher"),
    9: ("reise", "urlaub", "hotel", "auto", "tourismus", "weg", "panne", "flug"),
    10: ("computer", "internet", "app", "onlin", "smartphone", "video", "kommunikation", "radio"),
    11: ("verein", "buch", "leser", "autor", "bibliothek", "literatur", "workshop", "mitglied"),
    12: ("freund", "schule", "erinnerung", "abschied", "brief", "kontakt", "veranstaltung", "party"),
}


def assign_extras(extras: list[dict], book_counts: dict[int, int]) -> dict[int, list[dict]]:
    placed: dict[int, list[dict]] = {number: [] for number in range(1, 13)}
    rest = []
    for entry in extras:
        lemma = fold(entry["german"])
        for number, needles in EXTRAS_THEME.items():
            if any(needle in lemma for needle in needles):
                placed[number].append(entry)
                break
        else:
            rest.append(entry)
    totals = {number: book_counts.get(number, 0) + len(rows) for number, rows in placed.items()}
    for entry in rest:
        number = min(totals, key=lambda candidate: (totals[candidate], candidate))
        placed[number].append(entry)
        totals[number] += 1
    for rows in placed.values():
        rows.sort(key=lambda row: row["german"].casefold())
    return placed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default=str(SOURCE))
    parser.add_argument("--wortliste", default=str(WORTLISTE))
    parser.add_argument("--out-dir", default=str(OUT_DIR))
    options = vars(parser.parse_args())

    source = Path(options["source"])
    out_dir = Path(options["out_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)

    kb_pdf = source / "Kursbuch" / "Starten-wir-B1-Kursbuch-GBL.pdf"
    ab_pdf = source / "Arbeitsbuch" / "Starten-wir-B1-Arbeitsbuch-GBL.pdf"

    lesson_tokens: dict[int, list[str]] = {}
    for number in range(1, 13):
        kb_start = KB_FIRST_PRINTED + KB_SPAN * (number - 1) + KB_OFFSET
        ab_start = AB_FIRST_PRINTED + AB_SPAN * (number - 1) + AB_OFFSET
        kb_pages = KB_SPAN + (4 if number == 12 else 0)  # tail pages carry L12 Xtra
        text = book_text(kb_pdf, kb_start, kb_pages) + "\n" + book_text(ab_pdf, ab_start, AB_SPAN)
        lesson_tokens[number] = tokens(text)

    entries = json.loads(Path(options["wortliste"]).read_text(encoding="utf-8"))
    used = a_used_lemmas()
    seen: set[tuple[str, str]] = set()
    plan: list[dict] = []
    skipped: list[dict] = []
    extras: list[dict] = []
    stats = {"book": 0, "extra": 0, "used_a": 0, "dup": 0}

    for entry in entries:
        key = (entry["kind"], norm(entry["german"]))
        if key in seen:
            stats["dup"] += 1
            continue
        seen.add(key)
        if key[1] in used:
            stats["used_a"] += 1
            skipped.append({"german": entry["german"], "kind": entry["kind"]})
            continue
        for number in range(1, 13):
            hit = find(lesson_tokens[number], entry)
            if hit:
                plan.append({**entry, "bucket": "book", "lesson": number, "position": hit[0]})
                stats["book"] += 1
                break
        else:
            extras.append({**entry, "bucket": "extra"})
            stats["extra"] += 1

    plan.sort(key=lambda row: (row["lesson"], row["position"], row["german"].casefold()))
    extras.sort(key=lambda row: row["german"].casefold())

    (out_dir / "vocab_plan.json").write_text(
        json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (out_dir / "extras.json").write_text(
        json.dumps(extras, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (out_dir / "skipped_a.csv").write_text(
        "\n".join(f"{row['kind']}\t{row['german']}" for row in skipped), encoding="utf-8"
    )

    with (out_dir / "csv_skeleton.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        for row in plan:
            writer.writerow({
                "book_name": "Starten Wir",
                "level": "B1",
                "lesson_number": row["lesson"],
                "lesson_title": LESSON_TITLES[row["lesson"]],
                "article": row.get("article", ""),
                "german": row["german"],
                "word_type": row["kind"],
                "plural": row.get("plural", ""),
                "verb_forms": row.get("verb_forms", ""),
                "example_de": " ".join(row.get("examples") or []),
            })

    per_lesson: dict[int, int] = {}
    for row in plan:
        per_lesson[row["lesson"]] = per_lesson.get(row["lesson"], 0) + 1

    placed_extras = assign_extras(extras, per_lesson)
    (out_dir / "assigned_extras.json").write_text(
        json.dumps({str(number): rows for number, rows in placed_extras.items()}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    authoring_dir = out_dir / "authoring"
    authoring_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "filled").mkdir(parents=True, exist_ok=True)

    def write_rows(path: Path, rows: list[dict]) -> None:
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=[*COLUMNS, "extra"])
            writer.writeheader()
            for row in rows:
                writer.writerow({
                    "book_name": "Starten Wir",
                    "level": "B1",
                    "lesson_number": row.get("lesson", row.get("lesson_number")),
                    "lesson_title": LESSON_TITLES[row.get("lesson", row.get("lesson_number"))],
                    "article": row.get("article", ""),
                    "german": row["german"],
                    "word_type": row["kind"],
                    "plural": row.get("plural", ""),
                    "verb_forms": row.get("verb_forms", ""),
                    "example_de": " ".join(row.get("examples") or []),
                    "extra": row["extra"],
                })

    for number in range(1, 13):
        rows = [{**row, "extra": ""} for row in plan if row["lesson"] == number]
        rows += [{**row, "lesson": number, "extra": "1"} for row in placed_extras[number]]
        if number == 1 and len(rows) > 200:
            half = (len(rows) + 1) // 2
            write_rows(authoring_dir / "l01a.csv", rows[:half])
            write_rows(authoring_dir / "l01b.csv", rows[half:])
        else:
            write_rows(authoring_dir / f"l{number:02d}.csv", rows)

    print(f"stats={stats}")
    print("book per lesson:", dict(sorted(per_lesson.items())))
    print("extras per lesson:", {number: len(rows) for number, rows in placed_extras.items()})
    print(f"authoring files: {authoring_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
