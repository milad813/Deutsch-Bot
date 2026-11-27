"""First-run onboarding: goal/timezone setup before the Today page."""
import pytest
from django.urls import reverse

from apps.accounts.models import User

pytestmark = pytest.mark.django_db


def test_login_sends_a_new_user_to_onboarding(client, user):
    response = client.post(
        reverse("accounts:login"), {"username": user.username, "password": "test-pass-123"}
    )
    assert response.status_code == 302
    assert response.url == reverse("accounts:onboarding")


def test_onboarding_requires_login(client):
    response = client.get(reverse("accounts:onboarding"))
    assert response.status_code == 302
    assert "/accounts/login/" in response.url


def test_onboarding_saves_goals_and_marks_the_user(client, user):
    client.force_login(user)
    response = client.post(
        reverse("accounts:onboarding"),
        {
            "display_name": "Learner",
            "timezone": "Asia/Tehran",
            "daily_goal_minutes": 20,
            "daily_goal_new_words": 6,
        },
    )
    assert response.status_code == 302
    assert response.url == reverse("curriculum:today")
    user.refresh_from_db()
    assert user.has_onboarded is True
    assert user.daily_goal_new_words == 6


def test_onboarding_can_be_skipped(client, user):
    client.force_login(user)
    response = client.post(reverse("accounts:onboarding"), {"skip": "1"})
    assert response.status_code == 302
    user.refresh_from_db()
    assert user.has_onboarded is True


def test_onboarded_user_is_sent_to_today(client, user):
    User.objects.filter(pk=user.pk).update(has_onboarded=True)
    client.force_login(user)
    response = client.get(reverse("accounts:onboarding"))
    assert response.status_code == 302
    assert response.url == reverse("curriculum:today")
