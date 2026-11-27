"""Transcript review page: editor-only, saves manual transcripts."""
import pytest
from django.urls import reverse

from apps.accounts.models import Role, User
from apps.content.models import MediaAsset


@pytest.fixture
def admin(db):
    return User.objects.create_user(username="admin-review", password="x", role=Role.ADMIN)


@pytest.mark.django_db
def test_transcript_review_requires_editor(client, user):
    client.force_login(user)
    assert client.get(reverse("transcripts")).status_code == 403


@pytest.mark.django_db
def test_transcript_review_lists_and_saves(client, admin):
    asset = MediaAsset.objects.create(
        kind=MediaAsset.Kind.AUDIO, source_ref="test:audio", file="test.mp3", book_ref="KB S.1"
    )
    client.force_login(admin)
    response = client.get(reverse("transcripts"))
    assert response.status_code == 200
    html = response.content.decode()
    assert "test:audio" in html
    assert "data-study-audio" in html

    response = client.post(
        reverse("transcripts"),
        data={"source_ref": "test:audio", "transcript_de": "Guten Tag.", "page": "1"},
    )
    assert response.status_code == 302
    asset.refresh_from_db()
    assert asset.transcript_de == "Guten Tag."
    assert asset.transcript_source == "manual"


@pytest.mark.django_db
def test_transcript_review_rejects_empty(client, admin):
    asset = MediaAsset.objects.create(
        kind=MediaAsset.Kind.AUDIO, source_ref="test:empty", file="test.mp3"
    )
    client.force_login(admin)
    client.post(reverse("transcripts"), data={"source_ref": "test:empty", "transcript_de": ""})
    asset.refresh_from_db()
    assert asset.transcript_de == ""
