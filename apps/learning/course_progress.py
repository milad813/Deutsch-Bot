"""Course progress policy and batched ledger adapter.

This module is the single owner of the course-progress decision:

* **coverage**  — what the learner has been shown / practised (activity)
* **achievement** — objectives demonstrated in a completed checkpoint
* **retention** — eligible unseen delayed probe outcomes per interval
* **review due** — FSRS due cards or pending delayed probes (state, not mastery)

Pure policy functions (``ProgressPolicy``, ``evaluate_checkpoint``,
``objective_state``, ``summarize``) touch no database and take an injectable
``now``. The batched adapter (``lesson_progress`` / ``lesson_evidence``) reads
the immutable attempt ledger and never trusts client-supplied correctness,
timing or target identity.

Evidence fields and their source
--------------------------------
learner        ``Attempt.user_id`` (server session owner)
course/lesson  ``Attempt.session.lesson.unit.course/slug``
objective      server ``SessionActivity.payload["a1_checkpoint"]["objective"]``
               (resolved to a scoped ``LearningObjective`` code)
target         ``payload["a1_target"]`` / ``payload["a1_word"]`` (server authored)
skill          ``SessionActivity.exercise.skill``
response_mode  ``SessionActivity.exercise.kind`` (four-option cloze/choice,
               listening choice, constrained construction, ...)
family/context authored ``a1_checkpoint.family/context`` on the frozen activity
revision       ``Presentation.revision_id`` / ``Attempt.presentation.revision``
presentation   ``Attempt.presentation_id`` (stable showing identity)
result         ``AttemptEvaluation.result`` (server grading only)
help           ``Attempt.help_flags`` (server validated effective flags)
sequence       ``SessionActivity.order`` (immutable attempt ordering)
purpose        authored ``a1_checkpoint.purpose``: practice / checkpoint /
               probe / repair / teaching
timestamps     ``Attempt.submitted_at`` (server UTC clock)
delivery_mode  ``Attempt.source`` (web / offline replay)
policy         ``a1_checkpoint.policy_version`` (see ``POLICY_VERSION``)

Legacy attempts that lack the checkpoint metadata still contribute historical
coverage (the old vocabulary/grammar aggregates) but never achievement,
demonstration or retention.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta

POLICY_VERSION = "course-progress-v1"

CORRECT = "correct_independent"
ASSISTED = "correct_assisted"
PARTIAL = "partially_correct"
INCORRECT = "incorrect"
REVEALED = "revealed"
SKIPPED = "skipped"
UNAVAILABLE = "unavailable"
PENDING = "pending_evaluation"
INVALID = "invalid_content"

HELP_FLAGS = ("hint", "revealed", "transcript_shown")

PURPOSE_TEACHING = "teaching"
PURPOSE_PRACTICE = "practice"
PURPOSE_CHECKPOINT = "checkpoint"
PURPOSE_PROBE = "probe"
PURPOSE_REPAIR = "repair"

# Evidence is attributed to what the response actually shows, never to every
# skill of the vocabulary item. Four-option items are recognition-level
# evidence; constrained construction is separate and tapping is not speech.
RESPONSE_MODE_SKILLS = {
    "cloze_choice": "contextual_choice",
    "recognition_meaning": "recognition",
    "listening_choice": "listening_comprehension",
    "reading_question": "reading_comprehension",
    "reorder": "constrained_construction",
    "guided_production": "constrained_construction",
    "transform": "constrained_construction",
    "error_correction": "editing",
    "cloze_typed": "constrained_construction",
    "typed_recall": "free_production",
    "free_writing": "free_writing",
}


@dataclass(frozen=True)
class ProgressPolicy:
    """Versioned pilot defaults — not validated learning-science cutoffs."""

    version: str = POLICY_VERSION
    checkpoint_size: int = 4
    min_correct: int = 3
    min_contexts: int = 2
    require_transfer: bool = True
    # (label, start offset, end offset) measured from first demonstration.
    delayed_windows: tuple = (
        ("1d", timedelta(hours=24), timedelta(hours=72)),
        ("7d", timedelta(hours=168), timedelta(hours=240)),
    )
    # More than this many failed first responses inside a checkpoint = recovery.
    support_below_correct: int = 3


POLICY = ProgressPolicy()


@dataclass(frozen=True)
class Evidence:
    """One server-resolved response (or teaching confirmation)."""

    learner: str = ""
    course: str = ""
    lesson: str = ""
    objective: str = ""
    target: str = ""
    skill: str = ""
    response_mode: str = ""
    family: str = ""
    context: str = ""
    revision: str = ""
    presentation: str = ""
    result: str = ""
    help: tuple = ()
    sequence: int = 0
    purpose: str = PURPOSE_PRACTICE
    checkpoint: str = ""
    checkpoint_size: int = 0
    transfer: bool = False
    unseen: bool = True
    delivered_at: datetime | None = None
    delivery_mode: str = ""
    policy_version: str = POLICY_VERSION

    def is_response(self) -> bool:
        return self.result not in ("", None)

    def has_help(self) -> bool:
        return bool(self.help)

    def unassisted_first(self) -> bool:
        return self.result == CORRECT and not self.help


@dataclass
class CheckpointVerdict:
    checkpoint: str = ""
    declared_size: int = 0
    answered: int = 0
    correct: int = 0
    contexts: int = 0
    transfer_correct: bool = False
    complete: bool = False
    passed: bool = False
    unassessed: bool = False


@dataclass
class ObjectiveState:
    objective: str
    seen: bool = False
    practicing: bool = False
    demonstrated: bool = False
    needs_support: bool = False
    review_due: bool = False
    checkpoints: list = field(default_factory=list)
    retained: dict = field(default_factory=dict)
    counts: dict = field(default_factory=dict)

    def as_dict(self) -> dict:
        return {
            "objective": self.objective,
            "seen": self.seen,
            "practicing": self.practicing,
            "demonstrated": self.demonstrated,
            "needs_support": self.needs_support,
            "review_due": self.review_due,
            "checkpoints": [vars(item) for item in self.checkpoints],
            "retained": self.retained,
            "counts": self.counts,
        }


def first_responses(evidence) -> list:
    """Keep the first recorded response per stable presentation identity.

    Rows without any presentation/revision identity cannot be deduplicated by
    identity; they are kept (in sequence order) but can never count as
    checkpoint evidence because checkpoint rows require a checkpoint id.
    """
    ordered = sorted(
        evidence,
        key=lambda row: (row.sequence, row.delivered_at or datetime.min.replace(tzinfo=None)),
    )
    first = {}
    for index, row in enumerate(ordered):
        identity = row.presentation or row.revision or f"anonymous:{index}"
        if identity not in first:
            first[identity] = row
    return list(first.values())


def evaluate_checkpoint(rows, *, policy: ProgressPolicy = POLICY,
                        declared_size: int | None = None) -> CheckpointVerdict:
    """Evaluate one declared checkpoint with a fixed denominator.

    * all ``checkpoint_size`` responses must exist (missing/skip → unassessed),
    * wrong first responses are failures (a later repair never replaces them),
    * correct first responses count only when unassisted,
    * at least ``min_contexts`` distinct successful contexts,
    * one correct unseen transfer item.
    """
    points = [row for row in rows if row.purpose == PURPOSE_CHECKPOINT]
    size = declared_size or (max((row.checkpoint_size for row in points), default=0) or policy.checkpoint_size)
    verdict = CheckpointVerdict(checkpoint=points[0].checkpoint if points else "",
                                declared_size=size, unassessed=size == 0)
    if verdict.unassessed:
        return verdict
    responses = first_responses(points)
    verdict.answered = sum(row.is_response() for row in responses)
    # A missing / unavailable / skipped item cannot be silently dropped.
    incomplete = verdict.answered < size or verdict.answered > size
    # A skipped/unavailable item is still a recorded response (it does not
    # earn success) and the fixed denominator is preserved; when replacement
    # is impossible the item is unassessed rather than silently dropped.
    no_evidence = [row for row in responses
                   if row.result in {SKIPPED, UNAVAILABLE, REVEALED, ASSISTED}]
    verdict.complete = not incomplete and bool(responses)
    verdict.unassessed = bool(incomplete) or (
        verdict.complete and len(no_evidence) >= size
    )
    good = [row for row in responses if row.unassisted_first()]
    verdict.correct = len(good)
    verdict.contexts = len({row.context or row.family or row.revision for row in good})
    verdict.transfer_correct = any(row.transfer and row.unseen and row.unassisted_first() for row in responses)
    verdict.passed = (
        verdict.complete
        and verdict.correct >= policy.min_correct
        and verdict.contexts >= policy.min_contexts
        and (verdict.transfer_correct or not policy.require_transfer)
    )
    return verdict


def _anchor(rows, objective: str, policy: ProgressPolicy):
    """Earliest passed checkpoint (first demonstration) anchors delayed windows."""
    grouped = defaultdict(list)
    for row in rows:
        if row.objective == objective and row.purpose == PURPOSE_CHECKPOINT and row.checkpoint:
            grouped[row.checkpoint].append(row)
    anchors = []
    for items in grouped.values():
        if evaluate_checkpoint(items, policy=policy).passed:
            times = [row.delivered_at for row in items if row.delivered_at]
            if times:
                anchors.append(max(times))
    return min(anchors) if anchors else None


def _delayed(rows, objective: str, policy: ProgressPolicy, anchor, now):
    """Per-window delayed probe summary (measured, not FSRS prediction)."""
    probes = first_responses([
        row for row in rows
        if row.objective == objective and row.purpose == PURPOSE_PROBE
    ])
    result = {}
    for label, start, end in policy.delayed_windows:
        window = {
            "label": label, "eligible": 0, "successes": 0, "due": 0, "pending": False,
            "missed": 0, "assisted": 0, "unavailable": 0, "late": 0,
            "window_start": None, "window_end": None,
        }
        if anchor is None:
            result[label] = window
            continue
        start_at, end_at = anchor + start, anchor + end
        window["window_start"] = start_at.isoformat()
        window["window_end"] = end_at.isoformat()
        answered = [row for row in probes
                    if row.delivered_at and row.delivered_at >= start_at]
        inside = [row for row in answered if row.delivered_at < end_at]
        late = [row for row in answered if row.delivered_at >= end_at]
        # The first eligible probe inside the window is the measured response.
        eligible = [row for row in inside if row.unseen and not row.help and row.result not in {SKIPPED, UNAVAILABLE, REVEALED}]
        first_eligible = first_responses(eligible)
        window["eligible"] = len(first_eligible)
        window["successes"] = sum(row.result == CORRECT for row in first_eligible)
        window["missed"] = sum(row.result == INCORRECT for row in first_eligible)
        window["assisted"] = sum(row.result == ASSISTED or bool(row.help) for row in inside
                                 if row.result in {CORRECT, ASSISTED})
        window["unavailable"] = sum(row.result == UNAVAILABLE for row in inside)
        window["late"] = len(first_responses(late))
        if now < start_at:
            window["pending"] = True
        elif now < end_at and not first_eligible:
            window["due"] = 1
        result[label] = window
    return result


def objective_state(rows, objective: str, *, policy: ProgressPolicy = POLICY,
                    now: datetime | None = None, review_due: bool = False) -> ObjectiveState:
    """Pure per-objective state resolution (only this objective's evidence)."""
    now = now or datetime.min.replace(tzinfo=None)
    rows = [row for row in rows if row.objective == objective]
    state = ObjectiveState(objective=objective, review_due=review_due)
    state.seen = any(row.purpose == PURPOSE_TEACHING for row in rows)
    responses = first_responses([row for row in rows if row.is_response()])

    grouped = defaultdict(list)
    for row in responses:
        if row.purpose == PURPOSE_CHECKPOINT and row.checkpoint:
            grouped[row.checkpoint].append(row)
    checkpoints = []
    for name, items in grouped.items():
        checkpoints.append(evaluate_checkpoint(items, policy=policy))
    checkpoints.sort(key=lambda item: item.checkpoint)
    state.checkpoints = checkpoints
    state.demonstrated = any(item.passed for item in checkpoints)

    latest_failed = bool(checkpoints) and not checkpoints[-1].passed and checkpoints[-1].complete
    anchor = _anchor(rows, objective, policy)
    delayed = _delayed(rows, objective, policy, anchor, now.normalize() if hasattr(now, "normalize") else now)
    delayed_failure = any(
        window["missed"] > window["successes"] for window in delayed.values()
    )
    state.retained = delayed
    # Needs support = failed checkpoint or latest eligible delayed failure.
    # Ordinary practice mistakes do not put the objective into recovery.
    state.needs_support = latest_failed or delayed_failure
    state.practicing = bool(responses) and not state.demonstrated and not state.needs_support
    state.counts = {
        "responses": len(responses),
        "unassisted_correct": sum(row.unassisted_first() for row in responses),
        "assisted": sum(row.result == ASSISTED or (row.result == CORRECT and bool(row.help)) for row in responses),
        "incorrect": sum(row.result == INCORRECT for row in responses),
        "revealed": sum(row.result == REVEALED for row in responses),
        "skipped": sum(row.result == SKIPPED for row in responses),
        "unavailable": sum(row.result == UNAVAILABLE for row in responses),
        "repairs": sum(row.purpose == PURPOSE_REPAIR for row in rows),
    }
    return state


def summarize(rows, objectives, *, policy: ProgressPolicy = POLICY,
              now: datetime | None = None, review_due=None) -> dict:
    """Aggregate objective states and delayed-probe reporting.

    ``review_due`` may be a mapping objective -> bool from the scheduler; it is
    shown separately and never changes demonstrated history.
    """
    review_due = review_due or {}
    states = {
        objective: objective_state(rows, objective, policy=policy, now=now,
                                   review_due=bool(review_due.get(objective, False)))
        for objective in objectives
    }
    delayed = {}
    for label, _start, _end in policy.delayed_windows:
        windows = [state.retained.get(label, {}) for state in states.values()]
        delayed[label] = {
            "eligible": sum(w.get("eligible", 0) for w in windows),
            "successes": sum(w.get("successes", 0) for w in windows),
            "due": sum(w.get("due", 0) for w in windows),
            "missed": sum(w.get("missed", 0) for w in windows),
            "assisted": sum(w.get("assisted", 0) for w in windows),
            "unavailable": sum(w.get("unavailable", 0) for w in windows),
            "late": sum(w.get("late", 0) for w in windows),
            "pending": any(w.get("pending") for w in windows),
            "insufficient_data": sum(w.get("eligible", 0) for w in windows) == 0,
        }
    achieved = bool(objectives) and all(state.demonstrated for state in states.values())
    unassessed = [obj for obj, state in states.items()
                  if any(item.unassessed or (item.complete is False and item.answered > 0) for item in state.checkpoints)]
    return {
        "policy_version": policy.version,
        "objectives": [state.as_dict() for state in states.values()],
        "checkpoint_objectives": list(objectives),
        "checkpoint_achieved": achieved,
        "needs_support": any(state.needs_support for state in states.values()),
        "practicing": any(state.practicing for state in states.values()),
        "review_due": any(state.review_due for state in states.values()),
        "unassessed_objectives": unassessed,
        "delayed": delayed,
        "has_authored_checkpoint": bool(objectives),
    }


# --------------------------------------------------------------------------
# Batched database adapter
# --------------------------------------------------------------------------
def _checkpoint_meta(activity) -> dict:
    payload = activity.payload or {}
    meta = payload.get("a1_checkpoint")
    return meta if isinstance(meta, dict) else {}


def evidence_from_attempt(attempt) -> Evidence:
    """Resolve the full evidence contract from immutable server rows."""
    from .models import ActivityKind

    activity = attempt.activity
    session = attempt.session
    payload = activity.payload or {}
    meta = _checkpoint_meta(activity)
    kind = activity.kind
    purpose = meta.get("purpose") or (
        PURPOSE_TEACHING if kind in {ActivityKind.TEACH_CARD, ActivityKind.VOCAB_INTRO} else PURPOSE_PRACTICE
    )
    if payload.get("a1_retry"):
        purpose = PURPOSE_REPAIR
    evaluation = getattr(attempt, "evaluation", None)
    target = payload.get("a1_target") or {}
    objective = meta.get("objective") or ""
    exercise = activity.exercise
    skill = (exercise.skill if exercise is not None else "")
    response_mode = (exercise.kind if exercise is not None else "")
    return Evidence(
        learner=str(attempt.user_id),
        course=(session.lesson.unit.course.slug if session.lesson_id else ""),
        lesson=str(session.lesson_id or ""),
        objective=str(objective or ""),
        target=str(target.get("id") or payload.get("a1_word") or ""),
        skill=skill,
        response_mode=response_mode,
        family=meta.get("family") or (exercise.source if exercise is not None else ""),
        context=meta.get("context") or "",
        revision=str(attempt.presentation.revision_id if attempt.presentation else ""),
        presentation=str(attempt.presentation_id or ""),
        result=(evaluation.result if evaluation is not None else ""),
        help=tuple(key for key, value in (attempt.help_flags or {}).items()
                   if value and key in HELP_FLAGS),
        sequence=activity.order,
        purpose=purpose,
        checkpoint=str(meta.get("checkpoint") or ""),
        checkpoint_size=int(meta.get("size") or 0),
        transfer=bool(meta.get("transfer")),
        unseen=bool(meta.get("unseen", True)),
        delivered_at=attempt.submitted_at,
        delivery_mode=attempt.source or "",
        policy_version=str(meta.get("policy_version") or POLICY_VERSION),
    )


def lesson_evidence(user, lessons) -> list:
    """One batched, owner-scoped attempt query across the supplied lessons."""
    from .models import Attempt

    attempts = (
        Attempt.objects.filter(
            session__user=user, session__lesson_id__in=[lesson.pk for lesson in lessons],
            session__mode="a1_course", evaluation__isnull=False,
        )
        .select_related(
            "session__lesson__unit__course", "presentation", "evaluation",
            "activity__exercise",
        )
        .order_by("submitted_at", "received_at", "id")
    )
    return [evidence_from_attempt(attempt) for attempt in attempts]


def lesson_objectives(lesson, *, authored=None) -> list:
    """Scoped objective codes: authored checkpoint objectives only.

    Grammar objectives from the legacy flow keep their ordinary names and are
    not checkpoint objectives. ``authored`` comes from the pilot registry.
    """
    if authored is None:
        authored = []
    return list(dict.fromkeys(authored))


def aggregate(evidence, objectives_by_lesson, *, now=None, policy: ProgressPolicy = POLICY) -> dict:
    """Pure per-lesson summary from evidence rows already loaded in one batch."""
    now = now or datetime.min.replace(tzinfo=None)
    grouped = defaultdict(list)
    for row in evidence:
        grouped[row.lesson].append(row)
    return {
        lesson_id: summarize(grouped.get(lesson_id, []), objectives, policy=policy, now=now)
        for lesson_id, objectives in objectives_by_lesson.items()
    }
