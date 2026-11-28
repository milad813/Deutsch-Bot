"""Private media serving: login required, no path traversal."""
import pytest
from django.http import Http404
from django.test import RequestFactory

from apps.content import views as content_views
from apps.content.models import MediaAsset


@pytest.mark.django_db
def test_media_requires_login_and_serves(client, user, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    (tmp_path / "lesson.mp3").write_bytes(b"fake-audio")
    MediaAsset.objects.create(kind=MediaAsset.Kind.AUDIO, file="lesson.mp3", source_ref="test:media")

    assert client.get("/media/lesson.mp3").status_code == 302
    client.force_login(user)
    response = client.get("/media/lesson.mp3")
    assert response.status_code == 200
    assert b"".join(response.streaming_content) == b"fake-audio"


@pytest.mark.django_db
def test_media_supports_range_requests(client, user, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    (tmp_path / "lesson.mp3").write_bytes(b"0123456789")
    MediaAsset.objects.create(kind=MediaAsset.Kind.AUDIO, file="lesson.mp3", source_ref="test:media")
    client.force_login(user)
    response = client.get("/media/lesson.mp3", HTTP_RANGE="bytes=2-5")
    assert response.status_code == 206
    assert b"".join(response.streaming_content) == b"2345"
    assert response["Content-Range"] == "bytes 2-5/10"
    assert response["Accept-Ranges"] == "bytes"
    suffix = client.get("/media/lesson.mp3", HTTP_RANGE="bytes=-3")
    assert b"".join(suffix.streaming_content) == b"789"
    invalid = client.get("/media/lesson.mp3", HTTP_RANGE="bytes=10-")
    assert invalid.status_code == 416
    assert invalid["Content-Range"] == "bytes */10"
    head = client.head("/media/lesson.mp3", HTTP_RANGE="bytes=2-5")
    assert head.status_code == 200 and head["Content-Length"] == "10"
    assert not head.content


@pytest.mark.django_db
def test_media_owned_by_another_user_is_hidden(client, user, second_user, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    (tmp_path / "private.mp3").write_bytes(b"private")
    MediaAsset.objects.create(
        kind=MediaAsset.Kind.AUDIO, file="private.mp3", source_ref="test:private", owner=second_user
    )
    client.force_login(user)
    assert client.get("/media/private.mp3").status_code == 404
    client.force_login(second_user)
    assert client.get("/media/private.mp3").status_code == 200


@pytest.mark.django_db
def test_media_rejects_directory_escape(user, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path / "media"
    settings.MEDIA_ROOT.mkdir()
    (tmp_path / "secret.txt").write_text("secret", encoding="utf-8")
    request = RequestFactory().get("/media/../secret.txt")
    request.user = user
    with pytest.raises(Http404):
        content_views.serve_media(request, "../secret.txt")
