"""Validate vocabulary CSVs for A1/A2/B1 after the language audit.

Usage:
  python scripts/validate_vocabulary_csv.py --level A1
  python scripts/validate_vocabulary_csv.py --all
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

FILES = {
    "A1": Path("data/startenA1Final.csv"),
    "A2": Path("data/startenA2Final.csv"),
    "B1": Path("data/startenB1Final.csv"),
}
EXPECTED = {"A1": 831, "A2": 1023, "B1": 1735}
REQUIRED = [
    "book_name", "level", "lesson_number", "lesson_title", "article", "german",
    "word_type", "persian", "english", "plural", "verb_forms", "example_de",
    "example_fa", "collocation_de", "collocation_fa",
]
NEW_COLUMNS = ["example_en", "collocation_en"]
MAX = ("german", "persian", "english", "plural", "verb_forms", "collocation_de", "collocation_fa", "collocation_en")
EXTRA_MARK = "(واژهٔ اضافی)"


def mixed_scripts(text: str) -> bool:
    return bool(re.search(r"[\u0600-\u06ff]", text)) and bool(re.search(r"[A-Za-zÄÖÜäöüß]", text))


def validate(level: str) -> list[str]:
    path = FILES[level]
    errors: list[str] = []
    if not path.exists():
        return [f"{path} missing"]
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames or []
        missing = [name for name in REQUIRED if name not in fields]
        if missing:
            return [f"{level}: missing columns {missing}"]
        rows = list(reader)
    if len(rows) != EXPECTED[level]:
        errors.append(f"{level}: expected {EXPECTED[level]} rows, got {len(rows)}")
    seen = Counter()
    for number, row in enumerate(rows, start=2):
        where = f"{level}:{number}"
        for name in ("german", "persian", "english", "example_de", "example_fa"):
            if not (row.get(name) or "").strip():
                errors.append(f"{where}: {name} empty")
        for name in MAX:
            value = row.get(name, "")
            if len(value) > 200:
                errors.append(f"{where}: {name} > 200")
        if mixed_scripts(row.get("german", "")) or mixed_scripts(row.get("english", "")):
            errors.append(f"{where}: mixed script in german/english")
        if re.search(r"[\u0600-\u06ff]", row.get("english", "")):
            errors.append(f"{where}: Persian letters inside english")
        if row.get("persian", "").strip().endswith(EXTRA_MARK) and level != "B1":
            errors.append(f"{where}: extra marker outside B1")
        key = (row.get("lesson_number"), (row.get("german") or "").strip().casefold())
        seen[key] += 1
        if row.get("collocation_de") and not row.get("collocation_en"):
            errors.append(f"{where}: collocation_en missing for {row.get('german')}")
        if not row.get("example_en"):
            errors.append(f"{where}: example_en missing for {row.get('german')}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--level", choices=("A1", "A2", "B1"))
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()
    levels = ["A1", "A2", "B1"] if args.all or not args.level else [args.level]
    errors: list[str] = []
    for level in levels:
        level_errors = validate(level)
        errors.extend(level_errors)
        print(f"{level}: {len(level_errors)} errors")
    for error in errors[:80]:
        print(f"✗ {error}")
    print(f"total errors={len(errors)}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
