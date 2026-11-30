import json

import pytest
from django.test import Client
from django.urls import resolve, reverse

from apps.accounts.models import Role, User
from apps.accounts.navigation import nav_key_for_match


@pytest.mark.django_db
def test_settings_requires_login(client):
    response = client.get(reverse("settings"))
    assert response.status_code == 302
    assert "/accounts/login/" in response.url


@pytest.mark.django_db
def test_settings_page_and_partial(client, user):
    client.force_login(user)
    response = client.get(reverse("settings"))
    assert response.status_code == 200
    html = response.content.decode()
    assert "تنظیمات" in html
    # Persian form labels — no English model field names in the RTL UI
    assert "نام نمایشی" in html
    assert "واژهٔ جدید در روز" in html
    assert "Display name" not in html
    assert "Daily goal" not in html

    partial = client.get(reverse("settings") + "?partial=1")
    body = partial.json()
    assert body["ok"] is True
    assert body["data"]["nav_key"] == "settings"
    assert "تنظیمات" in body["data"]["html"]


@pytest.mark.django_db
def test_settings_saves_profile_and_rejects_bad_timezone(client, user):
    client.force_login(user)
    response = client.post(
        reverse("settings"),
        {"display_name": "میlad", "timezone": "Europe/Berlin", "daily_goal_minutes": 20, "daily_goal_new_words": 8},
    )
    assert response.status_code == 302
    assert response.url == reverse("settings")
    user.refresh_from_db()
    assert user.display_name == "میlad"
    assert user.timezone == "Europe/Berlin"
    assert user.daily_goal_minutes == 20
    assert user.daily_goal_new_words == 8

    response = client.post(
        reverse("settings"),
        {"display_name": "x", "timezone": "Mars/Olympus", "daily_goal_minutes": 20, "daily_goal_new_words": 8},
    )
    assert response.status_code == 200
    html = response.content.decode()
    user.refresh_from_db()
    assert user.timezone == "Europe/Berlin"
    assert "منطقهٔ زمانی" in html
    # The label renders in both states; the error text is what proves rejection.
    assert "منطقهٔ زمانی معتبر نیست." in html


@pytest.mark.django_db
def test_settings_rejects_out_of_range_goals(client, user):
    """The same fields are edited on the progress page; the server rule is identical."""
    client.force_login(user)
    response = client.post(
        reverse("settings"),
        {"display_name": "x", "timezone": "UTC", "daily_goal_minutes": 0, "daily_goal_new_words": 999},
    )
    assert response.status_code == 200
    html = response.content.decode()
    assert "هدف روزانه بین ۱ تا ۲۴۰ دقیقه است." in html
    assert "تعداد واژهٔ جدید بین ۰ تا ۱۰۰ است." in html
    user.refresh_from_db()
    assert user.daily_goal_minutes == 15
    assert user.daily_goal_new_words == 5


@pytest.mark.django_db
def test_settings_preserves_timezone_outside_choice_list(client, user):
    """A stored zone not in TIMEZONE_CHOICES must survive a GET render and an
    otherwise unchanged POST — no silent reset to the first choice."""
    user.timezone = "America/New_York"
    user.save(update_fields=["timezone"])
    client.force_login(user)
    html = client.get(reverse("settings")).content.decode()
    assert "America/New_York" in html

    response = client.post(
        reverse("settings"),
        {
            "display_name": user.display_name,
            "timezone": "America/New_York",
            "daily_goal_minutes": user.daily_goal_minutes,
            "daily_goal_new_words": user.daily_goal_new_words,
        },
    )
    assert response.status_code == 302
    user.refresh_from_db()
    assert user.timezone == "America/New_York"


@pytest.mark.django_db
def test_settings_ignores_privileged_fields(client, user):
    """SettingsForm lists only profile/goal fields; posted role/staff/superuser
    keys must be dropped rather than mass-assigned."""
    client.force_login(user)
    client.post(
        reverse("settings"),
        {
            "display_name": "Learner",
            "timezone": "Asia/Tehran",
            "daily_goal_minutes": 15,
            "daily_goal_new_words": 5,
            "role": "admin",
            "is_staff": "1",
            "is_superuser": "1",
        },
    )
    user.refresh_from_db()
    assert user.role == Role.LEARNER
    assert user.is_staff is False
    assert user.is_superuser is False


def test_settings_resolves_to_settings_nav_key():
    match = resolve("/settings/")
    assert match.app_name == ""
    assert nav_key_for_match(match) == "settings"


@pytest.mark.django_db
def test_settings_api_requires_login(client):
    response = client.get("/api/v1/settings/")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "auth_required"


@pytest.mark.django_db
def test_settings_api_reads_and_updates_profile(client, user):
    client.force_login(user)
    response = client.get("/api/v1/settings/")
    assert response.status_code == 200
    assert response.json()["data"] == {
        "username": "learner",
        "display_name": "Learner",
        "timezone": "Asia/Tehran",
        "daily_goal_minutes": 15,
        "daily_goal_new_words": 5,
        "tts_autoplay": False,
        "tts_voice_name": "",
        "tts_rate": "0.9",
        "reminder_enabled": False,
        "reminder_time": "",
        "reminder_consent": False,
        "push_public_key": "",
    }

    client.get(reverse("settings"))
    response = client.post(
        "/api/v1/settings/",
        data=json.dumps({
            "display_name": "میlad",
            "timezone": "Europe/Berlin",
            "daily_goal_minutes": 20,
            "daily_goal_new_words": 8,
        }),
        content_type="application/json",
        HTTP_X_CSRFTOKEN=client.cookies["csrftoken"].value,
    )
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["message_fa"] == "تنظیمات ذخیره شد."
    assert body["data"] == {
        "username": "learner",
        "display_name": "میlad",
        "timezone": "Europe/Berlin",
        "daily_goal_minutes": 20,
        "daily_goal_new_words": 8,
        "tts_autoplay": False,
        "tts_voice_name": "",
        "tts_rate": "0.9",
        "reminder_enabled": False,
        "reminder_time": "",
        "reminder_consent": False,
        "push_public_key": "",
    }
    user.refresh_from_db()
    assert user.display_name == "میlad"
    assert user.timezone == "Europe/Berlin"


@pytest.mark.django_db
def test_settings_api_returns_field_errors_and_ignores_privileged_fields(client, user):
    client.force_login(user)
    client.get(reverse("settings"))
    token = client.cookies["csrftoken"].value
    response = client.post(
        "/api/v1/settings/",
        data=json.dumps({
            "display_name": "Learner",
            "timezone": "Mars/Olympus",
            "daily_goal_minutes": 0,
            "daily_goal_new_words": 999,
            "role": "admin",
            "is_staff": True,
            "is_superuser": True,
        }),
        content_type="application/json",
        HTTP_X_CSRFTOKEN=token,
    )
    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "invalid"
    assert set(error["field_errors"]) == {
        "timezone", "daily_goal_minutes", "daily_goal_new_words"
    }
    user.refresh_from_db()
    assert user.timezone == "Asia/Tehran"
    assert user.daily_goal_minutes == 15
    assert user.daily_goal_new_words == 5
    assert user.role == Role.LEARNER
    assert user.is_staff is False
    assert user.is_superuser is False


@pytest.mark.django_db
def test_settings_api_requires_csrf(client, user):
    client = Client(enforce_csrf_checks=True)
    client.force_login(user)
    response = client.post(
        "/api/v1/settings/", data="{}", content_type="application/json"
    )
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "csrf_failed"


@pytest.mark.django_db
def test_settings_api_rejects_malformed_json(client, user):
    client.force_login(user)
    client.get(reverse("settings"))
    response = client.post(
        "/api/v1/settings/",
        data="{not-json",
        content_type="application/json",
        HTTP_X_CSRFTOKEN=client.cookies["csrftoken"].value,
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid"