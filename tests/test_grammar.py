"""Grammar reference hub: 46 course topics, search, and legacy authored notes."""
import io

import pytest
from django.core.management import call_command
from django.urls import reverse

from apps.curriculum.content.a1_topics import TOPICS
from apps.grammar.models import GrammarNote

pytestmark = pytest.mark.django_db


def test_seed_grammar_creates_linked_notes(lesson):
    call_command("seed_grammar", stdout=io.StringIO())
    notes = GrammarNote.objects.filter(status="published")
    assert notes.count() >= 3
    assert notes.filter(topic_key="sentences").exists()
    call_command("seed_grammar", stdout=io.StringIO())
    assert GrammarNote.objects.count() == notes.count()


def test_grammar_detail_renders_topic_and_supplement(client, user, lesson):
    call_command("seed_grammar", stdout=io.StringIO())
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
    call_command("seed_grammar", stdout=io.StringIO())
    client.force_login(user)
    response = client.get(reverse("curriculum:lesson_detail", args=["stell-dich-vor"]))
    html = response.content.decode()
    assert reverse("grammar:detail", args=["verb-position"]) in html


def test_hub_lists_all_46_topics_in_12_lessons(client, user):
    client.force_login(user)
    response = client.get(reverse("grammar:index"))
    assert response.status_code == 200
    assert response.context["total"] == 46
    assert len(TOPICS) == 12
    assert response.context["rows"][5]["number"] == 6
    assert len(response.context["rows"][5]["topics"]) == 3
    assert "جملهٔ خبری" in response.content.decode()


def test_hub_search_matches_persian_and_german(client, user):
    client.force_login(user)
    response = client.get(reverse("grammar:index"), {"q": "Perfekt"})
    html = response.content.decode()
    assert "Perfekt" in html
    response = client.get(reverse("grammar:index"), {"q": "مفعول مستقیم"})
    assert response.context["total"] >= 1
    response = client.get(reverse("grammar:index"), {"lesson": "6"})
    assert [row["number"] for row in response.context["rows"]] == [6]


def test_topic_detail_renders_rules_table_examples_and_practice(client, user):
    client.force_login(user)
    response = client.get(reverse("grammar:detail", args=["sentences"]))
    assert response.status_code == 200
    html = response.content.decode()
    assert "جملهٔ خبری" in html
    assert "خطاهای رایج" in html


def test_legacy_note_url_redirects_to_topic(client, user):
    call_command("seed_grammar", stdout=io.StringIO())
    client.force_login(user)
    response = client.get(reverse("grammar:legacy_note", args=["verb-position"]))
    assert response.status_code == 302
    assert response.url == reverse("grammar:detail", args=["sentences"])
