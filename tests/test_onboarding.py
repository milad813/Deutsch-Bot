"""Onboarding was removed: a new session lands on Today and settings stay one click away."""
import pytest
from django.urls import reverse

from apps.accounts.models import Role

pytestmark = pytest.mark.django_db


def test_login_sends_a_new_user_to_today(client, user):
    response = client.post(
        reverse("accounts:login"), {"username": user.username, "password": "test-pass-123"}
    )
    assert response.status_code == 302
    assert response.url == reverse("curriculum:today")


def test_old_onboarding_route_is_gone(client):
    assert client.get("/accounts/onboarding/").status_code == 404


def test_manage_page_requires_content_permission(client, user):
    client.force_login(user)
    response = client.get(reverse("manage"))
    assert response.status_code == 403


def test_admin_can_open_manage_page(client, user):
    user.role = Role.ADMIN
    user.save(update_fields=["role"])
    client.force_login(user)
    response = client.get(reverse("manage"))
    assert response.status_code == 200
    assert "مدیریت محتوا" in response.content.decode("utf-8")
