"""Validate the filled B1 vocabulary fragments and build data/startenB1Final.csv.

Reads build/b1/filled/*.csv (authoring output for lessons 1-12; lesson 1 may
be split into l01a/l01b) and enforces the A1/A2 CSV contract:

- required columns, level=B1, lesson_number 1-12, unique (lesson, german);
- nouns carry an emoji article (🔵 der / 🔴 die / 🟢 das) and a plural;
- Persian/English meanings and a German example are filled in;
- extras are marked «(واژهٔ اضافی)» in the Persian meaning;
- non-extra lemmas must not repeat A1/A2 CSV lemmas.

Run:
    .venv/Scripts/python.exe scripts/validate_b1_vocabulary.py
"""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

FILLED = Path("build/b1/filled")
OUT = Path("data/startenB1Final.csv")
A_CSVS = (Path("data/startenA1Final.csv"), Path("data/startenA2Final.csv"))
COLUMNS = [
    "book_name", "level", "lesson_number", "lesson_title", "article",
    "german", "word_type", "persian", "english", "plural", "verb_forms",
    "example_de", "example_fa", "collocation_de", "collocation_fa",
]
ALLOWED_TYPES = {
    "Noun", "Verb", "Adjective", "Adverb", "Phrase", "Number",
    "Preposition", "Interjection", "Pronoun", "Determiner", "Conjunction",
}
ARTICLES = {"🔵 der", "🔴 die", "🟢 das"}
EXTRA_MARK = "واژهٔ اضافی"
MAX_FIELD = 200


def norm(text: str) -> str:
    text = text.casefold().replace("ß", "ss")
    text = re.sub(r"^(der|die|das)\s+", "", text)
    return " ".join(re.sub(r"[^a-zäöüß ]", " ", text).split())


def a_lemmas() -> set[str]:
    used: set[str] = set()
    for path in A_CSVS:
        if not path.exists():
            continue
        with path.open(encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                used.add(norm(row["german"]))
    return used


def main() -> int:
    if OUT.exists():
        with OUT.open(encoding="utf-8-sig", newline="") as handle:
            existing = next(csv.reader(handle), [])
        if "example_en" in existing:
            print("فایل نهایی دارای ستون‌های انگلیسی است؛ اجرای دوبارهٔ این اسکریپت آن‌ها را پاک می‌کند.")
            return 1
    if not FILLED.exists():
        print(f"پوشهٔ ورودی نیست: {FILLED}")
        return 1
    used_a = a_lemmas()
    errors: list[str] = []
    warnings: list[str] = []
    rows: list[dict] = []
    seen: Counter = Counter()
    files = sorted(FILLED.glob("l*.csv"))
    if not files:
        print("هیچ فایل پر‌شده‌ای پیدا نشد.")
        return 1
    for path in files:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            missing = set(COLUMNS) - set(reader.fieldnames or [])
            if missing:
                errors.append(f"{path.name}: ستون‌های غایب {sorted(missing)}")
                continue
            for number, row in enumerate(reader, start=2):
                where = f"{path.name}:{number}"
                if row["level"] != "B1":
                    errors.append(f"{where}: level باید B1 باشد")
                try:
                    lesson = int(row["lesson_number"])
                except ValueError:
                    errors.append(f"{where}: lesson_number نامعتبر")
                    continue
                if not 1 <= lesson <= 12:
                    errors.append(f"{where}: lesson_number خارج از ۱..۱۲")
                for field in ("german", "persian", "english", "example_de", "example_fa"):
                    value = (row.get(field) or "").strip()
                    if not value:
                        errors.append(f"{where}: {field} خالی است ({row['german']})")
                    elif len(value) > MAX_FIELD:
                        errors.append(f"{where}: {field} بیش از {MAX_FIELD} نویسه")
                if row["word_type"] not in ALLOWED_TYPES:
                    errors.append(f"{where}: word_type ناشناخته {row['word_type']}")
                if row["word_type"] == "Noun":
                    if row["article"].strip() not in ARTICLES:
                        errors.append(f"{where}: حرف تعریف اسم درست نیست ({row['german']})")
                    if not row["plural"].strip():
                        warnings.append(f"{where}: جمعِ اسم خالی است ({row['german']})")
                key = (lesson, row["german"].strip())
                if seen[key]:
                    errors.append(f"{where}: تکرار ({lesson}, {row['german']})")
                seen[key] += 1
                extra = (row.get("extra") or "").strip() == "1"
                if extra and EXTRA_MARK not in row["persian"]:
                    row["persian"] = f"{row['persian'].strip()} (واژهٔ اضافی)"
                if not extra and EXTRA_MARK in row["persian"]:
                    errors.append(f"{where}: برچسب اضافی روی واژهٔ کتاب ({row['german']})")
                if not extra and norm(row["german"]) in used_a:
                    errors.append(f"{where}: واژهٔ A1/A2 تکرار شده ({row['german']})")
                rows.append({**row, "_lesson": lesson, "_extra": extra})
    if errors:
        for error in errors[:60]:
            print(f"✗ {error}")
        print(f"errors={len(errors)} warnings={len(warnings)}")
        return 1
    rows.sort(key=lambda row: (row["_lesson"], row["german"].casefold()))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        for row in rows:
            writer.writerow({column: row.get(column, "") for column in COLUMNS})
    per_lesson = Counter(row["_lesson"] for row in rows)
    extras = sum(1 for row in rows if row["_extra"])
    for warning in warnings[:30]:
        print(f"⚠ {warning}")
    print(f"rows={len(rows)} extras={extras} lessons={dict(sorted(per_lesson.items()))}")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
