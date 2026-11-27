"""Weekly report: honest empty state and ledger-backed session counting."""
import pytest
from django.urls import reverse

from apps.curriculum.selectors import weekly_report_data
from apps.learning import services
from apps.learning.metrics import weekly_stats


@pytest.mark.django_db
def test_weekly_report_requires_login(client):
    response = client.get(reverse("curriculum:weekly_report"))
    assert response.status_code == 302


@pytest.mark.django_db
def test_weekly_report_empty_state_is_honest(client, user):
    client.force_login(user)
    response = client.get(reverse("curriculum:weekly_report"))
    assert response.status_code == 200
    html = response.content.decode()
    assert "گزارش هفتگی" in html
    assert "دادهٔ کافی نداریم" in html

    data = weekly_report_data(user)
    assert data["stats"]["graded"] == 0
    assert data["stats"]["accuracy_percent"] is None
    assert data["completed_nights"] == []
    assert data["suggestions"]


@pytest.mark.django_db
def test_finished_session_counts_in_weekly_stats(user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    services.finish(user=user, session_id=session.id, force=True)

    stats = weekly_stats(user)
    assert stats["sessions"] == 1
    assert stats["active_days"] >= 1

    data = weekly_report_data(user)
    assert data["stats"]["sessions"] == 1
    assert data["completed_nights"] == []
