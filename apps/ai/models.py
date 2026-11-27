"""AI connection, roleplay conversations, and the request ledger."""
import uuid

from django.db import models
from django.db.models import Q


class AIConfiguration(models.Model):
    """One shared OpenAI-compatible connection, managed by an admin.

    The API key is stored encrypted (see ``crypto.py``); only ``key_last4``
    is ever rendered. A singleton row (pk=1) keeps settings unambiguous.
    """

    id = models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False)
    base_url = models.CharField(max_length=500, blank=True)
    model = models.CharField(max_length=120, blank=True)
    fast_model = models.CharField(
        max_length=120,
        blank=True,
        help_text="اختیاری: مدل سریع برای توضیح/پرسش/نقش‌آفرینی/تمرین",
    )
    deep_model = models.CharField(
        max_length=120,
        blank=True,
        help_text="اختیاری: مدل قوی‌تر برای تصحیح نوشته",
    )
    encrypted_key = models.TextField(blank=True)
    key_last4 = models.CharField(max_length=8, blank=True)
    enabled = models.BooleanField(default=False)
    daily_limit = models.PositiveIntegerField(default=40)
    timeout_seconds = models.PositiveIntegerField(default=25)
    updated_by = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    last_check_at = models.DateTimeField(null=True, blank=True)
    last_check_ok = models.BooleanField(null=True, blank=True)
    last_check_message_fa = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "اتصال هوش مصنوعی"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls) -> "AIConfiguration":
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    @property
    def has_key(self) -> bool:
        return bool(self.encrypted_key)

    @property
    def ready(self) -> bool:
        return self.enabled and self.has_key and bool(self.base_url) and bool(self.model)


class AIConversation(models.Model):
    class Kind(models.TextChoices):
        ROLEPLAY = "roleplay", "نقش‌آفرینی"

    class State(models.TextChoices):
        ACTIVE = "active", "فعال"
        FINISHED = "finished", "تمام‌شده"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="ai_conversations")
    kind = models.CharField(max_length=16, choices=Kind.choices, default=Kind.ROLEPLAY)
    lesson = models.ForeignKey(
        "curriculum.Lesson", on_delete=models.SET_NULL, null=True, blank=True, related_name="ai_conversations"
    )
    scene_fa = models.TextField(blank=True)
    state = models.CharField(max_length=16, choices=State.choices, default=State.ACTIVE)
    turns_used = models.PositiveIntegerField(default=0)
    summary_fa = models.TextField(blank=True)
    phrases = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["user", "state"])]

    def __str__(self) -> str:
        return f"{self.user_id} · {self.kind} · {self.state}"


class AIMessage(models.Model):
    class Role(models.TextChoices):
        USER = "user", "کاربر"
        ASSISTANT = "assistant", "دستیار"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    conversation = models.ForeignKey(AIConversation, on_delete=models.CASCADE, related_name="messages")
    role = models.CharField(max_length=16, choices=Role.choices)
    content = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self) -> str:
        return f"{self.conversation_id} · {self.role}"


class AIRequest(models.Model):
    """Audit + daily quota + cache. Never stores the prompt or the API key."""

    class Kind(models.TextChoices):
        EXPLAIN = "explain", "توضیح خطا"
        WRITING = "writing", "تصحیح نوشته"
        ASK = "ask", "پرسش"
        ROLEPLAY = "roleplay", "نقش‌آفرینی"
        DRILL = "drill", "تمرین تولید"
        NIGHT_SUMMARY = "night_summary", "خلاصهٔ شب"
        WEEKLY_SUMMARY = "weekly_summary", "خلاصهٔ هفتگی"
        ERROR_SUMMARY = "error_summary", "خلاصهٔ خطاها"
        TEST = "test", "تست اتصال"

    class Status(models.TextChoices):
        OK = "ok", "موفق"
        ERROR = "error", "خطا"
        CACHED = "cached", "از کش"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="ai_requests")
    kind = models.CharField(max_length=16, choices=Kind.choices)
    conversation = models.ForeignKey(
        AIConversation, on_delete=models.SET_NULL, null=True, blank=True, related_name="requests"
    )
    cache_key = models.CharField(max_length=64, null=True, blank=True)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.OK)
    error_code = models.CharField(max_length=64, blank=True)
    model = models.CharField(max_length=120, blank=True)
    prompt_version = models.CharField(max_length=16, blank=True)
    latency_ms = models.PositiveIntegerField(null=True, blank=True)
    request_tokens = models.PositiveIntegerField(null=True, blank=True)
    response_tokens = models.PositiveIntegerField(null=True, blank=True)
    response = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["user", "created_at"])]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "kind", "cache_key"],
                condition=Q(cache_key__isnull=False),
                name="unique_ai_cache_entry_per_user_kind",
            )
        ]

    def __str__(self) -> str:
        return f"{self.user_id} · {self.kind} · {self.status}"
