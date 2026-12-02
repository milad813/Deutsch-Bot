"""B1 vocabulary bank: Goethe Wortliste ordered by the B1 books."""
import csv
import re

import pytest
from django.core.management import call_command

from apps.content.models import VocabularyBook

CSV_PATH = "data/startenB1Final.csv"


def _rows():
    with open(CSV_PATH, encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _norm(text):
    text = text.casefold().replace("ß", "ss")
    text = re.sub(r"^(der|die|das)\s+", "", text)
    return " ".join(re.sub(r"[^a-zäöüß ]", " ", text).split())


@pytest.mark.django_db
def test_b1_csv_dry_run_creates_nothing():
    call_command("import_vocabulary_csv", CSV_PATH, level="B1", dry_run=True, verbosity=0)
    assert not VocabularyBook.objects.filter(slug="starten-wir-b1").exists()


@pytest.mark.django_db
def test_b1_csv_import_builds_level_book():
    call_command("import_vocabulary_csv", CSV_PATH, level="B1", verbosity=0)
    book = VocabularyBook.objects.get(slug="starten-wir-b1")
    assert book.level == "B1"
    assert book.chapters.count() == 12
    assert all(chapter.entries.exists() for chapter in book.chapters.all())


def test_b1_csv_contract():
    rows = _rows()
    assert len(rows) > 1000
    assert {row["level"] for row in rows} == {"B1"}
    lessons = {int(row["lesson_number"]) for row in rows}
    assert lessons == set(range(1, 13))
    used = set()
    for name in ("data/startenA1Final.csv", "data/startenA2Final.csv"):
        with open(name, encoding="utf-8-sig", newline="") as handle:
            used |= {_norm(row["german"]) for row in csv.DictReader(handle)}
    extras = [row for row in rows if "واژهٔ اضافی" in row["persian"]]
    assert extras, "برچسب واژه‌های اضافی پیدا نشد"
    for row in rows:
        if "واژهٔ اضافی" in row["persian"]:
            continue
        assert _norm(row["german"]) not in used, row["german"]
        assert row["persian"].strip()
        assert row["english"].strip()
        assert row["example_de"].strip()
        assert row["example_fa"].strip()
