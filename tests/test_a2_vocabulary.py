"""A2 vocabulary bank import (level-scoped book)."""
import pytest
from django.core.management import call_command

from apps.content.models import VocabularyBook


@pytest.mark.django_db
def test_a2_csv_dry_run_creates_nothing():
    call_command("import_vocabulary_csv", "data/startenA2Final.csv", level="A2", dry_run=True, verbosity=0)
    assert not VocabularyBook.objects.filter(slug="starten-wir-a2").exists()


@pytest.mark.django_db
def test_a2_csv_import_builds_level_book():
    call_command("import_vocabulary_csv", "data/startenA2Final.csv", level="A2", verbosity=0)
    book = VocabularyBook.objects.get(slug="starten-wir-a2")
    assert book.level == "A2"
    assert book.chapters.count() == 12
    assert book.chapters.get(order=1).entries.count() == 68

    assert sum(chapter.entries.exclude(collocation_de="").count() for chapter in book.chapters.all()) == 67
