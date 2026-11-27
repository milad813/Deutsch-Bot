import json
from datetime import timedelta

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import Role, User
from apps.content import services as content_services
from apps.content.models import Lexeme, LessonVocabulary, VocabularyBook, VocabularyChapter, VocabularyEntry
from apps.reviews.models import ReviewCard, ReviewCardState, ReviewTargetType

HEADER = (
    "book_name,level,lesson_number,lesson_title,article,german,word_type,persian,"
    "english,plural,verb_forms,example_de,example_fa,collocation_de,collocation_fa\n"
)


@pytest.fixture
def editor(db):
    return User.objects.create_user(
        username="editor", password="test-pass-123", role=Role.CONTENT_EDITOR
    )


@pytest.fixture
def book(db):
    return VocabularyBook.objects.create(slug="starten-wir-a1", title="Starten Wir A1", level="A1")


@pytest.fixture
def chapter(book, lesson):
    return VocabularyChapter.objects.create(
        book=book, order=1, title_de="Super!", title_fa="سلام", lesson=lesson
    )


def _entry(chapter, **overrides):
    data = {
        "chapter": chapter,
        "german": "Name",
        "word_type": "Noun",
        "meaning_fa": "نام",
        "article": "der",
        "plural": "die Namen",
        "example_de": "Der Name ist Müller.",
        "example_fa": "نام میلر است.",
    }
    data.update(overrides)
    return content_services.save_entry(**data)


@pytest.mark.django_db
def test_manage_requires_content_permission(client, user, editor, chapter):
    client.force_login(user)
    assert client.get(reverse("content:manage_list")).status_code == 403
    client.force_login(editor)
    assert client.get(reverse("content:manage_list")).status_code == 200


@pytest.mark.django_db
def test_create_and_edit_entry_keeps_both_layers_in_sync(client, editor, chapter):
    client.force_login(editor)
    response = client.post(
        reverse("content:entry_new"),
        {
            "chapter": chapter.pk,
            "german": "heißen",
            "word_type": "Verb",
            "article": "",
            "plural": "",
            "verb_forms": "hieß | geheißen",
            "meaning_fa": "نام داشتن",
            "meaning_en": "to be called",
            "example_de": "Wie heißen Sie?",
            "example_fa": "نام شما چیست؟",
            "collocation_de": "",
            "collocation_fa": "",
            "link_lesson": "on",
        },
    )
    assert response.status_code == 302
    entry = VocabularyEntry.objects.get(german="heißen")
    assert entry.lexeme.part_of_speech == "verb"
    surfaces = set(entry.lexeme.forms.values_list("surface", flat=True))
    assert {"hieß", "geheißen"}.issubset(surfaces)
    assert entry.sense.meaning_fa == "نام داشتن"
    assert LessonVocabulary.objects.filter(lesson=chapter.lesson, lexeme=entry.lexeme).exists()

    response = client.post(
        reverse("content:entry_edit", args=[entry.pk]),
        {
            "chapter": chapter.pk,
            "german": "heißen",
            "word_type": "Verb",
            "article": "",
            "plural": "",
            "verb_forms": "hieß | geheißen",
            "meaning_fa": "نامیده شدن",
            "meaning_en": "to be called",
            "example_de": "Wie heißen Sie?",
            "example_fa": "نام شما چیست؟",
            "collocation_de": "",
            "collocation_fa": "",
            "link_lesson": "on",
        },
    )
    assert response.status_code == 302
    entry.refresh_from_db()
    entry.sense.refresh_from_db()
    assert entry.meaning_fa == "نامیده شدن"
    assert entry.sense.meaning_fa == "نامیده شدن"


@pytest.mark.django_db
def test_editing_one_entry_does_not_mutate_a_shared_lexeme(chapter):
    first = _entry(chapter)
    second = VocabularyEntry.objects.create(
        chapter=chapter,
        order=99,
        german=first.german,
        word_type="Noun",
        article="der",
        meaning_fa="اسم",
        lexeme=first.lexeme,
        sense=first.sense,
    )
    content_services.save_entry(
        entry=second,
        chapter=chapter,
        german=first.german,
        word_type="Noun",
        meaning_fa="اسم",
        article="die",
        link_lesson=False,
    )
    first.refresh_from_db()
    second.refresh_from_db()
    assert first.lexeme.article == "der"
    assert second.lexeme.article == "die"
    assert second.lexeme_id != first.lexeme_id


@pytest.mark.django_db
def test_hidden_entry_leaves_list_and_export_but_keeps_cards(client, editor, user, chapter):
    entry = _entry(chapter)
    ReviewCard.objects.create(
        user=user,
        target_type=ReviewTargetType.SENSE,
        target_id=entry.sense_id,
        direction="recognition",
        due_at=timezone.now() - timedelta(minutes=1),
    )
    client.force_login(editor)
    assert client.get(reverse("content:vocabulary")).status_code == 200
    response = client.post(reverse("content:entry_hide", args=[entry.pk]))
    assert response.status_code == 302
    entry.refresh_from_db()
    assert entry.is_active is False
    assert entry.sense_id is not None  # history is untouched
    page = client.get(reverse("content:vocabulary")).content.decode()
    assert "Name" not in page
    export = client.get(reverse("content:export_csv")).content.decode("utf-8-sig")
    assert "Name" not in export
    assert ReviewCard.objects.filter(user=user, target_id=entry.sense_id).exists()


@pytest.mark.django_db
def test_import_preview_then_merge_is_idempotent(client, editor, chapter):
    _entry(chapter)
    client.force_login(editor)
    csv = HEADER + (
        "Starten Wir,A1,1,Super!,🔵 der,Name,Noun,نام (اسم),name,die Namen,,Der Name ist Müller.,نام میلر است.,,\n"
        "Starten Wir,A1,1,Super!,🔴 die,Frau,Noun,خانم/zن,woman,die Frauen,,Guten Tag,روز بخیر,,\n"
    )
    upload = SimpleUploadedFile("words.csv", csv.encode("utf-8-sig"), content_type="text/csv")
    preview = client.post(reverse("content:import_csv"), {"csv_file": upload})
    assert preview.status_code == 200
    assert VocabularyEntry.objects.count() == 1  # preview has no side effects

    confirm = client.post(reverse("content:import_confirm"))
    assert confirm.status_code == 302
    assert VocabularyEntry.objects.count() == 2
    assert VocabularyEntry.objects.get(german="Name").meaning_fa == "نام (اسم)"

    again = client.post(reverse("content:import_confirm"))
    assert again.status_code == 302  # no stored preview: redirected, no duplicate
    assert VocabularyEntry.objects.count() == 2


@pytest.mark.django_db
def test_import_reports_row_errors_without_writing(client, editor, chapter):
    client.force_login(editor)
    csv = HEADER + "Starten Wir,A1,x,Super!,,Name,Noun,نام,name,,,,,\n"
    upload = SimpleUploadedFile("bad.csv", csv.encode("utf-8"), content_type="text/csv")
    response = client.post(reverse("content:import_csv"), {"csv_file": upload})
    html = response.content.decode()
    assert "خط 2" in html
    assert VocabularyEntry.objects.count() == 0


@pytest.mark.django_db
def test_export_guards_formula_cells(client, editor, chapter):
    _entry(chapter, german="Summe", meaning_fa="=SUM(1,1)")
    client.force_login(editor)
    body = client.get(reverse("content:export_csv")).content.decode("utf-8-sig")
    assert "'=SUM(1,1)" in body
    assert body.startswith("book_name,level,lesson_number")


@pytest.mark.django_db
def test_mark_known_suspends_cards_and_reset_restores_them(client, user, chapter):
    entry = _entry(chapter)
    card = ReviewCard.objects.create(
        user=user,
        target_type=ReviewTargetType.SENSE,
        target_id=entry.sense_id,
        direction="production",
        due_at=timezone.now() - timedelta(minutes=1),
    )
    client.force_login(user)
    response = client.post(reverse("content:entry_known", args=[entry.pk]))
    assert response.status_code == 302
    card.refresh_from_db()
    assert card.state == ReviewCardState.SUSPENDED
    assert card.suspended_reason == "learned_by_user"
    assert ReviewCard.objects.filter(state=ReviewCardState.SUSPENDED).count() == 1

    response = client.post(reverse("content:entry_reset", args=[entry.pk]))
    assert response.status_code == 302
    card.refresh_from_db()
    assert card.state == ReviewCardState.NEW
    assert card.fsrs_state is None
    assert card.due_at <= timezone.now()


@pytest.mark.django_db
def test_other_user_cannot_touch_a_card(client, user, second_user, chapter):
    entry = _entry(chapter)
    card = ReviewCard.objects.create(
        user=second_user,
        target_type=ReviewTargetType.SENSE,
        target_id=entry.sense_id,
        direction="recognition",
        due_at=timezone.now(),
    )
    client.force_login(user)
    response = client.post(reverse("reviews:card_known", args=[card.pk]))
    assert response.status_code == 404
    card.refresh_from_db()
    assert card.state == ReviewCardState.NEW


@pytest.mark.django_db
def test_personal_export_contains_only_own_rows(client, user, second_user, chapter):
    entry = _entry(chapter)
    ReviewCard.objects.create(
        user=user, target_type=ReviewTargetType.SENSE, target_id=entry.sense_id,
        direction="recognition", due_at=timezone.now(),
    )
    ReviewCard.objects.create(
        user=second_user, target_type=ReviewTargetType.SENSE, target_id=entry.sense_id,
        direction="recognition", due_at=timezone.now(),
    )
    client.force_login(user)
    response = client.get(reverse("settings_export"))
    assert response.status_code == 200
    data = json.loads(response.content)
    assert data["schema_version"] == 1
    assert len(data["review_cards"]) == 1
    assert "password" not in json.dumps(data["profile"]).lower()


@pytest.mark.django_db
def test_manage_partial_returns_only_fragment(client, editor, chapter):
    _entry(chapter)
    client.force_login(editor)
    body = client.get(reverse("content:manage_list") + "?partial=1").json()
    assert body["ok"] is True
    assert body["data"]["nav_key"] == "vocabulary"
    assert "<html" not in body["data"]["html"].lower()
