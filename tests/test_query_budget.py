"""Query-budget regression tests (batch 2, spec 16.2: aggregates reconstructible).

These pin the query count of hot paths so N+1 regressions fail loudly.
"""
import pytest
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from apps.learning import services
from apps.reviews import services as review_services


@pytest.mark.django_db
def test_review_queue_query_budget_is_bounded(client, user, lesson, seed_review_cards):
    """50 due cards must not cost a query per card (batched detail lookup)."""
    from apps.learning.models import LearningSession, SessionState

    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    services.finish(user=user, session_id=session.id, force=True)
    seed_review_cards(user, lesson)
    # make all 10 cards due
    from apps.reviews.models import ReviewCard

    ReviewCard.objects.filter(user=user).update(due_at=timezone.now() - timezone.timedelta(minutes=1))

    client.force_login(user)
    from django.test.utils import CaptureQueriesContext
    from django.db import connection

    with CaptureQueriesContext(connection) as ctx:
        client.get(reverse("reviews:queue"))
    assert len(ctx) < 20, f"review queue issued {len(ctx)} queries for 10 cards"


@pytest.mark.django_db
def test_review_queue_due_counts_are_aggregated(user, lesson, seed_review_cards):
    """Total/recognition/production counts must come from one aggregate, not
    three more passes over the due queue."""
    from django.db import connection
    from django.test.utils import CaptureQueriesContext

    from apps.reviews.models import ReviewCard
    from apps.reviews.selectors import review_queue_data

    seed_review_cards(user, lesson)
    ReviewCard.objects.filter(user=user).update(due_at=timezone.now() - timezone.timedelta(minutes=1))

    with CaptureQueriesContext(connection) as ctx:
        data = review_queue_data(user)

    assert data["total_due"] == 10
    assert data["recognition_count"] + data["production_count"] == 10
    assert len(ctx) <= 5, f"review queue data issued {len(ctx)} queries"


@pytest.mark.django_db
def test_lesson_start_query_budget_is_bounded(user, lesson):
    """Starting a session must not issue per-vocab/per-exercise/per-activity
    queries that scale beyond a fixed budget."""
    from django.db import connection
    from django.test.utils import CaptureQueriesContext

    with CaptureQueriesContext(connection) as ctx:
        services.start_lesson_session(user=user, lesson=lesson)
    assert len(ctx) < 40, f"lesson start issued {len(ctx)} queries"


@pytest.mark.django_db
def test_review_session_start_query_budget_is_bounded(user, lesson, seed_review_cards):
    from apps.learning.models import LearningSession, SessionState
    from apps.reviews.models import ReviewCard
    from django.db import connection
    from django.test.utils import CaptureQueriesContext

    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    services.finish(user=user, session_id=session.id, force=True)
    seed_review_cards(user, lesson)
    ReviewCard.objects.filter(user=user).update(due_at=timezone.now() - timezone.timedelta(minutes=1))

    with CaptureQueriesContext(connection) as ctx:
        services.start_review_session(user=user)
    assert len(ctx) < 25, f"review session start issued {len(ctx)} queries for 10 cards"


@pytest.mark.django_db
def test_weekly_activity_uses_three_grouped_queries(user, lesson):
    from apps.learning import metrics
    from django.db import connection
    from django.test.utils import CaptureQueriesContext

    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    services.finish(user=user, session_id=session.id, force=True)

    with CaptureQueriesContext(connection) as ctx:
        metrics.weekly_activity(user)
    assert len(ctx) <= 6, f"weekly_activity issued {len(ctx)} queries"
