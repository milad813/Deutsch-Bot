"""Builder must publish content edits as new immutable revisions (spec 9.2/21.1).

A re-seed with identical data is a no-op; a changed policy/prompt creates the
next revision and leaves the old one intact for sessions that already
snapshotted it.
"""
import copy

import pytest

from apps.curriculum.content.a1.l01_stell_dich_vor import SPEC
from apps.curriculum.content.builder import build_lesson
from apps.exercises.models import Exercise, ExerciseRevision

pytestmark = pytest.mark.django_db

SOURCE = "test:republish"


def _build(spec):
    return build_lesson(copy.deepcopy(spec), source_prefix=SOURCE)


def _revision_count():
    return ExerciseRevision.objects.filter(exercise__source__startswith=f"{SOURCE}:").count()


def test_rebuild_identical_spec_creates_no_new_revision():
    _build(SPEC)
    before = _revision_count()
    result = _build(SPEC)

    assert result.revisions_created == 0
    assert _revision_count() == before


def test_changed_policy_creates_next_published_revision():
    _build(SPEC)
    exercise = Exercise.objects.get(source=f"{SOURCE}:e6")
    old = exercise.published_revision

    changed = copy.deepcopy(SPEC)
    target = next(ex for ex in changed["exercises"] if ex["key"] == "e6")
    target["policy"]["correct_note_fa"] = (target["policy"].get("correct_note_fa") or "") + " (نسخهٔ دوم)"

    result = _build(changed)

    assert result.revisions_created == 1
    exercise.refresh_from_db()
    new = exercise.published_revision
    assert new.revision_number == old.revision_number + 1
    assert new.pk != old.pk
    assert ExerciseRevision.objects.filter(pk=old.pk).exists()


def test_changed_prompt_creates_next_revision():
    _build(SPEC)
    exercise = Exercise.objects.get(source=f"{SOURCE}:e6")
    old = exercise.published_revision

    changed = copy.deepcopy(SPEC)
    target = next(ex for ex in changed["exercises"] if ex["key"] == "e6")
    target["prompt"] = {**target["prompt"], "question_fa": "صورت تازهٔ پرسش."}

    result = _build(changed)

    assert result.revisions_created == 1
    exercise.refresh_from_db()
    assert exercise.published_revision.revision_number == old.revision_number + 1
