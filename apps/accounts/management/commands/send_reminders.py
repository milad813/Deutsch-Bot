"""Send daily study reminders (host cron; no Celery in this project)."""
from zoneinfo import ZoneInfo

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from apps.accounts import reminders
from apps.accounts.models import ReminderDelivery, User


class Command(BaseCommand):
    help = "Send due daily reminders over Web Push (idempotent per local day)."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true")
        parser.add_argument("--now", default="", help="ISO datetime for testing")

    def handle(self, *args, **options):
        now = timezone.now()
        if options["now"]:
            now = parse_datetime(options["now"])
            if now is None:
                raise CommandError("--now must be an ISO datetime.")
            if timezone.is_naive(now):
                now = timezone.make_aware(now)
        sent = failed = skipped = due = 0
        for user in User.objects.filter(reminder_enabled=True, reminder_time__isnull=False):
            if not reminders.is_due(user, now):
                continue
            due += 1
            content = reminders.reminder_content(user)
            try:
                local_date = now.astimezone(ZoneInfo(user.timezone)).date()
            except Exception:
                local_date = now.date()
            if options["dry_run"]:
                self.stdout.write(f"dry-run: {user.username} {local_date} · {content['body_fa']}")
                continue
            delivery, created = ReminderDelivery.objects.get_or_create(
                user=user,
                local_date=local_date,
                channel=ReminderDelivery.CHANNEL_PUSH,
                defaults={"status": ReminderDelivery.Status.SKIPPED},
            )
            if not created:
                skipped += 1
                continue
            subscriptions = list(user.push_subscriptions.filter(revoked_at__isnull=True))
            if not subscriptions or not reminders.push_configured():
                skipped += 1
                continue
            delivered = False
            error = ""
            for subscription in subscriptions:
                try:
                    reminders.send_push(
                        subscription,
                        {"title": content["title_fa"], "body": content["body_fa"], "url": content["url"]},
                    )
                    delivered = True
                except Exception as exc:  # provider errors must not stop other users
                    status = getattr(getattr(exc, "response", None), "status_code", None)
                    if status in (404, 410):
                        subscription.revoked_at = timezone.now()
                        subscription.save(update_fields=["revoked_at"])
                    else:
                        subscription.failure_count += 1
                        subscription.save(update_fields=["failure_count"])
                        error = str(exc)[:200]
            delivery.status = (
                ReminderDelivery.Status.SENT if delivered else ReminderDelivery.Status.FAILED
            )
            delivery.sent_at = timezone.now() if delivered else None
            delivery.error = "" if delivered else error
            delivery.save(update_fields=["status", "sent_at", "error"])
            sent += 1 if delivered else 0
            failed += 0 if delivered else 1
        self.stdout.write(
            self.style.SUCCESS(
                f"reminders: due={due} sent={sent} failed={failed} skipped={skipped}"
                + (" (dry-run)" if options["dry_run"] else "")
            )
        )
