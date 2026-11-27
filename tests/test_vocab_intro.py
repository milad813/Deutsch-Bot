"""Vocabulary intro shows principal parts; the bank page is not 831 rows by default."""
import pytest
from django.core.management import call_command
from django.urls import reverse

from apps.learning import services

pytestmark = pytest.mark.django_db


def test_vocab_intro_includes_principal_parts(user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    intro = session.activities.filter(kind="vocab_intro", lexeme__base_form="heißen").first()
    assert intro is not None
    assert intro.payload["forms"], "verb forms must be visible behind «بیشتر»"


def test_vocab_intro_shows_bank_collocation(user, lesson, tmp_path):
    import csv
    from io import StringIO

    from apps.content.models import LessonVocabulary, Lexeme

    header = [
        "book_name", "level", "lesson_number", "lesson_title", "article", "german",
        "word_type", "persian", "english", "plural", "verb_forms", "example_de",
        "example_fa", "collocation_de", "collocation_fa",
    ]
    rows = [
        ["Starten Wir", "A1", 1, "Super!", "🔵 der", "Name", "Noun", "نام", "name", "die Namen", "", "", "", "mein Name ist", "نام من است"],
    ]
    path = tmp_path / "collocation.csv"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)
    call_command("import_vocabulary_csv", str(path), stdout=StringIO())
    lexeme = Lexeme.objects.get(base_form="Name")
    LessonVocabulary.objects.create(lesson=lesson, lexeme=lexeme, role="review", order=50)

    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    intro = session.activities.get(kind="vocab_intro", lexeme=lexeme)
    assert intro.payload["collocation_de"] == "mein Name ist"
    assert intro.payload["collocation_fa"] == "نام من است"


def test_vocabulary_bank_defaults_to_the_first_chapter(client, user, tmp_path):
    import csv
    from io import StringIO

    from apps.content.models import VocabularyBook

    header = [
        "book_name", "level", "lesson_number", "lesson_title", "article", "german",
        "word_type", "persian", "english", "plural", "verb_forms", "example_de",
        "example_fa", "collocation_de", "collocation_fa",
    ]
    rows = [
        ["Starten Wir", "A1", 1, "Super!", "🔵 der", "Name", "Noun", "نام", "name", "die Namen", "", "", "", "", ""],
        ["Starten Wir", "A1", 2, "Menschen", "🔵 der", "Bruder", "Noun", "برادر", "brother", "die Brüder", "", "", "", "", ""],
    ]
    path = tmp_path / "words.csv"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)
    call_command("import_vocabulary_csv", str(path), stdout=StringIO())
    assert VocabularyBook.objects.exists()

    client.force_login(user)
    html = client.get(reverse("content:vocabulary")).content.decode()
    assert "Name" in html
    assert "Bruder" not in html

    chapter_two = client.get(reverse("content:vocabulary"), {"chapter": 2}).content.decode()
    assert "Bruder" in chapter_two


def test_vocabulary_bank_paginates_large_views(client, user, tmp_path):
    from django.test import override_settings

    import csv
    from io import StringIO

    header = [
        "book_name", "level", "lesson_number", "lesson_title", "article", "german",
        "word_type", "persian", "english", "plural", "verb_forms", "example_de",
        "example_fa", "collocation_de", "collocation_fa",
    ]
    rows = [
        ["Starten Wir", "A1", 1, "Super!", "🔵 der", f"Wort{i}", "Noun", f"واژه{i}", "", "", "", "", "", "", ""]
        for i in range(1, 4)
    ]
    path = tmp_path / "words.csv"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)
    call_command("import_vocabulary_csv", str(path), stdout=StringIO())

    client.force_login(user)
    with override_settings(VOCAB_PAGE_SIZE=2):
        first = client.get(reverse("content:vocabulary"), {"chapter": "all"}).content.decode()
        second = client.get(reverse("content:vocabulary"), {"chapter": "all", "page": 2}).content.decode()

    assert "Wort1" in first and "Wort3" not in first
    assert "Wort3" in second and "Wort1" not in second
