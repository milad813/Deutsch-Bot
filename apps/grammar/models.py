import uuid

from django.db import models

from apps.curriculum.models import ContentStatus


class GrammarNote(models.Model):
    """A short authored grammar reference linked to the lesson that teaches it."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    slug = models.SlugField(max_length=120, unique=True)
    topic_key = models.SlugField(max_length=120, unique=True, null=True, blank=True, db_index=True)
    title_fa = models.CharField(max_length=200)
    summary_fa = models.CharField(max_length=300, blank=True)
    body_fa = models.TextField(help_text="توضیح فارسی؛ هر پاراگراف با خط خالی.")
    examples = models.JSONField(default=list, blank=True, help_text='[{"de": "...", "fa": "..."}]')
    level = models.CharField(max_length=8, default="A1")
    lesson = models.ForeignKey(
        "curriculum.Lesson", on_delete=models.SET_NULL, related_name="grammar_notes", null=True, blank=True
    )
    order = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=16, choices=ContentStatus.choices, default=ContentStatus.PUBLISHED)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "title_fa"]

    def __str__(self) -> str:
        return self.title_fa
