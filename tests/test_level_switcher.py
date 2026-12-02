"""Global level switcher: persistence, page scoping and registry-driven choices."""
import pytest
from django.urls import reverse

from apps.accounts import levels as account_levels
from apps.content.models import VocabularyBook
from apps.curriculum.levels import LEVELS, PROFILES, LevelProfile


@pytest.mark.django_db
def test_default_level_is_first_incomplete(client, user):
    client.force_login(user)
    response = client.get(reverse("curriculum:today"))
    assert response.context["course_level"] == "A1"
    assert response.context["nav_level"] == "A1"
    assert "/courses/starten-a1/" in response.content.decode()


@pytest.mark.django_db
def test_switch_persists_and_scopes_pages(client, user):
    client.force_login(user)
    response = client.post(reverse("accounts:switch_level"), {"level": "A2", "next": "/today/"})
    assert response.status_code == 302
    assert response.url == "/today/"
    user.refresh_from_db()
    assert user.preferred_level == "A2"

    today = client.get(reverse("curriculum:today"))
    assert today.context["course_level"] == "A2"
    assert "/courses/starten-a2/" in today.content.decode()

    grammar = client.get(reverse("grammar:index"))
    assert grammar.context["course_level"] == "A2"

    report = client.get(reverse("curriculum:weekly_report"))
    assert report.context["course_level"] == "A2"


@pytest.mark.django_db
def test_switch_ignores_invalid_level_and_external_next(client, user):
    client.force_login(user)
    response = client.post(
        reverse("accounts:switch_level"), {"level": "A2", "next": "https://evil.example"}
    )
    assert response.url == reverse("curriculum:today")

    response = client.post(reverse("accounts:switch_level"), {"level": "Z9"})
    assert response.url == reverse("curriculum:today")
    user.refresh_from_db()
    assert user.preferred_level == "A2"


@pytest.mark.django_db
def test_vocabulary_defaults_to_selected_level(client, user):
    VocabularyBook.objects.create(slug="a1-words", title="A1 words", level="A1")
    VocabularyBook.objects.create(slug="a2-words", title="A2 words", level="A2")
    user.preferred_level = "A2"
    user.save(update_fields=["preferred_level"])
    client.force_login(user)
    response = client.get(reverse("content:vocabulary"))
    assert response.context["book"].level == "A2"


@pytest.mark.django_db
def test_anonymous_has_no_switcher_and_cannot_switch(client):
    html = client.get(reverse("curriculum:home")).content.decode()
    assert "level-switcher" not in html
    response = client.post(reverse("accounts:switch_level"), {"level": "A2"})
    assert response.status_code == 302
    assert reverse("accounts:login") in response.url


@pytest.mark.django_db
def test_registry_drives_switcher_choices(client, user, monkeypatch):
    b2 = LevelProfile(
        level="B2",
        course_slug="starten-wir-b2",
        source_prefix="starten-b2:v1",
        media_dir="starten_b2",
        label_fa="دورهٔ B2",
        exam_blueprint="b2-mini-mock-v1",
    )
    profiles = {**PROFILES, "B2": b2}
    monkeypatch.setattr(account_levels, "PROFILES", profiles)
    monkeypatch.setattr(account_levels, "LEVELS", tuple(profiles))
    client.force_login(user)
    html = client.get(reverse("curriculum:courses")).content.decode()
    assert 'name="level" value="B2"' in html
    assert "دورهٔ B2" in html


def test_registry_lists_all_configured_levels():
    assert LEVELS == ("A1", "A2", "B1")
