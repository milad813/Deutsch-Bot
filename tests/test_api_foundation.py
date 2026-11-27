import json

import pytest
from django.test import Client
from django.urls import reverse


@pytest.mark.django_db
def test_api_requires_login_json(client):
    response = client.get("/api/v1/me/")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "auth_required"


@pytest.mark.django_db
def test_api_me_returns_profile(client, user):
    client.force_login(user)
    response = client.get("/api/v1/me/")
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["data"]["username"] == "learner"
    assert body["data"]["daily_goal_minutes"] == 15


@pytest.mark.django_db
def test_goals_requires_csrf_and_validates(user):
    client = Client(enforce_csrf_checks=True)
    client.get(reverse("accounts:login"))  # sets the csrftoken cookie
    client.force_login(user)
    response = client.post("/api/v1/goals/", data="{}", content_type="application/json")
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "csrf_failed"

    token = client.cookies["csrftoken"].value
    response = client.post(
        "/api/v1/goals/",
        data=json.dumps({"daily_goal_minutes": 9999, "daily_goal_new_words": 5}),
        content_type="application/json",
        HTTP_X_CSRFTOKEN=token,
    )
    assert response.status_code == 422
    assert "daily_goal_minutes" in response.json()["error"]["field_errors"]


@pytest.mark.django_db
def test_goals_updates_user(client, user):
    client.get(reverse("accounts:login"))
    client.force_login(user)
    response = client.post(
        "/api/v1/goals/",
        data=json.dumps({"daily_goal_minutes": 20, "daily_goal_new_words": 8}),
        content_type="application/json",
        HTTP_X_CSRFTOKEN=client.cookies["csrftoken"].value,
    )
    assert response.status_code == 200
    user.refresh_from_db()
    assert user.daily_goal_minutes == 20
