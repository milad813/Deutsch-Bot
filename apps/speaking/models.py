import uuid

from django.db import models

from apps.content.models import MediaAsset
from apps.curriculum.models import ContentStatus


class SpeakingTask(models.Model):
    """Authored speaking prompt with a short self-check checklist (spec 14.5)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    slug = models.SlugField(max_length=120, unique=True)
    lesson = models.ForeignKey(
        "curriculum.Lesson", on_delete=models.CASCADE, related_name="speaking_tasks", null=True, blank=True
    )
    title_fa = models.CharField(max_length=200)
    prompt_fa = models.TextField()
    prompt_de = models.CharField(max_length=300, blank=True)
    checklist = models.JSONField(default=list, blank=True)
    order = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=16, choices=ContentStatus.choices, default=ContentStatus.PUBLISHED)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "title_fa"]

    def __str__(self) -> str:
        return self.title_fa


class SpeakingAttempt(models.Model):
    """A learner's take: either an uploaded private audio asset or a typed note.

    No automatic pronunciation score exists; ``self_rating`` is the learner's
    own 1–5 judgement and is labelled as such in the UI.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="speaking_attempts")
    task = models.ForeignKey(SpeakingTask, on_delete=models.CASCADE, related_name="attempts")
    asset = models.ForeignKey(MediaAsset, on_delete=models.SET_NULL, null=True, blank=True, related_name="speaking_attempts")
    note = models.TextField(blank=True)
    self_rating = models.PositiveSmallIntegerField(null=True, blank=True)
    checklist = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.user_id} → {self.task.slug}"
