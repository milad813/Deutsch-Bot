"""py-fsrs adapter — the versioned boundary to the FSRS engine (spec 12.2).

Everything the rest of the codebase knows about FSRS lives here:
- the exact library version is recorded on every card and event,
- result categories map to FSRS ratings through a versioned policy mapping,
- the serialized card vector is stored on the card so a future engine swap
  does not rewrite lesson content or history.

No code outside this module imports ``fsrs``.
"""
import dataclasses
from datetime import timedelta

import fsrs
from fsrs import Card, Rating, Scheduler, State

from django.conf import settings
from django.utils import timezone

from apps.learning.models import ResultCategory

from .models import ReviewCard, ReviewCardState, ReviewEvent

ALGORITHM = "fsrs"
STATE_SCHEMA_VERSION = 1

_POLICY = settings.REVIEW_SCHEDULER_POLICY


def engine_label() -> str:
    return f"{ALGORITHM}:{_POLICY['version']}"


def _scheduler() -> Scheduler:
    return Scheduler(
        desired_retention=_POLICY["desired_retention"],
        enable_fuzzing=_POLICY["enable_fuzzing"],
    )


def _rating_for(result: str) -> Rating:
    name = _POLICY["rating_map"].get(result, "Again")
    return Rating[name]


def _deserialize(card: ReviewCard) -> Card:
    state = card.fsrs_state or {}
    if state.get("schema_version") != STATE_SCHEMA_VERSION:
        # Unknown/legacy vector: start a fresh FSRS card. The ReviewEvent
        # ledger keeps the history; nothing is silently rewritten.
        return Card()
    fields = {f.name for f in dataclasses.fields(Card)}
    kwargs = {k: v for k, v in state.get("card", {}).items() if k in fields}
    if "state" in kwargs:
        kwargs["state"] = State(int(kwargs["state"]))
    if "due" in kwargs:
        kwargs["due"] = _parse_dt(kwargs["due"])
    if "last_review" in kwargs and kwargs["last_review"] is not None:
        kwargs["last_review"] = _parse_dt(kwargs["last_review"])
    card_obj = Card()
    for k, v in kwargs.items():
        setattr(card_obj, k, v)
    return card_obj


def _parse_dt(value):
    from django.utils.dateparse import parse_datetime

    parsed = parse_datetime(value) if isinstance(value, str) else value
    if parsed is None:
        return timezone.now()
    if timezone.is_naive(parsed):
        parsed = timezone.make_aware(parsed)
    return parsed


def _serialize(card_obj: Card) -> dict:
    data = dataclasses.asdict(card_obj)
    data["state"] = int(card_obj.state.value)  # enum → int for JSON
    data["due"] = card_obj.due.isoformat()
    data["last_review"] = card_obj.last_review.isoformat() if card_obj.last_review else None
    return {"schema_version": STATE_SCHEMA_VERSION, "engine": _POLICY["version"], "card": data}


def _card_state_label(fsrs_state: int) -> str:
    from fsrs import State

    return {
        State.Learning: ReviewCardState.LEARNING,
        State.Review: ReviewCardState.REVIEW,
        State.Relearning: ReviewCardState.LEARNING,
    }.get(fsrs_state, ReviewCardState.LEARNING)


def apply_result(card: ReviewCard, result: str, *, attempt=None, now=None) -> ReviewCard:
    """One graded attempt → log + FSRS reschedule, in the caller's transaction.

    Duplicates cannot double-apply: callers reach this only through the
    idempotent attempt path (AC09/AC10).
    """
    now = now or timezone.now()
    scheduler = _scheduler()
    fsrs_card = _deserialize(card)
    due_before = card.due_at
    fsrs_card, review_log = scheduler.review_card(fsrs_card, _rating_for(result), review_datetime=now)

    card.fsrs_state = _serialize(fsrs_card)
    card.due_at = fsrs_card.due
    card.last_result = result
    card.state = _card_state_label(fsrs_card.state)
    card.algorithm = ALGORITHM
    card.algorithm_version = _POLICY["version"]
    card.save(update_fields=["fsrs_state", "due_at", "last_result", "state", "algorithm", "algorithm_version", "updated_at"])
    ReviewEvent.objects.create(
        card=card,
        attempt=attempt,
        result=result,
        algorithm=engine_label(),
        due_before=due_before,
        due_after=card.due_at,
        state_after={
            "schema_version": STATE_SCHEMA_VERSION,
            "stability": fsrs_card.stability,
            "difficulty": fsrs_card.difficulty,
            "state": str(fsrs_card.state),
            "due": card.due_at.isoformat(),
            "rating_policy": _POLICY["rating_map_version"],
        },
    )
    return card


def new_card_due(*, now=None):
    """First due date for a freshly generated card (product decision, not
    FSRS output): the lesson's vocabulary rests one day before first review."""
    now = now or timezone.now()
    return now + timedelta(days=_POLICY["first_interval_days"])
