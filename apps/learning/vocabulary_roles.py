"""Phase 3: adaptive vocabulary selection and lesson-role classification.

Replaces the fixed six-encounter rule for the pilot lesson with evidence-driven
selection. Never removes entries: prior knowledge, difficulty, search and manual
known/suspended state stay available, and a full dictionary view remains.

Roles per lesson (roadmap): core (needed for this situation), comprehension
support, extension. Existing ``LessonVocabulary.role`` is preserved when it
already exists; otherwise a deterministic automatic classification is derived
from the pilot lesson's core patterns (name/origin/residence) and the entry's
own fields. Unreviewed auto-classification is flagged as such.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import timedelta

from django.utils import timezone

from .course_progress import first_responses

ROLE_CORE = "core"
ROLE_SUPPORT = "comprehension_support"
ROLE_EXTENSION = "extension"
ROLE_LABELS = {
    ROLE_CORE: "هسته‌ای برای این موقعیت",
    ROLE_SUPPORT: "پشتیبان فهم",
    ROLE_EXTENSION: "گسترش",
}

# Authored classification keywords for the pilot lesson (checked by reviewers).
_CORE_PATTERNS = {
    "heißen", "name", "wohnen", "kommen", "aus", "in", "wo", "woher",
    "wie", "ich", "du", "sie", "er", "bin", "bist", "ist", "komme",
    "wohne", "jetzt", "aber", "und", "klasse", "schüler", "deutsch",
    "hallo", "guten", "tag", "morgen", "stadt", "land", "jahr", "alt",
}
_SUPPORT_PATTERNS = {"gehören", "buch", "lehrer", "freund", "familie", "wohnung", "straße"}


def classify_entry(entry) -> tuple[str, bool]:
    """Return (role, is_authored). Existing explicit role wins."""
    from apps.content.models import LessonVocabulary

    explicit = LessonVocabulary.objects.filter(entry=entry).values_list("role", flat=True).first()
    if explicit in {"target", "review"}:
        return ROLE_CORE if explicit == "target" else ROLE_SUPPORT, True
    if explicit == "recognition":
        return ROLE_SUPPORT, True
    if any(pattern in entry.german.casefold() for pattern in _CORE_PATTERNS):
        return ROLE_CORE, False
    if any(pattern in entry.german.casefold() for pattern in _SUPPORT_PATTERNS):
        return ROLE_SUPPORT, False
    return ROLE_EXTENSION, False


def lesson_roles(lesson):
    """Return [{entry, role, role_label, authored}] for every active entry."""
    from .a1_course import entries_for

    rows = []
    for entry in entries_for(lesson):
        role, authored = classify_entry(entry)
        rows.append({
            "entry": entry, "role": role,
            "role_label": ROLE_LABELS[role], "authored": authored,
        })
    return rows


ROUND_SIZE = 8
NEW_TARGETS_PER_ROUND = 3
MIN_UNRELATED_GAP = 2


@dataclass(frozen=True)
class Candidate:
    entry_id: str
    due_at: object
    misses: int
    last_seen: object
    exposure: int
    role: str
    contexts: tuple = ()


def choose_round(candidates, *, now, round_size=ROUND_SIZE, new_limit=NEW_TARGETS_PER_ROUND):
    """Evidence-driven selection for one short round.

    Priority: overdue weak targets -> current objective (core, new) ->
    comprehension support -> extension. Review cannot starve the course:
    at least ``new_limit`` of the round is reserved for new/current material
    when available. End early when no good alternative exists.
    """
    due = [row for row in candidates if row.due_at is not None and row.due_at <= now]
    weak_due = sorted(due, key=lambda row: (-row.misses, row.due_at, row.entry_id))
    unseen = [row for row in candidates if row.exposure == 0 and row.due_at is None]
    core_new = sorted([row for row in unseen if row.role == ROLE_CORE], key=lambda row: row.entry_id)
    support_new = sorted([row for row in unseen if row.role == ROLE_SUPPORT], key=lambda row: row.entry_id)
    extension_new = sorted([row for row in unseen if row.role == ROLE_EXTENSION], key=lambda row: row.entry_id)
    seen_not_due = sorted(
        [row for row in candidates if row.exposure and row not in due],
        key=lambda row: (row.last_seen or 0, row.entry_id),
    )

    picked = []
    excluded = set()

    def add(row):
        if row.entry_id not in excluded:
            picked.append(row)
            excluded.add(row.entry_id)

    # 1. overdue weak targets first, bounded so the round keeps room for new work
    weak_budget = max(0, round_size - new_limit) if unseen else round_size
    for row in weak_due[:weak_budget]:
        add(row)
    # 2. reserve room for current core objectives
    for row in core_new[:max(0, round_size - len(picked))]:
        add(row)
    for row in support_new[:max(0, round_size - len(picked))]:
        add(row)
    for row in extension_new[:max(0, round_size - len(picked))]:
        add(row)
    # 3. if still room, fill with the rest of the due queue (bounded)
    for row in weak_due:
        if len(picked) >= round_size:
            break
        add(row)
    for row in seen_not_due:
        if len(picked) >= round_size:
            break
        add(row)
    return picked


def spaced_order(rows, *, min_gap=MIN_UNRELATED_GAP):
    """Order selected targets so repetitions keep >= min_gap unrelated items.

    ``rows`` may have a single occurrence per target. For repeated targets,
    pass a list per target through ``space_repetitions``.
    """
    ordered = []
    cooldown = defaultdict(int)
    remaining = list(rows)
    while remaining:
        picked = None
        for index, row in enumerate(remaining):
            if cooldown.get(row.entry_id, 0) == 0:
                picked = remaining.pop(index)
                break
        if picked is None:
            break  # no good alternative exists -> stop early
        ordered.append(picked)
        for key in list(cooldown):
            cooldown[key] = max(0, cooldown[key] - 1)
        cooldown[picked.entry_id] = min_gap
    return ordered


def is_core_objective_priority(row, core_targets):
    return row.role == ROLE_CORE or row.entry_id in core_targets
