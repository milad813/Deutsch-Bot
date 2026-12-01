"""Daily reminder: consent, due-window, push delivery (no Celery, run by cron)."""
import json
from datetime import timedelta
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from django.conf import settings
from django.urls import reverse
from django.utils import timezone

from apps import netguard
from apps.accounts.models import ConsentRecord, PushSubscription
from apps.curriculum.levels import LEVELS, get_profile
from apps.learning.metrics import streak_active_today
from apps.learning.models import LearningSession, SessionMode, SessionState
from apps.reviews import services as review_services

WINDOW_HOURS = 4


def set_reminder_consent(user, granted):
    active = user.consents.filter(
        kind=ConsentRecord.KIND_REMINDER, granted=True, revoked_at__isnull=True
    ).exists()
    if granted and not active:
        ConsentRecord.objects.create(
            user=user, kind=ConsentRecord.KIND_REMINDER, granted=True, source="settings"
        )
    elif not granted and active:
        now = timezone.now()
        user.consents.filter(
            kind=ConsentRecord.KIND_REMINDER, granted=True, revoked_at__isnull=True
        ).update(revoked_at=now)
        ConsentRecord.objects.create(
            user=user, kind=ConsentRecord.KIND_REMINDER, granted=False,
            source="settings", revoked_at=now,
        )
        user.push_subscriptions.filter(revoked_at__isnull=True).update(revoked_at=now)


def has_reminder_consent(user) -> bool:
    return user.consents.filter(
        kind=ConsentRecord.KIND_REMINDER, granted=True, revoked_at__isnull=True
    ).exists()


def is_due(user, now=None) -> bool:
    """Local wall-clock window [reminder_time, +4h), only on inactive days."""
    if not user.reminder_enabled or user.reminder_time is None or not has_reminder_consent(user):
        return False
    now = now or timezone.now()
    try:
        local = now.astimezone(ZoneInfo(user.timezone))
    except Exception:
        local = now
    start = user.reminder_time
    end = (timezone.datetime.combine(local.date(), start) + timedelta(hours=WINDOW_HOURS)).time()
    within = start <= local.time() < end if end > start else (local.time() >= start or local.time() < end)
    return within and not streak_active_today(user)


def active_level(user) -> str:
    """Next incomplete Starten level, A1 first; default A1."""
    from apps.curriculum.models import LessonNight

    for level in LEVELS:
        slug = get_profile(level).course_slug
        total = LessonNight.objects.filter(lesson__unit__course__slug=slug).count()
        if not total:
            continue
        done = (
            LearningSession.objects.filter(
                user=user, mode=SessionMode.LESSON, state=SessionState.COMPLETED,
                night_number__isnull=False, lesson__unit__course__slug=slug,
            )
            .values("lesson_id", "night_number").distinct().count()
        )
        if done < total:
            return level
    return "A1"


def reminder_content(user) -> dict | None:
    due_count = review_services.due_cards(user).count()
    level = active_level(user)
    url = reverse("reviews:queue") if due_count else reverse("curriculum:course_path", args=[level.lower()])
    body = (
        f"{due_count} کارت مرور امروز منتظر توست."
        if due_count
        else "امروز هنوز یاد نگرفتی؛ یک شب کوتاه کافی است."
    )
    return {"title_fa": "دویچ‌بات", "body_fa": body, "url": url}


def push_configured() -> bool:
    return bool(getattr(settings, "VAPID_PUBLIC_KEY", "") and getattr(settings, "VAPID_PRIVATE_KEY", ""))


def send_push(subscription: PushSubscription, payload: dict) -> None:
    """Raises on failure; 404/410 from the push service means the endpoint is gone."""
    try:
        endpoint_host = urlsplit(subscription.endpoint).hostname or ""
    except ValueError:
        endpoint_host = ""
    if not netguard.host_in_allowlist(
        endpoint_host, settings.PUSH_ENDPOINT_HOSTS
    ) or not netguard.host_resolves_public(endpoint_host):
        raise ValueError("push endpoint failed outbound validation")

    from pywebpush import webpush  # optional dependency, imported lazily

    webpush(
        subscription_info={
            "endpoint": subscription.endpoint,
            "keys": {"p256dh": subscription.p256dh, "auth": subscription.auth},
        },
        data=json.dumps(payload, ensure_ascii=False),
        vapid_private_key=settings.VAPID_PRIVATE_KEY,
        vapid_claims={"sub": getattr(settings, "VAPID_SUBJECT", "mailto:admin@localhost")},
    )
