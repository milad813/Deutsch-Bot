"""Link the Starten Wir vocabulary bank to lessons and into review cards."""
import csv
from io import StringIO

import pytest
from django.core.management import call_command

from apps.content.models import LessonVocabulary, VocabularyChapter
from apps.curriculum.content.a1.l03_meine_familie import SPEC as L03
from apps.curriculum.content.a1.l11_gesundheit import SPEC as L11
from apps.curriculum.content.builder import build_lesson
from apps.reviews import services as review_services
from apps.reviews.models import ReviewCard

HEADER = [
    "book_name", "level", "lesson_number", "lesson_title", "article", "german",
    "word_type", "persian", "english", "plural", "verb_forms", "example_de",
    "example_fa", "collocation_de", "collocation_fa",
]

ROWS = [
    ["Starten Wir", "A1", 2, "Menschen", "🔵 der", "Bruder", "Noun", "برادر", "brother", "die Brüder", "", "Mein Bruder ist Lehrer.", "برادرم معلم است.", "", ""],
    ["Starten Wir", "A1", 2, "Menschen", "🔵 die", "Schwester", "Noun", "خواهر", "sister", "die Schwestern", "", "Meine Schwester ist Ärztin.", "خواهرم پزشک است.", "", ""],
    ["Starten Wir", "A1", 11, "Bist du fit?", "🔵 der", "Arzt", "Noun", "پزشک", "doctor", "die Ärzte", "", "Ich gehe zum Arzt.", "به پزشک می‌روم.", "", ""],
]


def _write_csv(tmp_path):
    path = tmp_path / "words.csv"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(HEADER)
        writer.writerows(ROWS)
    return path


@pytest.mark.django_db
def test_sync_links_chapters_to_lessons_and_review_words(tmp_path):
    call_command("import_vocabulary_csv", str(_write_csv(tmp_path)), stdout=StringIO())
    build_lesson(L03, source_prefix="seed:a1:v1:meine-familie")
    build_lesson(L11, source_prefix="seed:a1:v1:gesundheit-basics")

    call_command("sync_vocabulary_lessons", stdout=StringIO())

    family = VocabularyChapter.objects.get(book__slug="starten-wir-a1", order=2)
    assert family.lesson is not None and family.lesson.slug == "meine-familie"

    links = LessonVocabulary.objects.filter(lesson__slug="meine-familie", role="review")
    assert links.count() == 2
    assert all(link.order >= 1000 for link in links)
    assert LessonVocabulary.objects.filter(lesson__slug="meine-familie", role="target").exists()


@pytest.mark.django_db
def test_sync_dry_run_changes_nothing(tmp_path):
    call_command("import_vocabulary_csv", str(_write_csv(tmp_path)), stdout=StringIO())
    build_lesson(L03, source_prefix="seed:a1:v1:meine-familie")

    call_command("sync_vocabulary_lessons", "--dry-run", stdout=StringIO())

    chapter = VocabularyChapter.objects.get(book__slug="starten-wir-a1", order=2)
    assert chapter.lesson_id is None
    assert not LessonVocabulary.objects.filter(role="review", order__gte=1000).exists()


@pytest.mark.django_db
def test_sync_unlink_removes_only_review_links(tmp_path):
    call_command("import_vocabulary_csv", str(_write_csv(tmp_path)), stdout=StringIO())
    build_lesson(L03, source_prefix="seed:a1:v1:meine-familie")
    call_command("sync_vocabulary_lessons", stdout=StringIO())
    assert LessonVocabulary.objects.filter(role="review", order__gte=1000).exists()

    call_command("sync_vocabulary_lessons", "--unlink", stdout=StringIO())

    assert not LessonVocabulary.objects.filter(role="review", order__gte=1000).exists()
    assert LessonVocabulary.objects.filter(role="target").exists()


@pytest.mark.django_db
def test_ensure_cards_limit_pulls_new_words_not_the_same_first_words(user, lesson):
    first = review_services.ensure_cards_for_lesson(user, lesson, limit=2)
    second = review_services.ensure_cards_for_lesson(user, lesson, limit=2)

    assert first == 4
    assert second == 4
    assert ReviewCard.objects.filter(user=user).count() == 8

    third = review_services.ensure_cards_for_lesson(user, lesson, limit=2)
    assert third == 2  # fifth vocabulary item remains
    assert ReviewCard.objects.filter(user=user).count() == 10
