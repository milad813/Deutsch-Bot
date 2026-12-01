"""Daily reminder: consent gating, push subscription API, cron command."""
import io
import json
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest
from django.core.management import call_command
from django.test import override_settings
from django.urls import reverse
from django.utils import timezone

from apps import netguard
from apps.accounts import reminders
from apps.accounts.models import PushSubscription, ReminderDelivery

pytestmark = pytest.mark.django_db
SUB = {
    "endpoint": "https://push.example/sub/1",
    "keys": {"p256dh": "p" * 40, "auth": "a" * 10},
}
SETTINGS = {
    "timezone": "Asia/Tehran",
    "daily_goal_minutes": "15",
    "daily_goal_new_words": "5",
    "tts_rate": "0.9",
}


@pytest.fixture(autouse=True)
def _public_dns(monkeypatch):
    monkeypatch.setattr(netguard, "host_resolves_public", lambda host: True)


def test_settings_reminder_requires_consent(client, user):
    client.force_login(user)
    response = client.post(
        reverse("settings"),
        {**SETTINGS, "reminder_enabled": "on", "reminder_time": "08:00"},
    )
    assert response.status_code == 200
    assert not response.context["form"].is_valid()
    user.refresh_from_db()
    assert user.reminder_enabled is False


def test_enable_creates_consent_and_disable_revokes_everything(client, user):
    client.force_login(user)
    client.post(
        reverse("settings"),
        {**SETTINGS, "reminder_enabled": "on", "reminder_time": "08:00", "reminder_consent": "on"},
    )
    user.refresh_from_db()
    assert user.reminder_enabled is True
    assert reminders.has_reminder_consent(user)
    subscription = PushSubscription.objects.create(
        user=user, endpoint=SUB["endpoint"], p256dh=SUB["keys"]["p256dh"], auth=SUB["keys"]["auth"]
    )
    client.post(reverse("settings"), SETTINGS)
    user.refresh_from_db()
    assert user.reminder_enabled is False
    assert not reminders.has_reminder_consent(user)
    subscription.refresh_from_db()
    assert subscription.revoked_at is not None


@override_settings(VAPID_PUBLIC_KEY="pub", VAPID_PRIVATE_KEY="priv", PUSH_ENDPOINT_HOSTS=["push.example"])
def test_subscribe_requires_consent_then_stores_and_revokes(client, user):
    client.force_login(user)
    subscribe = reverse("api:reminder_subscribe")
    response = client.post(subscribe, data=json.dumps(SUB), content_type="application/json")
    assert response.status_code == 422
    reminders.set_reminder_consent(user, True)
    response = client.post(subscribe, data=json.dumps(SUB), content_type="application/json")
    assert response.status_code == 200
    assert PushSubscription.objects.filter(user=user, revoked_at__isnull=True).exists()
    response = client.post(
        reverse("api:reminder_unsubscribe"),
        data=json.dumps({"endpoint": SUB["endpoint"]}),
        content_type="application/json",
    )
    assert response.status_code == 200
    assert PushSubscription.objects.get(endpoint=SUB["endpoint"]).revoked_at is not None


@override_settings(VAPID_PUBLIC_KEY="pub", VAPID_PRIVATE_KEY="priv")
def test_send_reminders_once_per_local_day(user, monkeypatch):
    user.reminder_enabled = True
    user.reminder_time = timezone.datetime(2026, 5, 1, 7, 0).time()
    user.save(update_fields=["reminder_enabled", "reminder_time"])
    reminders.set_reminder_consent(user, True)
    PushSubscription.objects.create(
        user=user, endpoint=SUB["endpoint"], p256dh=SUB["keys"]["p256dh"], auth=SUB["keys"]["auth"]
    )
    sent = []
    monkeypatch.setattr(reminders, "send_push", lambda subscription, payload: sent.append(payload))
    now = datetime(2026, 5, 1, 8, 30, tzinfo=ZoneInfo("Asia/Tehran")).isoformat()
    call_command("send_reminders", now=now, stdout=io.StringIO())
    assert ReminderDelivery.objects.filter(user=user, status="sent").count() == 1
    assert sent
    call_command("send_reminders", now=now, stdout=io.StringIO())
    assert ReminderDelivery.objects.count() == 1


@override_settings(VAPID_PUBLIC_KEY="pub", VAPID_PRIVATE_KEY="priv")
def test_dry_run_writes_nothing(user):
    user.reminder_enabled = True
    user.reminder_time = timezone.datetime(2026, 5, 1, 7, 0).time()
    user.save(update_fields=["reminder_enabled", "reminder_time"])
    reminders.set_reminder_consent(user, True)
    now = datetime(2026, 5, 1, 8, 30, tzinfo=ZoneInfo("Asia/Tehran")).isoformat()
    call_command("send_reminders", "--dry-run", now=now, stdout=io.StringIO())
    assert ReminderDelivery.objects.count() == 0


@override_settings(VAPID_PUBLIC_KEY="pub", VAPID_PRIVATE_KEY="priv", PUSH_ENDPOINT_HOSTS=["push.example"])
def test_subscribe_rejects_unknown_push_host(client, user):
    client.force_login(user)
    reminders.set_reminder_consent(user, True)
    payload = {**SUB, "endpoint": "https://evil.example/sub/1"}
    response = client.post(
        reverse("api:reminder_subscribe"), data=json.dumps(payload), content_type="application/json"
    )
    assert response.status_code == 422
    assert not PushSubscription.objects.exists()


@override_settings(VAPID_PUBLIC_KEY="pub", VAPID_PRIVATE_KEY="priv", PUSH_ENDPOINT_HOSTS=["127.0.0.1"])
def test_subscribe_rejects_private_resolution(client, user, monkeypatch):
    monkeypatch.setattr(netguard, "host_resolves_public", lambda host: False)
    client.force_login(user)
    reminders.set_reminder_consent(user, True)
    payload = {**SUB, "endpoint": "https://127.0.0.1/sub/1"}
    response = client.post(
        reverse("api:reminder_subscribe"), data=json.dumps(payload), content_type="application/json"
    )
    assert response.status_code == 422
    assert not PushSubscription.objects.exists()


@override_settings(VAPID_PUBLIC_KEY="pub", VAPID_PRIVATE_KEY="priv", PUSH_ENDPOINT_HOSTS=["push.example"])
def test_subscribe_cannot_rebind_another_users_endpoint(client, user, second_user):
    victim = PushSubscription.objects.create(
        user=second_user,
        endpoint=SUB["endpoint"],
        p256dh=SUB["keys"]["p256dh"],
        auth=SUB["keys"]["auth"],
    )
    client.force_login(user)
    reminders.set_reminder_consent(user, True)
    response = client.post(
        reverse("api:reminder_subscribe"), data=json.dumps(SUB), content_type="application/json"
    )
    assert response.status_code == 422
    victim.refresh_from_db()
    assert victim.user_id == second_user.id


@override_settings(VAPID_PUBLIC_KEY="pub", VAPID_PRIVATE_KEY="priv", PUSH_ENDPOINT_HOSTS=["push.example"])
def test_subscribe_rejects_malformed_endpoint(client, user):
    client.force_login(user)
    reminders.set_reminder_consent(user, True)
    payload = {**SUB, "endpoint": "https://["}
    response = client.post(
        reverse("api:reminder_subscribe"), data=json.dumps(payload), content_type="application/json"
    )
    assert response.status_code == 422
    assert not PushSubscription.objects.exists()


@override_settings(PUSH_ENDPOINT_HOSTS=["push.example"])
def test_send_push_revalidates_endpoint(user):
    subscription = PushSubscription(
        user=user, endpoint="https://evil.example/sub", p256dh="p", auth="a"
    )
    with pytest.raises(ValueError):
        reminders.send_push(subscription, {"title_fa": "x"})
