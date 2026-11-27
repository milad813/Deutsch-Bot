"""Small account-surface contracts: health probe and password/logout routes."""
import pytest
from django.urls import reverse

from apps.accounts.models import User

pytestmark = pytest.mark.django_db


def test_healthz_is_get_only(client):
    assert client.get("/healthz/").status_code == 200
    assert client.post("/healthz/").status_code == 405


def test_password_change_requires_login(client):
    response = client.get(reverse("accounts:password_change"))
    assert response.status_code == 302
    assert "/accounts/login/" in response.url


def test_password_change_updates_the_password(client, user):
    client.force_login(user)
    response = client.post(
        reverse("accounts:password_change"),
        {"old_password": "test-pass-123", "new_password1": "Str0ng-Pass-2026!", "new_password2": "Str0ng-Pass-2026!"},
    )
    assert response.status_code == 302
    user.refresh_from_db()
    assert user.check_password("Str0ng-Pass-2026!")


def test_logout_post_clears_the_session(client, user):
    client.force_login(user)
    response = client.post(reverse("accounts:logout"))
    assert response.status_code == 302
    assert response.url == reverse("curriculum:home")
    assert client.get(reverse("curriculum:today")).status_code == 302
