"""Vocabulary bank import + page (Starten Wir A1 CSV)."""
import csv
from io import StringIO

import pytest
from django.core.management import call_command
from django.urls import reverse

from apps.content.models import Lexeme, Phrase, VocabularyBook, VocabularyEntry, WordForm

HEADER = [
    "book_name",
    "level",
    "lesson_number",
    "lesson_title",
    "article",
    "german",
    "word_type",
    "persian",
    "english",
    "plural",
    "verb_forms",
    "example_de",
    "example_fa",
    "collocation_de",
    "collocation_fa",
]

ROWS = [
    ["Starten Wir", "A1", 1, "Super!", "🔵 der", "Name", "Noun", "نام", "name", "die Namen", "", "Mein Name ist Amir.", "نام من امیر است.", "", ""],
    ["Starten Wir", "A1", 1, "Super!", "", "heißen", "Verb", "نام داشتن", "to be called", "", "hieß | geheißen", "Wie heißen Sie?", "نام شما چیست؟", "", ""],
    ["Starten Wir", "A1", 2, "Menschen", "", "sich vorstellen", "Phrase", "خود را معرفی کردن", "to introduce oneself", "", "", "Darf ich mich vorstellen?", "اجازه بده خودم را معرفی کنم.", "", ""],
    ["Starten Wir", "A1", 2, "Menschen", "🔵 der", "Name", "Noun", "نام", "name", "die Namen", "", "Mein Name ist Sara.", "نام من ساراست.", "", ""],
]


def _write_csv(tmp_path):
    path = tmp_path / "words.csv"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(HEADER)
        writer.writerows(ROWS)
    return path


@pytest.fixture
def imported_bank(db, tmp_path):
    call_command("import_vocabulary_csv", str(_write_csv(tmp_path)), stdout=StringIO())
    return VocabularyBook.objects.get(slug="starten-wir-a1")


def test_import_creates_chapters_entries_and_structured_content(imported_bank):
    assert imported_bank.chapters.count() == 2
    assert VocabularyEntry.objects.count() == 4
    assert VocabularyEntry.objects.filter(word_type="Phrase").count() == 1

    name = Lexeme.objects.get(base_form="Name")
    assert name.article == "der"
    assert name.plural_form == "die Namen"
    assert name.senses.get().meaning_fa == "نام"

    heissen = Lexeme.objects.get(base_form="heißen")
    assert WordForm.objects.filter(lexeme=heissen).count() == 2
    assert Phrase.objects.filter(surface="sich vorstellen").exists()

    # the same word in two chapters reuses one lexeme but keeps both entries
    assert VocabularyEntry.objects.filter(german="Name").count() == 2


def test_import_is_idempotent(db, tmp_path):
    path = str(_write_csv(tmp_path))
    call_command("import_vocabulary_csv", path, stdout=StringIO())
    call_command("import_vocabulary_csv", path, stdout=StringIO())
    assert VocabularyBook.objects.filter(slug="starten-wir-a1").count() == 1
    assert VocabularyEntry.objects.count() == 4
    assert Lexeme.objects.filter(base_form="Name").count() == 1


def test_vocabulary_page_lists_words_with_speak_buttons(client, user, imported_bank):
    client.force_login(user)
    response = client.get(reverse("content:vocabulary"))
    html = response.content.decode()
    assert response.status_code == 200
    assert "Name" in html and "نام" in html
    assert "Super!" in html
    assert 'data-speak="der Name"' in html
    assert "speak-btn" in html


def test_vocabulary_search_filters_by_any_language(client, user, imported_bank):
    client.force_login(user)
    response = client.get(reverse("content:vocabulary"), {"q": "introduce"})
    html = response.content.decode()
    assert "sich vorstellen" in html
    assert "heißen" not in html


def test_vocabulary_requires_login(client, imported_bank):
    response = client.get(reverse("content:vocabulary"))
    assert response.status_code == 302
    assert "/accounts/login/" in response.url


def test_vocabulary_page_never_shows_dev_commands(client, user, imported_bank):
    client.force_login(user)
    html = client.get(reverse("content:vocabulary")).content.decode()
    assert "manage.py" not in html


def test_vocabulary_empty_state_offers_a_next_step(client, user, db):
    client.force_login(user)
    html = client.get(reverse("content:vocabulary")).content.decode()
    assert "manage.py" not in html
    assert reverse("curriculum:courses") in html


def test_destructive_import_dry_run_changes_nothing(imported_bank, tmp_path):
    from apps.content.models import LessonVocabulary

    before = (Lexeme.objects.count(), VocabularyEntry.objects.count(), LessonVocabulary.objects.count())
    output = StringIO()
    call_command(
        "import_vocabulary_csv",
        str(_write_csv(tmp_path)),
        "--clear-curriculum-vocabulary",
        "--dry-run",
        stdout=output,
    )
    after = (Lexeme.objects.count(), VocabularyEntry.objects.count(), LessonVocabulary.objects.count())
    assert after == before
    assert "dry" in output.getvalue().lower()
