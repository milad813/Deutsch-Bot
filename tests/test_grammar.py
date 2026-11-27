"""Grammar reference: authored notes linked to lessons (spec 14.3)."""
import pytest
from django.core.management import call_command
from django.urls import reverse

from apps.grammar.models import GrammarNote

pytestmark = pytest.mark.django_db


def test_seed_grammar_creates_linked_notes(lesson):
    call_command("seed_grammar", stdout=__import__("io").StringIO())
    notes = GrammarNote.objects.filter(status="published")
    assert notes.count() >= 3
    assert notes.filter(lesson__slug="stell-dich-vor").exists()
    # idempotent
    call_command("seed_grammar", stdout=__import__("io").StringIO())
    assert GrammarNote.objects.count() == notes.count()


def test_grammar_detail_renders_examples(client, user, lesson):
    call_command("seed_grammar", stdout=__import__("io").StringIO())
    client.force_login(user)
    response = client.get(reverse("grammar:detail", args=["verb-position"]))
    assert response.status_code == 200
    html = response.content.decode()
    assert "جایگاه فعل" in html
    assert "Ich wohne in Berlin" in html


def test_grammar_requires_login(client, db):
    response = client.get(reverse("grammar:index"))
    assert response.status_code == 302
    assert "/accounts/login/" in response.url


def test_lesson_detail_links_its_grammar_notes(client, user, lesson):
    call_command("seed_grammar", stdout=__import__("io").StringIO())
    client.force_login(user)
    response = client.get(reverse("curriculum:lesson_detail", args=["stell-dich-vor"]))
    html = response.content.decode()
    assert reverse("grammar:detail", args=["verb-position"]) in html
