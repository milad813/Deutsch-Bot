"""Accounts: custom user, roles and consent records (spec 5)."""
import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models


class Role(models.TextChoices):
    LEARNER = "learner", "زبان‌آموز"
    CONTENT_EDITOR = "content_editor", "ویراستار محتوا"
    CONTENT_REVIEWER = "content_reviewer", "بازبین محتوا"
    ADMIN = "admin", "مدیر"
    # The teacher role arrives with classrooms (P2) and is deliberately absent.


class User(AbstractUser):
    """Custom user from the first migration (spec 5.1).

    Telegram identity is never the primary identity; binding happens later
    through ExternalIdentity in the integrations app (Phase E).
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    display_name = models.CharField(max_length=80, blank=True)
    role = models.CharField(max_length=32, choices=Role.choices, default=Role.LEARNER)
    timezone = models.CharField(max_length=64, default="Asia/Tehran")
    ui_language = models.CharField(max_length=8, default="fa")
    daily_goal_minutes = models.PositiveIntegerField(default=15)
    daily_goal_new_words = models.PositiveIntegerField(default=5)
    tts_autoplay = models.BooleanField(default=False)
    tts_voice_name = models.CharField(max_length=120, blank=True)
    tts_rate = models.CharField(max_length=4, default="0.9")
    has_onboarded = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        permissions = [
            ("publish_content", "انتشار نسخهٔ محتوا"),
        ]

    def __str__(self) -> str:
        return self.display_name or self.username

    @property
    def is_admin_role(self) -> bool:
        return self.is_superuser or self.role == Role.ADMIN

    @property
    def can_edit_content(self) -> bool:
        return self.is_admin_role or self.role in {
            Role.CONTENT_EDITOR,
            Role.CONTENT_REVIEWER,
        }

    @property
    def can_publish_content(self) -> bool:
        # Spec 5.1: an editor does not automatically have publishing rights.
        return self.is_admin_role


class ConsentRecord(models.Model):
    """Explicit, separate opt-ins (audio upload, reminders, ...) — spec 3.2/5.2."""

    KIND_AUDIO_UPLOAD = "audio_upload"
    KIND_REMINDER = "reminder"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="consents")
    kind = models.CharField(max_length=64)
    granted = models.BooleanField()
    source = models.CharField(max_length=64, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    revoked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["user", "kind"])]

    def __str__(self) -> str:
        return f"{self.user} · {self.kind} · granted={self.granted}"
