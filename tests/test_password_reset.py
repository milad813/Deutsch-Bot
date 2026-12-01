"""Invite-only password recovery: an admin-known email can reset the password."""
import pytest
from django.core import mail
from django.core.cache import cache
from django.test import override_settings
from django.urls import reverse

from apps.accounts.models import User

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def _clear_throttle_cache():
    cache.clear()
    yield
    cache.clear()


def test_password_reset_request_emails_the_user(client, user, settings):
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    user.email = "learner@example.com"
    user.save(update_fields=["email"])

    response = client.post(reverse("accounts:password_reset"), {"email": user.email})

    assert response.status_code == 302
    assert response.url == reverse("accounts:password_reset_done")
    assert len(mail.outbox) == 1
    assert "/accounts/password-reset/" in mail.outbox[0].body


def test_password_reset_confirm_page_renders(client, db):
    response = client.get(reverse("accounts:password_reset"))
    assert response.status_code == 200
    assert "گذرواژه" in response.content.decode()


def test_login_page_links_to_password_reset(client, db):
    html = client.get(reverse("accounts:login")).content.decode()
    assert reverse("accounts:password_reset") in html


@override_settings(PASSWORD_RESET_THROTTLE={"limit": 1, "window": 900})
def test_password_reset_is_throttled_per_ip(client):
    url = reverse("accounts:password_reset")
    assert client.post(url, {"email": "a@example.com"}, REMOTE_ADDR="203.0.113.1").status_code == 302
    assert client.post(url, {"email": "b@example.com"}, REMOTE_ADDR="203.0.113.1").status_code == 429


@override_settings(PASSWORD_RESET_THROTTLE={"limit": 1, "window": 900})
def test_password_reset_is_throttled_per_email(client):
    url = reverse("accounts:password_reset")
    assert client.post(url, {"email": "a@example.com"}, REMOTE_ADDR="203.0.113.2").status_code == 302
    assert client.post(url, {"email": "a@example.com"}, REMOTE_ADDR="203.0.113.3").status_code == 429
    assert client.post(url, {"email": "b@example.com"}, REMOTE_ADDR="203.0.113.4").status_code == 302
