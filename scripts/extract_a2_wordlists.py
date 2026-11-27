"""Extract, merge and validate the Starten wir! A2 Lernwortschatz pages.

The workbook's 12 word lists live on fixed PDF pages; pages 1-91 carry a text
layer, pages 92-200 are scans. This tool renders the scan pages to PNG for
visual transcription, dumps column-sorted text for cross-checking the text
pages, merges per-lesson CSV files, and validates the final word list.

Usage:
    python scripts/extract_a2_wordlists.py render --pdf <pdf> --out build/a2_wordlists
    python scripts/extract_a2_wordlists.py text   --pdf <pdf> --out build/a2_wordlists
    python scripts/extract_a2_wordlists.py build  --psv build/a2_wordlists/psv --csv data/startenA2Final.csv
    python scripts/extract_a2_wordlists.py crosscheck --csv data/startenA2Final.csv
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

PAGES: dict[int, list[int]] = {
    1: [15], 2: [32, 33], 3: [46], 4: [63, 64], 5: [77, 78],
    6: [95, 96], 7: [113, 114], 8: [127, 128], 9: [143, 144],
    10: [161, 162], 11: [179, 180], 12: [199, 200],
}
TEXT_PAGES = {15, 32, 33, 46, 63, 64, 77, 78}

TITLES = {
    1: "Deutsch global", 2: "Gut aussehen", 3: "Familie und Freunde",
    4: "Die Ferienwohnung", 5: "Guten Appetit", 6: "Trends & mehr",
    7: "Schule und Beruf", 8: "Glück und Gesundheit", 9: "Freie Zeit",
    10: "So macht es Spaß!", 11: "Welt im Wandel", 12: "Ab in den Urlaub",
}

COLUMNS = [
    "book_name", "level", "lesson_number", "lesson_title", "article",
    "german", "word_type", "persian", "english", "plural", "verb_forms",
    "example_de", "example_fa", "collocation_de", "collocation_fa",
]
WORD_TYPES = {
    "Noun", "Verb", "Adjective", "Adverb", "Phrase", "Number",
    "Preposition", "Interjection", "Pronoun", "Determiner", "Conjunction",
}
ARTICLES = {"", "🔵 der", "🔴 die", "🟢 das"}
PERSIAN_RE = re.compile(r"[\u0600-\u06FF]")


def _open(pdf: str):
    import pymupdf

    return pymupdf.open(pdf)


def render(pdf: str, out: str) -> None:
    import pymupdf

    doc = _open(pdf)
    root = Path(out) / "pages"
    root.mkdir(parents=True, exist_ok=True)
    matrix = pymupdf.Matrix(300 / 72, 300 / 72)
    for lesson, pages in PAGES.items():
        for number in pages:
            page = doc[number - 1]
            box = page.rect
            crops = {
                "full": None,
                "left": pymupdf.Rect(0, 0, box.width * 0.54, box.height),
                "right": pymupdf.Rect(box.width * 0.46, 0, box.width, box.height),
            }
            for name, clip in crops.items():
                pix = page.get_pixmap(matrix=matrix, clip=clip)
                path = root / f"L{lesson:02d}_p{number:03d}_{name}.png"
                pix.save(path)
    print(f"rendered {len(PAGES) * 0} lessons -> {root}")


def text(pdf: str, out: str) -> None:
    doc = _open(pdf)
    root = Path(out) / "text"
    root.mkdir(parents=True, exist_ok=True)
    for lesson, pages in PAGES.items():
        if not set(pages) & TEXT_PAGES:
            continue
        chunks: list[str] = []
        for number in pages:
            page = doc[number - 1]
            mid = page.rect.width / 2
            blocks = [b for b in page.get_text("blocks") if b[6] == 0]
            for column in (
                [b for b in blocks if (b[0] + b[2]) / 2 < mid],
                [b for b in blocks if (b[0] + b[2]) / 2 >= mid],
            ):
                for block in sorted(column, key=lambda b: b[1]):
                    value = " ".join(block[4].split())
                    if value:
                        chunks.append(value)
        path = root / f"L{lesson:02d}.txt"
        path.write_text("\n".join(chunks), encoding="utf-8")
        print(f"text L{lesson:02d} -> {path}")


PSV_FIELDS = [
    "article", "german", "word_type", "persian", "english", "plural",
    "verb_forms", "example_de", "example_fa", "collocation_de", "collocation_fa",
]


def build(psv_dir: str, csv_path: str) -> None:
    root = Path(psv_dir)
    files = sorted(root.glob("L*.psv"))
    if not files:
        raise SystemExit(f"no PSV files in {root}")
    rows: list[dict] = []
    for path in files:
        lesson = int(path.stem[1:3])
        lines = [
            line for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")
        ]
        for number, line in enumerate(lines, start=1):
            parts = [part.strip() for part in line.split("|")]
            if len(parts) < len(PSV_FIELDS):
                raise SystemExit(
                    f"{path} line {number}: expected {len(PSV_FIELDS)} fields, got {len(parts)}"
                )
            if len(parts) > len(PSV_FIELDS):
                # Verb forms use " | " themselves, so they may add extra pipes;
                # re-join the overflow into verb_forms (field index 6).
                extra = len(parts) - len(PSV_FIELDS)
                verb = " | ".join(parts[6 : 7 + extra])
                parts = parts[:6] + [verb] + parts[7 + extra:]
            rows.append(
                {
                    "book_name": "Starten Wir",
                    "level": "A2",
                    "lesson_number": lesson,
                    "lesson_title": TITLES[lesson],
                    **dict(zip(PSV_FIELDS, parts)),
                }
            )
    target = Path(csv_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"built {len(rows)} rows from {len(files)} lessons -> {target}")


def crosscheck(csv_path: str) -> int:
    path = Path(csv_path)
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != COLUMNS:
            print(f"ERROR: columns differ from expected: {reader.fieldnames}")
            return 1
        rows = list(reader)
    errors: list[str] = []
    warnings: list[str] = []
    seen: set[tuple[int, str]] = set()
    per_lesson: dict[int, int] = {}
    for index, row in enumerate(rows, start=2):
        row = {key: (value or "").strip() for key, value in row.items()}
        lesson = row["lesson_number"]
        if row["book_name"] != "Starten Wir":
            errors.append(f"row {index}: book_name={row['book_name']!r}")
        if row["level"] != "A2":
            errors.append(f"row {index}: level must be A2")
        try:
            number = int(lesson)
        except ValueError:
            errors.append(f"row {index}: lesson_number is not a number")
            continue
        if not 1 <= number <= 12:
            errors.append(f"row {index}: lesson_number out of range")
        if row["lesson_title"] != TITLES[number]:
            errors.append(f"row {index}: lesson_title does not match lesson {number}")
        if row["word_type"] not in WORD_TYPES:
            errors.append(f"row {index}: unknown word_type {row['word_type']!r}")
        if row["article"] not in ARTICLES:
            errors.append(f"row {index}: bad article marker {row['article']!r}")
        if row["word_type"] != "Noun" and row["article"]:
            errors.append(f"row {index}: article on non-noun")
        if row["word_type"] == "Noun" and not row["article"] and not row["plural"].startswith("die ") and row["plural"] != "-":
            errors.append(f"row {index}: noun without article or plural article")
        if row["plural"] and not row["plural"].startswith("die "):
            warnings.append(f"row {index}: plural without 'die ' prefix")
        if row["word_type"] == "Verb" and "|" not in row["verb_forms"]:
            warnings.append(f"row {index}: verb without präteritum|partizip forms")
        for field in ("german", "persian", "example_de", "example_fa"):
            if not row[field]:
                errors.append(f"row {index}: empty {field}")
        for field in ("persian", "example_fa", "collocation_fa"):
            if row[field] and not PERSIAN_RE.search(row[field]):
                errors.append(f"row {index}: {field} has no Persian text")
        key = (number, row["german"])
        if key in seen:
            errors.append(f"row {index}: duplicate german {row['german']!r} in lesson {number}")
        seen.add(key)
        per_lesson[number] = per_lesson.get(number, 0) + 1
    missing = sorted(set(TITLES) - set(per_lesson))
    if missing:
        errors.append(f"lessons without rows: {missing}")
    for message in warnings:
        print(f"WARN  {message}")
    for message in errors:
        print(f"ERROR {message}")
    print("rows per lesson:", dict(sorted(per_lesson.items())), "total:", len(rows))
    return 1 if errors else 0


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("render", "text"):
        command = sub.add_parser(name)
        command.add_argument("--pdf", required=True)
        command.add_argument("--out", required=True)
    command = sub.add_parser("build")
    command.add_argument("--psv", required=True)
    command.add_argument("--csv", required=True)
    command = sub.add_parser("crosscheck")
    command.add_argument("--csv", required=True)
    args = parser.parse_args()
    if args.command == "render":
        render(args.pdf, args.out)
    elif args.command == "text":
        text(args.pdf, args.out)
    elif args.command == "build":
        build(args.psv, args.csv)
    else:
        sys.exit(crosscheck(args.csv))


if __name__ == "__main__":
    main()
