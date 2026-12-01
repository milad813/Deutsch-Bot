"""English fields across import, word cards, bank, and review details."""
import csv
from io import StringIO

import pytest
from django.core.management import call_command
from django.urls import reverse
from django.utils import timezone

from apps.content.models import Example, Sense, VocabularyBook, VocabularyEntry
from apps.learning import a1_course
from apps.reviews import services as review_services
from apps.reviews.models import ReviewCard

HEADER = [
    "book_name", "level", "lesson_number", "lesson_title", "article", "german",
    "word_type", "persian", "english", "plural", "verb_forms", "example_de",
    "example_fa", "collocation_de", "collocation_fa", "example_en", "collocation_en",
]
ROW = [
    "Starten Wir", "A1", 1, "Super!", "🔵 der", "Name", "Noun", "نام", "name",
    "die Namen", "", "Mein Name ist Amir.", "نام من امیر است.",
    "der Vor- und Nachname", "نام و نام خانوادگی",
    "My name is Amir.", "first and last name",
]
PHRASE = [
    "Starten Wir", "A1", 1, "Super!", "", "Guten Tag", "Phrase", "سلام", "good afternoon",
    "", "", "Guten Tag, Frau Müller.", "سلام خانم مولر.", "", "", "Good afternoon, Mrs Müller.", "",
]


@pytest.fixture
def imported(tmp_path):
    path = tmp_path / "english.csv"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(HEADER)
        writer.writerows([ROW, PHRASE])
    call_command("import_vocabulary_csv", str(path), stdout=StringIO())
    return VocabularyBook.objects.get(slug="starten-wir-a1")


@pytest.mark.django_db
def test_import_stores_all_english_fields(imported):
    entry = VocabularyEntry.objects.get(german="Name")
    assert entry.meaning_en == "name"
    assert entry.example_en == "My name is Amir."
    assert entry.collocation_en == "first and last name"

    sense = Sense.objects.get(lexeme__base_form="Name")
    assert sense.meaning_en == "name"
    example = Example.objects.get(sense=sense)
    assert example.text_en == "My name is Amir."

    phrase = VocabularyEntry.objects.get(german="Guten Tag")
    assert phrase.meaning_en == "good afternoon"
    assert phrase.phrase.meaning_en == "good afternoon"


@pytest.mark.django_db
def test_word_card_carries_english(imported):
    entry = VocabularyEntry.objects.get(german="Name")
    card = a1_course._word_card(entry, [entry])
    assert card["title_en"] == "name"
    assert card["example_en"] == "My name is Amir."
    assert card["collocation_en"] == "first and last name"


@pytest.mark.django_db
def test_bank_page_shows_english_example_and_searchable(client, user, imported):
    client.force_login(user)
    response = client.get(reverse("content:vocabulary"), {"book": "starten-wir-a1", "q": "first and last"})
    assert response.status_code == 200
    content = response.content.decode()
    assert "My name is Amir." in content
    assert "first and last name" in content


@pytest.mark.django_db
def test_review_detail_carries_english(imported, user):
    entry = VocabularyEntry.objects.get(german="Name")
    card = ReviewCard.objects.create(
        user=user,
        target_type="sense",
        target_id=entry.sense_id,
        direction="recognition",
        due_at=timezone.now(),
        state="review",
    )
    detail = review_services.review_target_detail(card)
    assert detail["meaning_en"] == "name"
    assert detail["example_en"] == "My name is Amir."
