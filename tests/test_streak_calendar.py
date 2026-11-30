"""Streak calendar: 12-week heatmap, best streak, monthly totals (real ledger)."""
from datetime import timedelta

import pytest
from django.utils import timezone

from apps.learning.metrics import ActivityEvent, best_streak, calendar_weeks, monthly_totals, streak

pytestmark = pytest.mark.django_db


def _observation(user, day):
    event = ActivityEvent.objects.create(
        user=user, kind=ActivityEvent.KIND_OBSERVATION, event_type="teach_seen"
    )
    moment = timezone.make_aware(timezone.datetime(day.year, day.month, day.day, 12, 0))
    ActivityEvent.objects.filter(pk=event.pk).update(created_at=moment)
    return event


def test_calendar_has_84_cells_and_marks_today(user):
    today = timezone.localdate()
    _observation(user, today)
    weeks = calendar_weeks(user)
    assert len(weeks) == 12
    assert all(len(week) == 7 for week in weeks)
    cells = [cell for week in weeks for cell in week]
    today_cell = next(cell for cell in cells if cell["date"] == today)
    assert today_cell["level"] == 1
    assert today_cell["count"] == 1
    assert all(cell["future"] for cell in cells if cell["date"] > today)


def test_best_streak_across_a_gap(user):
    today = timezone.localdate()
    for offset in (5, 3, 2, 1, 0):
        _observation(user, today - timedelta(days=offset))
    assert streak(user) == 4
    assert best_streak(user) == 4


def test_monthly_totals_counts_active_days(user):
    today = timezone.localdate()
    _observation(user, today)
    _observation(user, today - timedelta(days=1))
    totals = monthly_totals(user)
    assert len(totals) == 6
    assert sum(month["days"] for month in totals) == 2
