"""Phase 4: measured retention, reporting, first-attempt dedupe boundaries."""
from datetime import datetime, timedelta, timezone as dt_timezone

import pytest

from apps.learning import course_progress
from apps.learning.course_progress import (
    CORRECT, INCORRECT, ASSISTED, Evidence, POLICY, evaluate_checkpoint,
    objective_state, summarize,
)

NOW = datetime(2026, 12, 24, 12, tzinfo=dt_timezone.utc)
OBJ = "a1-l1-origin-vs-residence"


def ev(i, result=CORRECT, *, purpose="checkpoint", checkpoint="cp", context="c", transfer=False,
       help=(), at=None, unseen=True, size=4, presentation=None):
    return Evidence(
        objective=OBJ, context=context, family=f"f{i}", revision=f"r{i}",
        presentation=presentation or f"p{i}", result=result, help=tuple(help),
        sequence=i, purpose=purpose, checkpoint=checkpoint, checkpoint_size=size,
        transfer=transfer, unseen=unseen, delivered_at=at or NOW,
    )


def rows_full():
    return [ev(i + 1, CORRECT, context=f"ctx-{i}", transfer=i == 3) for i in range(4)]


def test_probe_windows_exact_boundaries_and_timezone():
    rows = rows_full()
    for offset, expected in ((24, 1), (71.999, 1), (72, 0)):
        probe = ev(10, CORRECT, purpose="probe", checkpoint="", size=0,
                   at=NOW + timedelta(hours=offset))
        state = objective_state(rows + [probe], OBJ, now=NOW + timedelta(hours=offset + 1))
        assert state.retained["1d"]["eligible"] == expected, offset
    # 7d window begins at 168h exactly
    probe = ev(11, CORRECT, purpose="probe", checkpoint="", size=0, at=NOW + timedelta(hours=168))
    state = objective_state(rows + [probe], OBJ, now=NOW + timedelta(hours=169))
    assert state.retained["7d"]["eligible"] == 1
    # timezone change does not shift UTC boundaries
    aware = ev(12, CORRECT, purpose="probe", checkpoint="", size=0,
               at=(NOW + timedelta(hours=30)).astimezone(dt_timezone(timedelta(hours=3, minutes=30))))
    state = objective_state(rows + [aware], OBJ, now=NOW + timedelta(hours=31))
    assert state.retained["1d"]["eligible"] == 1


def test_valid_delayed_success_and_overdue_probe():
    rows = rows_full() + [ev(10, CORRECT, purpose="probe", checkpoint="", size=0,
                             at=NOW + timedelta(hours=30))]
    summary = summarize(rows, [OBJ], now=NOW + timedelta(hours=31))
    assert summary["delayed"]["1d"]["eligible"] == 1
    assert summary["delayed"]["1d"]["successes"] == 1
    assert summary["delayed"]["1d"]["due"] == 0
    # overdue: window passed without eligible probe -> late, not due
    state = objective_state(rows_full(), OBJ, now=NOW + timedelta(hours=80))
    assert state.retained["1d"]["due"] == 0 and state.retained["1d"]["eligible"] == 0
    assert state.retained["1d"]["pending"] is False


def test_delayed_failure_then_repair_is_not_erased():
    failed = ev(10, INCORRECT, purpose="probe", checkpoint="", size=0, at=NOW + timedelta(hours=30))
    repair = ev(20, CORRECT, purpose="repair", checkpoint="", size=0, at=NOW + timedelta(hours=31))
    summary = summarize(rows_full() + [failed, repair], [OBJ], now=NOW + timedelta(hours=32))
    windows = summary["delayed"]["1d"]
    assert windows["missed"] == 1 and windows["successes"] == 0
    assert windows["eligible"] == 1
    assert summary["needs_support"] is True
    assert summary["objectives"][0]["demonstrated"] is True  # history preserved


def test_duplicate_replay_not_double_counted():
    rows = rows_full()
    probe = ev(10, CORRECT, purpose="probe", checkpoint="", size=0, at=NOW + timedelta(hours=30))
    replay = ev(11, CORRECT, purpose="probe", checkpoint="", size=0,
                at=NOW + timedelta(hours=30, minutes=1), presentation=probe.presentation)
    summary = summarize(rows + [probe, replay], [OBJ], now=NOW + timedelta(hours=31))
    assert summary["delayed"]["1d"]["eligible"] == 1
    assert summary["delayed"]["1d"]["successes"] == 1


def test_no_data_returns_insufficient_not_zero():
    summary = summarize([], [OBJ], now=NOW)
    assert summary["delayed"]["1d"]["insufficient_data"] is True
    assert summary["delayed"]["1d"]["eligible"] == 0
    assert summary["delayed"]["7d"]["insufficient_data"] is True


def test_assisted_accuracy_is_not_retention():
    rows = rows_full()
    probe = ev(10, ASSISTED, purpose="probe", checkpoint="", size=0,
               at=NOW + timedelta(hours=30), help=("transcript_shown",))
    summary = summarize(rows + [probe], [OBJ], now=NOW + timedelta(hours=31))
    assert summary["delayed"]["1d"]["eligible"] == 0
    assert summary["delayed"]["1d"]["successes"] == 0
    assert summary["delayed"]["1d"]["assisted"] == 1
    assert summary["delayed"]["1d"]["insufficient_data"] is True
