"""Dashboard metrics tests (spec 16.2, AC18/AC40) — honest numbers only."""
import uuid
from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.learning import metrics
from apps.learning.models import Attempt, AttemptEvaluation, Presentation


def _attempt_with_evaluation(user, activity, result, submitted_at, attempt_number=0):
    """Seed the ledger directly — metrics are pure projections of it."""
    presentation = Presentation.objects.create(activity=activity, is_open=False)
    attempt = Attempt.objects.create(
        user=user, session=activity.session, activity=activity,
        presentation=presentation, idempotency_key=f"m-{attempt_number}-{uuid.uuid4().hex[:20]}",
        answer={"type": "text", "value": "x"}, source="web", state="evaluated",
        submitted_at=submitted_at,
    )
    return AttemptEvaluation.objects.create(
        attempt=attempt, result=result, dimensions=[], feedback={},
    )


@pytest.fixture
def practice_activity(user, lesson):
    """A practice exercise activity to hang graded attempts on."""
    session = _quick_session(user, lesson)
    return session.activities.filter(kind="exercise").first()


def _quick_session(user, lesson):
    from apps.learning import services

    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    return session


def test_accuracy_first_attempt_vs_all(user, practice_activity):
    now = timezone.now()
    _attempt_with_evaluation(user, practice_activity, "incorrect", now)
    _attempt_with_evaluation(user, practice_activity, "correct_independent", now + timedelta(minutes=1), 1)
    result = metrics.accuracy(user)
    assert result["first_attempt"]["percent"] == 0   # first try was wrong
    assert result["all_attempts"]["percent"] == 50   # overall 1/2
    assert result["first_attempt"]["total"] == 1     # per-activity denominator
    assert result["all_attempts"]["total"] == 2


def test_accuracy_none_without_data(user):
    assert metrics.accuracy(user) is None


def test_breakdown_separates_skipped_from_wrong(user, practice_activity):
    now = timezone.now()
    _attempt_with_evaluation(user, practice_activity, "incorrect", now)
    _attempt_with_evaluation(user, practice_activity, "correct_assisted", now + timedelta(minutes=1), 1)
    breakdown = metrics.result_breakdown(user)
    assert breakdown["incorrect"] == 1
    assert breakdown["correct_assisted"] == 1
    assert breakdown["skipped"] == 0 and breakdown["unavailable"] == 0


def test_streak_counts_consecutive_local_days_and_survives_today_gap(user, practice_activity):
    now = timezone.now()
    yesterday = now - timedelta(days=1)
    day_before = now - timedelta(days=2)
    _attempt_with_evaluation(user, practice_activity, "correct_independent", day_before)
    _attempt_with_evaluation(user, practice_activity, "correct_independent", yesterday, 1)
    # today: nothing yet — yesterday's streak must survive (AC18 Tehran days)
    assert metrics.streak(user) >= 2


def test_streak_ignores_login_only_activity(user):
    # no attempts, no observations → no streak, no invented numbers
    assert metrics.streak(user) == 0


def test_retention_is_honestly_unavailable(user):
    """AC40: نبود probe مستقل → برچسب کمبود داده، نه عدد جعلی."""
    assert metrics.retention(user, days=1) is None
    assert metrics.retention(user, days=7) is None


def test_seen_words_counts_distinct_vocabulary(user, lesson):
    from apps.learning import services

    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    # 5 target vocab intros observed (not answered — seen ≠ learned, spec 16.2)
    assert metrics.seen_words(user) == 5


@pytest.mark.django_db
def test_progress_page_labels_missing_data(user, client):
    client.force_login(user)
    response = client.get(reverse("curriculum:progress"))
    assert response.status_code == 200
    body = response.content.decode()
    assert "دادهٔ کافی نداریم" in body          # honest insufficiency labels
    assert "retention_1d" not in body           # no fake numbers exposed
    # no invented 0% for metrics that cannot be computed yet


@pytest.mark.django_db
def test_progress_goal_update(user, client):
    client.force_login(user)
    response = client.post(
        reverse("curriculum:progress"),
        {"daily_goal_minutes": "20", "daily_goal_new_words": "8"},
    )
    assert response.status_code == 302
    user.refresh_from_db()
    assert user.daily_goal_minutes == 20
    assert user.daily_goal_new_words == 8


@pytest.mark.django_db
def test_progress_goal_rejects_out_of_range(user, client):
    client.force_login(user)
    client.post(reverse("curriculum:progress"), {"daily_goal_minutes": "9999", "daily_goal_new_words": "8"})
    user.refresh_from_db()
    assert user.daily_goal_minutes == 15  # unchanged


@pytest.mark.django_db
def test_progress_requires_login(client):
    response = client.get(reverse("curriculum:progress"))
    assert response.status_code == 302
    assert "/accounts/login/" in response.url


@pytest.mark.django_db
def test_mistakes_page_access_control(user, second_user, client):
    from apps.mistakes.models import ErrorInstance

    error = ErrorInstance.objects.create(
        user=second_user, source_key="exercise:x", skill="vocabulary",
        error_type="meaning", first_seen_at=timezone.now(), last_seen_at=timezone.now(),
    )
    # anonymous → login redirect (AC24/AC30 family)
    assert client.get(reverse("mistakes:list")).status_code == 302
    client.force_login(user)
    # another user's error is not visible and their actions 404-ish no-op
    response = client.get(reverse("mistakes:list"))
    assert response.status_code == 200
    assert error.source_key not in response.content.decode()
    assert client.post(reverse("mistakes:archive", args=[error.id])).status_code == 302
    error.refresh_from_db()
    assert error.status != "archived"  # untouched — ownership enforced in service
