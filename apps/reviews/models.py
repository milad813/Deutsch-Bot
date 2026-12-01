"""Review cards and review logs (spec 12).

A card is per user + target + retrieval direction — one shared state for all
skills is explicitly wrong. The scheduler algorithm/version is recorded on
the card; the Phase-A policy is a rule-based placeholder, never "FSRS".
"""
import uuid

from django.db import models

from apps.learning.models import ResultCategory


A1_GRAMMAR_SKILL = "a1_grammar"
A2_GRAMMAR_SKILL = "a2_grammar"
B1_GRAMMAR_SKILL = "b1_grammar"
GRAMMAR_SKILLS = (A1_GRAMMAR_SKILL, A2_GRAMMAR_SKILL, B1_GRAMMAR_SKILL)

_GRAMMAR_SKILLS_BY_LEVEL = {"A1": A1_GRAMMAR_SKILL, "A2": A2_GRAMMAR_SKILL, "B1": B1_GRAMMAR_SKILL}


def grammar_skill(level="A1"):
    return _GRAMMAR_SKILLS_BY_LEVEL.get(level, A1_GRAMMAR_SKILL)


class ReviewTargetType(models.TextChoices):
    SENSE = "sense", "معنی واژه"
    PHRASE = "phrase", "عبارت"
    OBJECTIVE = "objective", "هدف آموزشی"


class ReviewDirection(models.TextChoices):
    RECOGNITION = "recognition", "شناخت (آلمانی → فارسی)"
    PRODUCTION = "production", "تولید (فارسی → آلمانی)"


class ReviewCardState(models.TextChoices):
    NEW = "new", "جدید"
    LEARNING = "learning", "در یادگیری"
    REVIEW = "review", "در مرور"
    SUSPENDED = "suspended", "معلق"


class ReviewCard(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="review_cards")
    target_type = models.CharField(max_length=16, choices=ReviewTargetType.choices)
    target_id = models.UUIDField()
    direction = models.CharField(max_length=16, choices=ReviewDirection.choices)
    skill = models.CharField(max_length=16, default="vocabulary")
    state = models.CharField(max_length=16, choices=ReviewCardState.choices, default=ReviewCardState.NEW)
    due_at = models.DateTimeField(db_index=True)
    last_result = models.CharField(max_length=32, choices=ResultCategory.choices, blank=True)
    algorithm = models.CharField(max_length=64, default="rule_based")
    algorithm_version = models.CharField(max_length=32, default="v0")
    # Serialized py-fsrs card vector (schema_version + stability/difficulty/…).
    # None = card never reviewed under FSRS yet (scheduler init happens on
    # the first apply_result). Kept here so the engine can be swapped without
    # touching lesson content (spec 12.2).
    fsrs_state = models.JSONField(null=True, blank=True)
    suspended_reason = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["due_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "target_type", "target_id", "direction", "skill"],
                name="unique_review_card_per_target_direction",
            )
        ]
        indexes = [models.Index(fields=["user", "due_at"])]

    def __str__(self) -> str:
        return f"{self.user_id} · {self.target_type}:{self.target_id} · {self.direction} · due {self.due_at:%Y-%m-%d}"


class ReviewEvent(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    card = models.ForeignKey(ReviewCard, on_delete=models.CASCADE, related_name="events")
    attempt = models.ForeignKey("learning.Attempt", on_delete=models.SET_NULL, related_name="review_events", null=True, blank=True)
    result = models.CharField(max_length=32, choices=ResultCategory.choices)
    algorithm = models.CharField(max_length=64, blank=True)
    reviewed_at = models.DateTimeField(auto_now_add=True)
    due_before = models.DateTimeField(null=True, blank=True)
    due_after = models.DateTimeField(null=True, blank=True)
    # Card vector after this review (stability/difficulty/state) — makes every
    # schedule change reconstructible from the ledger (spec 16.2).
    state_after = models.JSONField(null=True, blank=True)

    class Meta:
        ordering = ["reviewed_at"]
        indexes = [models.Index(fields=["card", "reviewed_at"])]

    def __str__(self) -> str:
        return f"{self.card_id} → {self.result}"
