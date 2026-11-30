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


@override_settings(VAPID_PUBLIC_KEY="pub", VAPID_PRIVATE_KEY="priv")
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
