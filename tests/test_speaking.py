"""Speaking practice: record/replay/upload with consent, delete, typed fallback.

No pronunciation score is ever invented — the learner self-assesses.
"""
from io import StringIO

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.urls import reverse

from apps.accounts.models import ConsentRecord
from apps.content.models import MediaAsset
from apps.speaking.models import SpeakingAttempt, SpeakingTask

pytestmark = pytest.mark.django_db


@pytest.fixture
def speaking_tasks(lesson):
    call_command("seed_speaking", stdout=StringIO())
    return SpeakingTask.objects.all()


def _audio(name="take.webm", size=1024, content_type="audio/webm"):
    return SimpleUploadedFile(name, b"a" * size, content_type=content_type)


def test_speaking_task_requires_login(client, speaking_tasks):
    task = speaking_tasks.first()
    response = client.get(reverse("speaking:task", args=[task.slug]))
    assert response.status_code == 302
    assert "/accounts/login/" in response.url


def test_task_page_shows_prompt_and_consent(client, user, speaking_tasks):
    task = speaking_tasks.first()
    client.force_login(user)
    html = client.get(reverse("speaking:task", args=[task.slug])).content.decode()
    assert task.prompt_fa in html
    assert 'name="consent"' in html
    assert "ضبط" in html


def test_upload_without_consent_is_rejected(client, user, speaking_tasks):
    task = speaking_tasks.first()
    client.force_login(user)
    response = client.post(
        reverse("speaking:submit", args=[task.slug]),
        {"audio": _audio(), "duration_ms": "5000"},
    )
    assert response.status_code == 400
    assert not MediaAsset.objects.filter(owner=user).exists()


def test_upload_with_consent_creates_private_asset_and_attempt(client, user, speaking_tasks, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    task = speaking_tasks.first()
    client.force_login(user)
    response = client.post(
        reverse("speaking:submit", args=[task.slug]),
        {
            "audio": _audio(),
            "duration_ms": "5000",
            "consent": "1",
            "self_rating": "3",
            "check_0": "on",
        },
    )
    assert response.status_code == 302
    asset = MediaAsset.objects.get(owner=user)
    assert asset.kind == "audio"
    assert asset.visibility == "private"
    assert asset.status == "ready"
    assert asset.size_bytes == 1024
    assert asset.file.read() == b"a" * 1024
    attempt = SpeakingAttempt.objects.get(user=user, task=task)
    assert attempt.asset_id == asset.id
    assert attempt.self_rating == 3
    assert attempt.checklist
    assert ConsentRecord.objects.filter(user=user, kind=ConsentRecord.KIND_AUDIO_UPLOAD, granted=True).exists()


def test_oversized_audio_is_rejected(client, user, speaking_tasks, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    task = speaking_tasks.first()
    client.force_login(user)
    response = client.post(
        reverse("speaking:submit", args=[task.slug]),
        {"audio": _audio(size=10 * 1024 * 1024 + 1), "duration_ms": "5000", "consent": "1"},
    )
    assert response.status_code == 400
    assert not MediaAsset.objects.exists()


def test_non_audio_upload_is_rejected(client, user, speaking_tasks, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    task = speaking_tasks.first()
    client.force_login(user)
    response = client.post(
        reverse("speaking:submit", args=[task.slug]),
        {"audio": _audio(name="x.txt", content_type="text/plain"), "duration_ms": "5000", "consent": "1"},
    )
    assert response.status_code == 400
    assert not MediaAsset.objects.exists()


def test_disallowed_extension_is_rejected_even_with_audio_mime(client, user, speaking_tasks, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    task = speaking_tasks.first()
    client.force_login(user)
    response = client.post(
        reverse("speaking:submit", args=[task.slug]),
        {"audio": _audio(name="x.html", content_type="audio/webm"), "duration_ms": "5000", "consent": "1"},
    )
    assert response.status_code == 400
    assert not MediaAsset.objects.exists()


def test_typed_fallback_creates_attempt_without_audio(client, user, speaking_tasks):
    task = speaking_tasks.first()
    client.force_login(user)
    response = client.post(
        reverse("speaking:submit", args=[task.slug]),
        {"note": "Ich heiße Sara und wohne in Berlin.", "self_rating": "2"},
    )
    assert response.status_code == 302
    attempt = SpeakingAttempt.objects.get(user=user, task=task)
    assert attempt.asset is None
    assert "Sara" in attempt.note


def test_delete_removes_the_attempt_and_file(client, user, speaking_tasks, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    task = speaking_tasks.first()
    client.force_login(user)
    client.post(
        reverse("speaking:submit", args=[task.slug]),
        {"audio": _audio(), "duration_ms": "5000", "consent": "1"},
    )
    attempt = SpeakingAttempt.objects.get(user=user)
    file_path = attempt.asset.file.path

    response = client.post(reverse("speaking:delete", args=[attempt.id]))

    assert response.status_code == 302
    assert not SpeakingAttempt.objects.filter(pk=attempt.pk).exists()
    assert not MediaAsset.objects.exists()
    import os

    assert not os.path.exists(file_path)


def test_other_user_cannot_delete(client, user, second_user, speaking_tasks, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    task = speaking_tasks.first()
    client.force_login(user)
    client.post(
        reverse("speaking:submit", args=[task.slug]),
        {"audio": _audio(), "duration_ms": "5000", "consent": "1"},
    )
    attempt = SpeakingAttempt.objects.get(user=user)

    client.force_login(second_user)
    response = client.post(reverse("speaking:delete", args=[attempt.id]))

    assert response.status_code in {302, 404}
    assert SpeakingAttempt.objects.filter(pk=attempt.pk).exists()


def test_audio_stream_is_owner_only(client, user, second_user, speaking_tasks, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    task = speaking_tasks.first()
    client.force_login(user)
    client.post(
        reverse("speaking:submit", args=[task.slug]),
        {"audio": _audio(), "duration_ms": "5000", "consent": "1"},
    )
    attempt = SpeakingAttempt.objects.get(user=user)

    owner_response = client.get(reverse("speaking:audio", args=[attempt.id]))
    assert owner_response.status_code == 200
    assert owner_response["Cache-Control"] == "private, no-store"
    assert owner_response["X-Content-Type-Options"] == "nosniff"

    client.force_login(second_user)
    assert client.get(reverse("speaking:audio", args=[attempt.id])).status_code == 404
