"""A recurring mistake carries the newest evidence and stays immediately remediable.

``next_check_at`` is the *delayed recheck* clock: null while the error is open
or practicing (so it is due now), set once remediation has to wait.
"""
from datetime import datetime, timedelta, timezone as dt_timezone

import pytest
from django.utils import timezone

from apps.mistakes import services as mistakes_services
from apps.mistakes.models import ErrorType

pytestmark = pytest.mark.django_db


def test_recurring_error_refreshes_answer_type_and_clears_due_clock(user):
    now = timezone.now()
    first = mistakes_services.record_error(
        user=user,
        source_key="exercise:test:recur",
        skill="grammar",
        now=now,
        error_type=ErrorType.MEANING,
        user_answer={"value": "erste"},
        reference_answer="Erste",
        note_fa="note-1",
        title_fa="title-1",
    )
    second = mistakes_services.record_error(
        user=user,
        source_key="exercise:test:recur",
        skill="grammar",
        now=now + timedelta(hours=2),
        error_type=ErrorType.ARTICLE,
        user_answer={"value": "zweite"},
        reference_answer="Zweite",
        note_fa="note-2",
        title_fa="title-2",
    )

    assert second.pk == first.pk
    second.refresh_from_db()
    assert second.times_seen == 2
    assert second.user_answer == {"value": "zweite"}
    assert second.reference_answer == "Zweite"
    assert second.error_type == ErrorType.ARTICLE
    assert second.note_fa == "note-2"
    assert second.title_fa == "title-2"
    assert second.next_check_at is None


def test_new_error_is_immediately_due_for_remediation(user):
    row = mistakes_services.record_error(
        user=user,
        source_key="exercise:test:new",
        skill="grammar",
        now=timezone.now(),
    )
    assert row.next_check_at is None
    assert row in mistakes_services.remediation_due(user)


def test_awaiting_delayed_check_gets_a_recheck_time(user):
    start = datetime(2026, 1, 1, 4, 0, tzinfo=dt_timezone.utc)
    mistakes_services.record_error(
        user=user, source_key="exercise:test:await", skill="grammar", now=start
    )
    mistakes_services.record_success(user=user, source_key="exercise:test:await", now=start)
    ready_at = start + timedelta(hours=23)
    mistakes_services.record_success(user=user, source_key="exercise:test:await", now=ready_at)

    from apps.mistakes.models import ErrorInstance

    row = ErrorInstance.objects.get(user=user, source_key="exercise:test:await")
    assert row.status == "awaiting_delayed_check"
    assert row.next_check_at == ready_at + timedelta(hours=24)
    assert row not in mistakes_services.remediation_due(user, now=ready_at)
