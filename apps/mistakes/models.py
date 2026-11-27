"""Mistakes notebook (spec 13).

An ErrorInstance is the graded fact "this user, on this exercise/target, on
this attempt, produced this error with this help level". It is derived from
attempts — never edited by hand. Resolution is a versioned *policy* applied
over later independent successes; resolving never claims the learner cannot
forget it again.
"""
import uuid

from django.db import models


class ErrorType(models.TextChoices):
    MEANING = "meaning", "معنی"
    ARTICLE = "article", "آرتیکل"
    SPELLING = "spelling", "املای بزرگ"
    WORD_ORDER = "word_order", "ترتیب کلمات"
    MORPHOLOGY = "morphology", "صرف و ساخت"
    READING = "reading", "درک خواندن"


class HelpType(models.TextChoices):
    NONE = "none", "بدون کمک"
    HINT = "hint", "راهنما"
    REVEAL = "reveal", "نمایش پاسخ"


class ErrorStatus(models.TextChoices):
    OPEN = "open", "باز"
    PRACTICING = "practicing", "در حال ترمیم"
    AWAITING_DELAYED_CHECK = "awaiting_delayed_check", "در انتظار بررسی با فاصله"
    RESOLVED = "resolved", "حل‌شده"
    ARCHIVED = "archived", "بایگانی‌شده"
    IGNORED = "ignored", "نادیده‌گرفته‌شده"


class ErrorCluster(models.Model):
    """A recurring pattern (e.g. «جایگاه فعل در سؤال»). Aggregation only —
    instances are never deleted or merged into it (spec 13)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="error_clusters")
    error_type = models.CharField(max_length=32, choices=ErrorType.choices)
    skill = models.CharField(max_length=16)
    title_fa = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "error_type", "skill"], name="unique_cluster_per_user_type_skill")
        ]

    def __str__(self) -> str:
        return f"{self.user_id} · {self.error_type}/{self.skill}"


class ErrorInstance(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="error_instances")
    cluster = models.ForeignKey(ErrorCluster, on_delete=models.SET_NULL, related_name="instances", null=True, blank=True)
    attempt = models.OneToOneField("learning.Attempt", on_delete=models.SET_NULL, related_name="error_instance", null=True, blank=True)
    session = models.ForeignKey("learning.LearningSession", on_delete=models.SET_NULL, related_name="error_instances", null=True, blank=True)

    # What failed. Exercises key on the revision; review items on their target.
    source_key = models.CharField(max_length=260, db_index=True, help_text="کلید یکتای منبع خطا برای تطبیق موفقیت‌های بعدی")
    revision = models.ForeignKey("exercises.ExerciseRevision", on_delete=models.PROTECT, related_name="error_instances", null=True, blank=True)
    target_type = models.CharField(max_length=16, blank=True)
    target_id = models.UUIDField(null=True, blank=True)
    skill = models.CharField(max_length=16)
    error_type = models.CharField(max_length=32, choices=ErrorType.choices)
    help_type = models.CharField(max_length=16, choices=HelpType.choices, default=HelpType.NONE)

    title_fa = models.CharField(max_length=200, blank=True)
    user_answer = models.JSONField(default=dict)
    reference_answer = models.TextField(blank=True)
    note_fa = models.TextField(blank=True, help_text="توضیح کوتاه اصلاحی برای همین خطا")

    status = models.CharField(max_length=32, choices=ErrorStatus.choices, default=ErrorStatus.OPEN)
    times_seen = models.PositiveIntegerField(default=1)
    first_seen_at = models.DateTimeField()
    last_seen_at = models.DateTimeField()
    remediation_started_at = models.DateTimeField(null=True, blank=True)
    last_independent_success_at = models.DateTimeField(null=True, blank=True)
    independent_success_dates = models.JSONField(default=list, help_text="تاریخ‌های محلی موفقیت‌های مستقل (برای سیاست دو روز جدا)")
    next_check_at = models.DateTimeField(null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    # Manual user controls (spec 13): archive/ignore is NOT resolved and
    # never fabricates success; reporting a wrong label keeps the row.
    label_reported = models.BooleanField(default=False)
    label_report_note = models.CharField(max_length=300, blank=True)

    policy_version = models.CharField(max_length=32, default="v1")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-last_seen_at"]
        indexes = [
            models.Index(fields=["user", "status"]),
            models.Index(fields=["user", "next_check_at"]),
            models.Index(fields=["user", "source_key", "status"]),
        ]

    def __str__(self) -> str:
        return f"{self.user_id} · {self.error_type} · {self.source_key} · {self.status}"

    @property
    def is_active(self) -> bool:
        return self.status in {
            ErrorStatus.OPEN,
            ErrorStatus.PRACTICING,
            ErrorStatus.AWAITING_DELAYED_CHECK,
        }
