"""Exercise bank: exercises, immutable revisions, answer policies (spec 9, 21.1).

An answer key (options.is_correct, accepted variants in AnswerPolicy) is
server-side data. It must never be serialised into a page snapshot or an
offline bundle for an unsolved item.
"""
import uuid

from django.db import models

from apps.curriculum.models import ContentStatus, Lesson


class ExerciseKind(models.TextChoices):
    RECOGNITION_MEANING = "recognition_meaning", "شناخت معنی (گزینه‌ای)"
    TYPED_RECALL = "typed_recall", "یادآوری تایپی"
    CLOZE_TYPED = "cloze_typed", "تکمیل جمله تایپی"
    CLOZE_CHOICE = "cloze_choice", "تکمیل گزینه‌ای"
    REORDER = "reorder", "مرتب‌کردن جمله"
    TRANSFORM = "transform", "تبدیل جمله"
    GUIDED_PRODUCTION = "guided_production", "ساخت جملهٔ هدایت‌شده"
    READING_QUESTION = "reading_question", "سؤال خواندن"
    LISTENING_CHOICE = "listening_choice", "شنیدن و انتخاب معنی"
    ERROR_CORRECTION = "error_correction", "تشخیص و اصلاح خطا"
    FREE_WRITING = "free_writing", "نوشتن آزاد"


class Skill(models.TextChoices):
    VOCABULARY = "vocabulary", "واژگان"
    GRAMMAR = "grammar", "گرامر"
    READING = "reading", "خواندن"
    LISTENING = "listening", "شنیدن"
    WRITING = "writing", "نوشتن"


class Exercise(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    kind = models.CharField(max_length=32, choices=ExerciseKind.choices)
    skill = models.CharField(max_length=16, choices=Skill.choices)
    source = models.CharField(max_length=200, blank=True)
    license = models.CharField(max_length=120, blank=True)
    status = models.CharField(max_length=16, choices=ContentStatus.choices, default=ContentStatus.DRAFT)
    author = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="authored_exercises")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["kind", "created_at"]

    def __str__(self) -> str:
        return f"{self.get_kind_display()} · {self.get_skill_display()}"

    @property
    def published_revision(self):
        return self.revisions.filter(is_published=True).order_by("-revision_number").first()


class AnswerPolicy(models.Model):
    """Versioned grading policy (spec 9.2/11.2) — authored, never auto-built."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    schema_version = models.PositiveIntegerField(default=1)
    version = models.PositiveIntegerField(default=1)
    payload = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"policy v{self.version} (schema {self.schema_version})"


class ExerciseRevision(models.Model):
    """Immutable content revision (spec 21.1): edits create a new revision."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE, related_name="revisions")
    revision_number = models.PositiveIntegerField(default=1)
    prompt = models.JSONField(default=dict, help_text="بار دادهٔ نمایش با schema_version")
    instructions_fa = models.TextField(blank=True)
    answer_policy = models.ForeignKey(AnswerPolicy, on_delete=models.PROTECT, related_name="revisions")
    is_published = models.BooleanField(default=False)
    is_suspended = models.BooleanField(default=False, help_text="تعلیق از جلسه‌های جدید (spec 9.2/22.1)")
    suspended_reason = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["exercise", "-revision_number"]
        constraints = [models.UniqueConstraint(fields=["exercise", "revision_number"], name="unique_revision_number_per_exercise")]

    def __str__(self) -> str:
        return f"{self.exercise} · r{self.revision_number}"


class RevisionOption(models.Model):
    """An MCQ option row. ``is_correct`` is an answer key — server-side only."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    revision = models.ForeignKey(ExerciseRevision, on_delete=models.CASCADE, related_name="options")
    order = models.PositiveIntegerField()
    content = models.JSONField(default=dict, help_text='{"de": "...", "fa": "..."}')
    is_correct = models.BooleanField(default=False)

    class Meta:
        ordering = ["order"]
        constraints = [models.UniqueConstraint(fields=["revision", "order"], name="unique_option_order_per_revision")]

    def __str__(self) -> str:
        return f"r{self.revision_id} option {self.order}"


class Hint(models.Model):
    revision = models.ForeignKey(ExerciseRevision, on_delete=models.CASCADE, related_name="hints")
    order = models.PositiveIntegerField()
    text_fa = models.TextField()

    class Meta:
        ordering = ["order"]
        constraints = [models.UniqueConstraint(fields=["revision", "order"], name="unique_hint_order_per_revision")]


class Rubric(models.Model):
    """Evaluation rubric for open answers (P1 writing/speaking; modelled now, used later)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE, related_name="rubrics")
    schema_version = models.PositiveIntegerField(default=1)
    version = models.PositiveIntegerField(default=1)
    criteria = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"rubric v{self.version}"


class LessonExercise(models.Model):
    class Stage(models.TextChoices):
        LEARN = "learn", "تمرین یادگیری"
        ASSESSMENT = "assessment", "آزمون پایان درس"

    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="exercises")
    exercise = models.ForeignKey(Exercise, on_delete=models.PROTECT, related_name="lesson_links")
    order = models.PositiveIntegerField()
    # Learning vs end-of-lesson assessment stage (spec 15): assessment items
    # are fresh, hint-free and reported per skill separately.
    stage = models.CharField(max_length=16, choices=Stage.choices, default=Stage.LEARN)

    class Meta:
        ordering = ["lesson", "order"]
        constraints = [
            models.UniqueConstraint(fields=["lesson", "order"], name="unique_exercise_order_per_lesson"),
            models.UniqueConstraint(fields=["lesson", "exercise"], name="unique_exercise_per_lesson"),
        ]
