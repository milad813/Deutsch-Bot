"""Phase 1 policy tests for course_progress (pure functions + adapter)."""
from datetime import datetime, timedelta, timezone

import pytest

from apps.learning.course_progress import (
    CORRECT, ASSISTED, INCORRECT, REVEALED, SKIPPED, UNAVAILABLE,
    Evidence, ProgressPolicy, evaluate_checkpoint, first_responses,
    objective_state, summarize,
)

NOW = datetime(2026, 12, 24, 12, tzinfo=timezone.utc)
OBJ = "a1-intro-say-name-city"


def ev(i, result=CORRECT, *, purpose="checkpoint", checkpoint="cp-1", context=None,
       transfer=False, help=(), objective=OBJ, size=4, presentation=None,
       unseen=True, at=None):
    return Evidence(
        objective=objective if objective is not None else OBJ,
        context=context or f"ctx-{i}",
        family=f"fam-{i}",
        revision=f"rev-{i}",
        presentation=presentation or f"pres-{i}",
        result=result,
        help=tuple(help),
        sequence=i,
        purpose=purpose,
        checkpoint=checkpoint,
        checkpoint_size=size,
        transfer=transfer,
        unseen=unseen,
        delivered_at=at or NOW,
        skill="reading",
        response_mode="recognition_meaning",
    )


def checkpoint_rows(results=("correct_independent", "correct_independent",
                            "correct_independent", "incorrect"), **kw):
    good = [i for i, value in enumerate(results) if value == CORRECT]
    transfer_index = good[-1] if good else None
    return [ev(index + 1, value, **{**kw, "transfer": index == transfer_index})
            for index, value in enumerate(results)]


POLICY = ProgressPolicy()


def test_all_wrong_checkpoint_fails_and_needs_support():
    verdict = evaluate_checkpoint(checkpoint_rows(["incorrect"] * 4), policy=POLICY)
    assert verdict.complete and verdict.answered == 4
    assert verdict.correct == 0 and not verdict.passed
    state = objective_state(checkpoint_rows(["incorrect"] * 4), OBJ, now=NOW)
    assert not state.demonstrated and state.needs_support


def test_two_of_four_fails_and_three_of_four_needs_transfer_contexts():
    two = evaluate_checkpoint(checkpoint_rows(["correct_independent", "correct_independent",
                                               "incorrect", "incorrect"]), policy=POLICY)
    assert two.correct == 2 and not two.passed
    three = evaluate_checkpoint(checkpoint_rows(["correct_independent", "correct_independent",
                                                 "correct_independent", "incorrect"]), policy=POLICY)
    assert three.correct == 3 and three.transfer_correct and three.contexts == 3
    assert three.passed


def test_full_success_passes_the_checkpoint():
    verdict = evaluate_checkpoint(checkpoint_rows(["correct_independent"] * 4), policy=POLICY)
    assert verdict.passed and verdict.correct == 4 and verdict.transfer_correct


def test_three_of_four_without_unseen_transfer_fails():
    rows = [ev(i + 1, CORRECT, transfer=False) for i in range(3)]
    rows.append(ev(4, CORRECT, transfer=True, unseen=False))
    verdict = evaluate_checkpoint(rows, policy=POLICY)
    assert verdict.correct == 4  # all four correct first responses
    assert not verdict.transfer_correct and not verdict.passed


def test_repeated_context_never_counts_as_two_contexts():
    rows = [ev(i + 1, CORRECT, context="same", transfer=i == 3) for i in range(4)]
    verdict = evaluate_checkpoint(rows, policy=POLICY)
    assert verdict.contexts == 1 and not verdict.passed


def test_assisted_only_and_reveal_skip_never_earn_success():
    assisted = evaluate_checkpoint(checkpoint_rows([ASSISTED] * 4), policy=POLICY)
    assert assisted.correct == 0 and not assisted.passed
    revealed = evaluate_checkpoint(checkpoint_rows([REVEALED] * 4), policy=POLICY)
    assert revealed.correct == 0 and not revealed.passed
    skipped = evaluate_checkpoint(checkpoint_rows([SKIPPED] * 4), policy=POLICY)
    assert skipped.correct == 0 and not skipped.passed
    helped = evaluate_checkpoint(checkpoint_rows([CORRECT] * 4, help=("hint",)), policy=POLICY)
    assert helped.correct == 0 and not helped.passed


def test_incomplete_checkpoint_with_skipped_or_unavailable_is_unassessed():
    partial = checkpoint_rows(["correct_independent"] * 3)
    verdict = evaluate_checkpoint(partial, policy=POLICY)
    assert not verdict.complete and not verdict.passed
    rows = checkpoint_rows(["correct_independent"] * 4)
    rows[3] = ev(4, SKIPPED, transfer=True)
    verdict = evaluate_checkpoint(rows, policy=POLICY)
    assert verdict.complete and verdict.correct == 3 and not verdict.passed
    rows[3] = ev(4, UNAVAILABLE, transfer=True)
    assert evaluate_checkpoint(rows, policy=POLICY).passed is False
    # A missing checkpoint declaration is never declared demonstrated.
    assert evaluate_checkpoint([ev(1, CORRECT, size=0)], policy=POLICY).unassessed is True


def test_immediate_repair_cannot_replace_checkpoint_result():
    rows = checkpoint_rows(["incorrect"] * 4)
    repair = [ev(20 + i, CORRECT, purpose="repair", checkpoint="", size=0) for i in range(4)]
    verdict = evaluate_checkpoint(rows + repair, policy=POLICY)
    assert verdict.passed is False and verdict.correct == 0
    state = objective_state(rows + repair, OBJ, now=NOW)
    assert not state.demonstrated and state.needs_support


def test_duplicate_presentation_and_reordered_evidence_dedupe():
    rows = checkpoint_rows(["incorrect"] * 4)
    rows += [ev(1, CORRECT, presentation=rows[0].presentation) for _ in range(4)]
    deduped = first_responses(rows)
    assert len(deduped) == 4
    verdict = evaluate_checkpoint(rows, policy=POLICY)
    assert verdict.correct == 0 and not verdict.passed
    # Shuffling options/revising punctuation = same presentation -> no new context.
    duplicate = [ev(1, CORRECT, presentation="same", context="c1", transfer=True),
                 ev(2, CORRECT, presentation="same", context="c2"),
                 ev(3, CORRECT, presentation="same", context="c3"),
                 ev(4, CORRECT, presentation="same", context="c4")]
    assert evaluate_checkpoint(duplicate, policy=POLICY).passed is False


def test_missing_evidence_is_not_mastery():
    empty = objective_state([], OBJ, now=NOW)
    assert not empty.demonstrated and not empty.seen
    summary = summarize([], [OBJ], now=NOW)
    assert not summary["checkpoint_achieved"]
    assert summary["delayed"]["1d"]["insufficient_data"] is True
    assert summary["delayed"]["7d"]["insufficient_data"] is True


def test_delayed_success_and_failure_windows_with_injected_time():
    rows = checkpoint_rows(["correct_independent"] * 4)
    probe = ev(10, CORRECT, purpose="probe", checkpoint="", size=0, at=NOW + timedelta(hours=30))
    state = objective_state(rows + [probe], OBJ, now=NOW + timedelta(hours=31))
    day = state.retained["1d"]
    assert day["eligible"] == 1 and day["successes"] == 1 and day["missed"] == 0
    assert state.retained["7d"]["eligible"] == 0 and state.retained["7d"]["pending"] is True

    failed = ev(10, INCORRECT, purpose="probe", checkpoint="", size=0, at=NOW + timedelta(hours=30))
    state = objective_state(rows + [failed], OBJ, now=NOW + timedelta(hours=31))
    assert state.retained["1d"]["missed"] == 1 and state.needs_support is True
    # Repair after a failed probe does not replace it.
    repair = ev(30, CORRECT, purpose="repair", checkpoint="", size=0,
                at=NOW + timedelta(hours=32))
    state = objective_state(rows + [failed, repair], OBJ, now=NOW + timedelta(hours=33))
    assert state.retained["1d"]["successes"] == 0
    assert state.retained["1d"]["missed"] == 1


def test_delayed_window_boundaries_and_overdue_probe():
    rows = checkpoint_rows(["correct_independent"] * 4)
    at_start = ev(10, CORRECT, purpose="probe", checkpoint="", size=0, at=NOW + timedelta(hours=24))
    before = ev(10, CORRECT, purpose="probe", checkpoint="", size=0, at=NOW + timedelta(hours=23, minutes=59, seconds=59))
    # Before the window is not an eligible delayed probe.
    state = objective_state(rows + [before], OBJ, now=NOW + timedelta(hours=24))
    assert state.retained["1d"]["eligible"] == 0 and state.retained["1d"]["due"] == 1
    state = objective_state(rows + [at_start], OBJ, now=NOW + timedelta(hours=25))
    assert state.retained["1d"]["eligible"] == 1
    end = ev(11, CORRECT, purpose="probe", checkpoint="", size=0, at=NOW + timedelta(hours=72))
    state = objective_state(rows + [end], OBJ, now=NOW + timedelta(hours=73))
    assert state.retained["1d"]["eligible"] == 0 and state.retained["1d"]["late"] == 1


def test_assisted_probe_is_reported_separately():
    rows = checkpoint_rows(["correct_independent"] * 4)
    probe = ev(10, ASSISTED, purpose="probe", checkpoint="", size=0, at=NOW + timedelta(hours=30),
               help=("transcript_shown",))
    state = objective_state(rows + [probe], OBJ, now=NOW + timedelta(hours=31))
    assert state.retained["1d"]["eligible"] == 0
    assert state.retained["1d"]["assisted"] == 1


def test_delayed_failure_after_achievement_keeps_history_but_opens_recovery():
    rows = checkpoint_rows(["correct_independent"] * 4)
    rows += [ev(20, INCORRECT, purpose="probe", checkpoint="", size=0, at=NOW + timedelta(hours=30))]
    summary = summarize(rows, [OBJ], now=NOW + timedelta(hours=31))
    objective = summary["objectives"][0]
    assert objective["demonstrated"] is True
    assert summary["needs_support"] is True
    assert summary["checkpoint_achieved"] is True


def test_switched_level_evidence_does_not_leak_between_objectives():
    a1 = checkpoint_rows(["correct_independent"] * 4)
    a2 = checkpoint_rows(["incorrect"] * 4, objective="a2-other")
    a2 = [ev(i, r, objective="a2-other") for i, r in enumerate(
        ["incorrect", "incorrect", "incorrect", "incorrect"])]
    state = objective_state(a1 + a2, OBJ, now=NOW)
    assert state.demonstrated is True and state.practicing is False
    other = objective_state(a1 + a2, "a2-other", now=NOW)
    assert other.demonstrated is False and other.needs_support


def test_changed_policy_changes_result_but_old_evidence_stays():
    rows = checkpoint_rows(["correct_independent", "correct_independent",
                            "correct_independent", "incorrect"])
    strict = ProgressPolicy(min_correct=4)
    assert evaluate_checkpoint(rows, policy=POLICY).passed is True
    assert evaluate_checkpoint(rows, policy=strict).passed is False
