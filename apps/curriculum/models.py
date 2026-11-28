"""Curriculum: course → unit → lesson → objectives (spec 7.1)."""
import uuid

from django.core.exceptions import ValidationError
from django.db import models


class CEFRLevel(models.TextChoices):
    A1 = "A1", "A1"
    A2 = "A2", "A2"
    B1 = "B1", "B1"
    B2 = "B2", "B2"
    C1 = "C1", "C1"
    C2 = "C2", "C2"


class ContentStatus(models.TextChoices):
    DRAFT = "draft", "پیش‌نویس"
    IN_REVIEW = "in_review", "در بازبینی"
    APPROVED = "approved", "تأییدشده"
    PUBLISHED = "published", "منتشرشده"
    ARCHIVED = "archived", "آرشیو"


class Course(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    slug = models.SlugField(max_length=120, unique=True)
    title_fa = models.CharField(max_length=200)
    title_de = models.CharField(max_length=200, blank=True)
    level = models.CharField(max_length=8, choices=CEFRLevel.choices, default=CEFRLevel.A1)
    description_fa = models.TextField(blank=True)
    status = models.CharField(max_length=16, choices=ContentStatus.choices, default=ContentStatus.DRAFT)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["title_fa"]

    def __str__(self) -> str:
        return self.title_fa

    @property
    def is_published(self) -> bool:
        return self.status == ContentStatus.PUBLISHED


class Unit(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="units")
    title_fa = models.CharField(max_length=200)
    title_de = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField()
    summary_fa = models.TextField(blank=True)

    class Meta:
        ordering = ["course__title_fa", "order"]
        constraints = [models.UniqueConstraint(fields=["course", "order"], name="unique_unit_order_per_course")]

    def __str__(self) -> str:
        return f"{self.course} · {self.title_fa}"


class LearningObjective(models.Model):
    """A measurable, communicative objective (spec 7.1)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.SlugField(max_length=120, unique=True)
    description_fa = models.TextField()
    descriptor_ref = models.CharField(max_length=200, blank=True, help_text="ارجاع descriptor CEFR در صورت وجود")

    def __str__(self) -> str:
        return self.code


class Lesson(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    unit = models.ForeignKey(Unit, on_delete=models.CASCADE, related_name="lessons")
    slug = models.SlugField(max_length=140, unique=True)
    title_fa = models.CharField(max_length=200)
    title_de = models.CharField(max_length=200, blank=True)
    level = models.CharField(max_length=8, choices=CEFRLevel.choices, default=CEFRLevel.A1)
    topic = models.CharField(max_length=120, blank=True)
    estimated_minutes = models.PositiveIntegerField(default=15)
    status = models.CharField(max_length=16, choices=ContentStatus.choices, default=ContentStatus.DRAFT)
    version = models.PositiveIntegerField(default=1)
    summary_fa = models.TextField(blank=True)
    source = models.CharField(max_length=200, blank=True)
    license = models.CharField(max_length=120, blank=True)
    changelog = models.TextField(blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objectives = models.ManyToManyField(LearningObjective, through="LessonObjective", related_name="lessons")

    class Meta:
        ordering = ["unit__order", "title_fa"]

    def __str__(self) -> str:
        return self.title_fa

    @property
    def is_published(self) -> bool:
        return self.status == ContentStatus.PUBLISHED


class LessonObjective(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="lesson_objectives")
    objective = models.ForeignKey(LearningObjective, on_delete=models.PROTECT, related_name="lesson_objectives")
    order = models.PositiveIntegerField()

    class Meta:
        ordering = ["lesson", "order"]
        constraints = [
            models.UniqueConstraint(fields=["lesson", "objective"], name="unique_objective_per_lesson"),
            models.UniqueConstraint(fields=["lesson", "order"], name="unique_objective_order_per_lesson"),
        ]


class Prerequisite(models.Model):
    """Soft prerequisite (spec 7.1): never a hard lock on every lesson."""

    KIND_SOFT = "soft"
    KIND_RECOMMENDED = "recommended"

    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="prerequisites")
    required = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="dependents")
    kind = models.CharField(max_length=16, default=KIND_SOFT)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["lesson", "required"], name="unique_prerequisite_pair")]

    def clean(self) -> None:
        if self.lesson_id and self.required_id and self.lesson_id == self.required_id:
            raise ValidationError("درس نمی‌تواند پیش‌نیاز خودش باشد.")


class BeatType(models.TextChoices):
    """Ordered teaching beats of one night (plan §5)."""

    TEACH = "teach", "کارت آموزش"
    INPUT = "input", "ورودی"
    DRILL = "drill", "تمرین هدایت‌شده"
    PRODUCTION = "production", "تولید"
    ASSESSMENT = "assessment", "ارزیابی"
    WRAP = "wrap", "جمع‌بندی"


class LessonNight(models.Model):
    """One 60-minute night of a Starten-Wir Lektion (plan §4)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="nights")
    number = models.PositiveSmallIntegerField()
    title_fa = models.CharField(max_length=200)
    title_de = models.CharField(max_length=200, blank=True)
    focus_fa = models.CharField(max_length=200, blank=True)
    summary_fa = models.TextField(blank=True)
    estimated_minutes = models.PositiveIntegerField(default=60)
    homework = models.JSONField(default=list, blank=True, help_text="تکلیف ۲۰ دقیقه‌ای: مرور واژه + تمرین Workbook")
    source_refs = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["lesson", "number"]
        constraints = [
            models.UniqueConstraint(fields=["lesson", "number"], name="unique_night_number_per_lesson"),
        ]

    def __str__(self) -> str:
        return f"{self.lesson} · شب {self.number}"


class LessonBeat(models.Model):
    """A single block inside a night. Content lives here; answers never do."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    night = models.ForeignKey(LessonNight, on_delete=models.CASCADE, related_name="beats")
    order = models.PositiveIntegerField()
    beat_type = models.CharField(max_length=16, choices=BeatType.choices)
    stable_key = models.SlugField(max_length=120)
    payload = models.JSONField(default=dict, help_text="محتوای نمایش؛ هرگز کلید پاسخ تمرین‌ها")
    exercise_keys = models.JSONField(default=list, blank=True, help_text="کلیدهای پایدار تمرین‌ها (Exercise.source)")
    media_refs = models.JSONField(default=list, blank=True)
    source_refs = models.JSONField(default=list, blank=True)
    estimated_minutes = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["night", "order"]
        constraints = [
            models.UniqueConstraint(fields=["night", "order"], name="unique_beat_order_per_night"),
            models.UniqueConstraint(fields=["night", "stable_key"], name="unique_beat_key_per_night"),
        ]

    def __str__(self) -> str:
        return f"{self.night_id} · {self.order} · {self.beat_type}"
