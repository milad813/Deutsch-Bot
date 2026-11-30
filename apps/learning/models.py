"""Learning sessions: session → activities → presentations → attempts (spec 10, 21).

Learning truth lives here and in reviews/mistakes projections derived from
attempts. State transitions happen only through command services with
optimistic locking (``state_version``).
"""
import uuid

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from apps.content.models import Lexeme, Phrase
from apps.curriculum.models import Lesson
from apps.exercises.models import Exercise, ExerciseRevision


class SessionMode(models.TextChoices):
    LESSON = "lesson", "درس"
    REVIEW = "review", "مرور"
    REMEDIATION = "remediation", "ترمیم خطا"
    PRACTICE = "practice", "تمرین بیشتر"
    A1_COURSE = "a1_course", "دورهٔ A1"


class SessionState(models.TextChoices):
    PLANNED = "planned", "برنامه‌ریزی‌شده"
    ACTIVE = "active", "فعال"
    PAUSED = "paused", "متوقف"
    COMPLETED = "completed", "تمام‌شده"
    ABANDONED = "abandoned", "رهاشده"


class ActivityKind(models.TextChoices):
    OBJECTIVES_INTRO = "objectives_intro", "اهداف درس"
    TEACH_CARD = "teach_card", "کارت آموزش"
    REVIEW_WARMUP_ITEM = "review_warmup_item", "مرور موعددار ابتدای جلسه"
    DIALOG_READING = "dialog_reading", "خواندن گفت‌وگو"
    VOCAB_INTRO = "vocab_intro", "معرفی واژه"
    EXERCISE = "exercise", "تمرین"
    ASSESSMENT_ITEM = "assessment_item", "آزمون پایان درس"
    SUMMARY = "summary", "جمع‌بندی"


class ActivityState(models.TextChoices):
    READY = "ready", "آماده"
    PRESENTED = "presented", "نمایش‌داده‌شده"
    SUBMITTED = "submitted", "ارسال‌شده"
    EVALUATED = "evaluated", "ارزیابی‌شده"
    FEEDBACK_SHOWN = "feedback_shown", "بازخورد دیده‌شده"
    COMPLETED = "completed", "تمام"
    SKIPPED = "skipped", "ردشده"
    UNAVAILABLE = "unavailable", "در دسترس نیست"


class ResultCategory(models.TextChoices):
    """Result categories are not a boolean (spec 11.1)."""

    CORRECT_INDEPENDENT = "correct_independent", "درست — مستقل"
    CORRECT_ASSISTED = "correct_assisted", "درست — با کمک"
    PARTIALLY_CORRECT = "partially_correct", "تا حدی درست"
    INCORRECT = "incorrect", "غلط"
    SKIPPED = "skipped", "بدون پاسخ"
    REVEALED = "revealed", "با نمایش پاسخ"
    INVALID_CONTENT = "invalid_content", "محتوای نامعتبر"
    UNAVAILABLE = "unavailable", "در دسترس نیست"
    PENDING_EVALUATION = "pending_evaluation", "در انتظار ارزیابی"


OBSERVATION_KINDS = {
    ActivityKind.OBJECTIVES_INTRO,
    ActivityKind.TEACH_CARD,
    ActivityKind.DIALOG_READING,
    ActivityKind.VOCAB_INTRO,
}


class LearningSession(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="sessions")
    lesson = models.ForeignKey(Lesson, on_delete=models.PROTECT, related_name="sessions", null=True, blank=True)
    mode = models.CharField(max_length=16, choices=SessionMode.choices, default=SessionMode.LESSON)
    night_number = models.PositiveSmallIntegerField(null=True, blank=True, help_text="شمارهٔ شب Starten-Wir داخل همین Lektion")
    state = models.CharField(max_length=16, choices=SessionState.choices, default=SessionState.PLANNED)
    study_key = models.CharField(max_length=180, blank=True)
    study_title = models.CharField(max_length=200, blank=True)
    time_budget_minutes = models.PositiveIntegerField(default=15)
    state_version = models.PositiveIntegerField(default=1)
    current_activity = models.ForeignKey(
        "learning.SessionActivity", on_delete=models.SET_NULL, related_name="+", null=True, blank=True
    )
    started_at = models.DateTimeField(null=True, blank=True)
    last_active_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "state"]),
            models.Index(fields=["user", "mode", "state"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "study_key"],
                condition=models.Q(mode="a1_course", state__in=["active", "paused"]),
                name="unique_open_a1_study_key",
            ),
            # At most one open session per user per lesson / flow mode: two
            # concurrent POSTs cannot create parallel sessions (the service
            # still needs the IntegrityError → re-fetch dance for the
            # "no row existed to lock" race).
            models.UniqueConstraint(
                fields=["user", "lesson"],
                condition=models.Q(mode="lesson", state__in=["active", "paused"]),
                name="unique_open_lesson_session_per_user_lesson",
            ),
            models.UniqueConstraint(
                fields=["user"],
                condition=models.Q(mode__in=["review", "remediation"], state__in=["active", "paused"]),
                name="unique_open_flow_session_per_user",
            ),
            models.UniqueConstraint(
                fields=["user", "lesson", "night_number"],
                condition=models.Q(mode="practice", state__in=["active", "paused"]),
                name="unique_open_extra_practice_per_night",
            ),
        ]

    def __str__(self) -> str:
        return f"session {self.id} ({self.mode}/{self.state})"

    def clean(self) -> None:
        if self.mode == SessionMode.LESSON and self.lesson_id is None:
            raise ValidationError("جلسهٔ درس باید به یک درس متصل باشد.")


class HomeworkCompletion(models.Model):
    """A lightweight completion record for the separate 20-minute workbook task."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="homework_completions")
    lesson = models.ForeignKey("curriculum.Lesson", on_delete=models.CASCADE, related_name="homework_completions")
    night_number = models.PositiveSmallIntegerField()
    completed_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-completed_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "lesson", "night_number"],
                name="unique_homework_completion_per_user_night",
            )
        ]

    def __str__(self) -> str:
        return f"{self.user} · {self.lesson} · night {self.night_number}"


class SessionActivity(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(LearningSession, on_delete=models.CASCADE, related_name="activities")
    order = models.PositiveIntegerField()
    kind = models.CharField(max_length=32, choices=ActivityKind.choices)
    exercise = models.ForeignKey(Exercise, on_delete=models.PROTECT, related_name="session_activities", null=True, blank=True)
    revision = models.ForeignKey(ExerciseRevision, on_delete=models.PROTECT, related_name="session_activities", null=True, blank=True)
    lexeme = models.ForeignKey(Lexeme, on_delete=models.PROTECT, related_name="session_activities", null=True, blank=True)
    phrase = models.ForeignKey(Phrase, on_delete=models.PROTECT, related_name="session_activities", null=True, blank=True)
    payload = models.JSONField(default=dict, help_text="محتوای نمایش فعالیت‌های غیرتمرینی (snapshot در شروع جلسه)")
    state = models.CharField(max_length=16, choices=ActivityState.choices, default=ActivityState.READY)
    result = models.CharField(max_length=32, choices=ResultCategory.choices, blank=True)
    presented_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    card = models.ForeignKey("reviews.ReviewCard", on_delete=models.SET_NULL, related_name="session_activities", null=True, blank=True)

    class Meta:
        ordering = ["session", "order"]
        constraints = [
            models.UniqueConstraint(fields=["session", "order"], name="unique_activity_order_per_session"),
            models.CheckConstraint(
                condition=~models.Q(lexeme__isnull=False, phrase__isnull=False),
                name="vocab_intro_activity_is_lexeme_or_phrase",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.session_id} · {self.order} · {self.kind}"


class Presentation(models.Model):
    """One showing of an item (spec 11.1): re-presenting creates a new row."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    activity = models.ForeignKey(SessionActivity, on_delete=models.CASCADE, related_name="presentations")
    revision = models.ForeignKey(ExerciseRevision, on_delete=models.PROTECT, related_name="presentations", null=True, blank=True)
    rendered = models.JSONField(default=dict, help_text="ترتیب نمایش ثابت برای این بازنمایش (شافل در لحظهٔ present)")
    is_open = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            # Only one open presentation per activity: two tabs cannot create
            # two independent answer windows for the same showing (AC11).
            models.UniqueConstraint(fields=["activity"], condition=models.Q(is_open=True), name="unique_open_presentation_per_activity"),
        ]

    def __str__(self) -> str:
        return f"presentation {self.id} (open={self.is_open})"


class Attempt(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="attempts")
    session = models.ForeignKey(LearningSession, on_delete=models.CASCADE, related_name="attempts")
    activity = models.ForeignKey(SessionActivity, on_delete=models.CASCADE, related_name="attempts")
    presentation = models.OneToOneField(Presentation, on_delete=models.PROTECT, related_name="attempt")
    idempotency_key = models.CharField(max_length=64)
    answer = models.JSONField(default=dict, help_text="دادهٔ پاسخ؛ دسترسی محدود به صاحب حساب")
    help_flags = models.JSONField(default=dict)
    source = models.CharField(max_length=16, default="web")
    state = models.CharField(max_length=16, default="evaluated")
    submitted_at = models.DateTimeField(null=True, blank=True, db_index=True)
    received_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["received_at"]
        constraints = [
            # Same idempotency key within a session → same result or conflict (AC09/AC10).
            models.UniqueConstraint(fields=["session", "idempotency_key"], name="unique_idempotency_key_per_session"),
        ]
        indexes = [models.Index(fields=["user", "submitted_at"])]

    def __str__(self) -> str:
        return f"attempt {self.id}"


class AttemptEvaluation(models.Model):
    """Immutable evaluation (spec 21.1): regrade creates a new record in Phase B."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    attempt = models.OneToOneField(Attempt, on_delete=models.CASCADE, related_name="evaluation")
    result = models.CharField(max_length=32, choices=ResultCategory.choices)
    dimensions = models.JSONField(default=list)
    feedback = models.JSONField(default=dict)
    evaluator = models.CharField(max_length=64, default="rule_v0")
    policy_version = models.CharField(max_length=64, blank=True)
    evaluated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["evaluated_at"]

    def __str__(self) -> str:
        return f"{self.attempt_id} → {self.result}"


class ActivityEvent(models.Model):
    """Flow events and observations — e.g. 'آماده‌ام' is an observation, never a
    correct answer (spec 10.3 / AC02)."""

    KIND_OBSERVATION = "observation"
    KIND_FLOW = "flow"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="activity_events")
    session = models.ForeignKey(LearningSession, on_delete=models.SET_NULL, related_name="events", null=True, blank=True)
    activity = models.ForeignKey(SessionActivity, on_delete=models.SET_NULL, related_name="events", null=True, blank=True)
    kind = models.CharField(max_length=16, choices=[(KIND_OBSERVATION, "مشاهده"), (KIND_FLOW, "جریان")])
    event_type = models.CharField(max_length=64)
    payload = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        indexes = [
            models.Index(fields=["user", "event_type", "created_at"]),
            models.Index(fields=["session", "kind"]),
        ]

    def __str__(self) -> str:
        return f"{self.user_id} · {self.event_type}"


class ExamRun(models.Model):
    """A timed mini-mock exam run attached to one review session (Goethe-style)."""

    class Status(models.TextChoices):
        ACTIVE = "active", "فعال"
        SUBMITTED = "submitted", "ارسال‌شده"
        EXPIRED = "expired", "پایان‌یافتهٔ زمانی"
        ABANDONED = "abandoned", "رهاشده"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.OneToOneField(LearningSession, on_delete=models.CASCADE, related_name="exam_run")
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="exam_runs")
    blueprint_key = models.CharField(max_length=64, default="a1-mini-mock-v1")
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.ACTIVE)
    started_at = models.DateTimeField()
    deadline_at = models.DateTimeField()
    submitted_at = models.DateTimeField(null=True, blank=True)
    total_points = models.DecimalField(max_digits=5, decimal_places=1, default=0)
    pass_points = models.PositiveSmallIntegerField(default=60)
    passed = models.BooleanField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["user", "status"])]

    def __str__(self) -> str:
        return f"exam {self.id} ({self.status})"


class ExamSection(models.Model):
    """One timed section of an exam run; absolute deadlines, never paused."""

    class Status(models.TextChoices):
        ACTIVE = "active", "فعال"
        SUBMITTED = "submitted", "ارسال‌شده"
        EXPIRED = "expired", "پایان‌یافتهٔ زمانی"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    run = models.ForeignKey(ExamRun, on_delete=models.CASCADE, related_name="sections")
    key = models.CharField(max_length=16)
    order = models.PositiveSmallIntegerField()
    points_max = models.DecimalField(max_digits=5, decimal_places=1, default=0)
    starts_at = models.DateTimeField()
    deadline_at = models.DateTimeField()
    submitted_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.ACTIVE)
    item_count = models.PositiveSmallIntegerField(default=0)
    correct_count = models.PositiveSmallIntegerField(default=0)
    points_earned = models.DecimalField(max_digits=5, decimal_places=1, default=0)
    detail = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["run", "order"]
        constraints = [
            models.UniqueConstraint(fields=["run", "key"], name="unique_exam_section_key_per_run"),
            models.UniqueConstraint(fields=["run", "order"], name="unique_exam_section_order_per_run"),
        ]

    def __str__(self) -> str:
        return f"{self.run_id} · {self.key}"


class GoetheSampleResult(models.Model):
    """The learner's results from the external adult practice set 1."""

    user = models.OneToOneField("accounts.User", on_delete=models.CASCADE, related_name="goethe_sample_result")
    listening = models.PositiveSmallIntegerField(null=True, blank=True)
    reading = models.PositiveSmallIntegerField(null=True, blank=True)
    writing = models.PositiveSmallIntegerField(null=True, blank=True)
    speaking = models.PositiveSmallIntegerField(null=True, blank=True)
    everyday_tasks = models.JSONField(default=list, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
