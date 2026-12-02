"""B1 surfaces that must render once B1 content is seeded."""
import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_b1_grammar_hub_renders(client, user):
    client.force_login(user)
    response = client.get(reverse("grammar:level_index", args=["b1"]))
    assert response.status_code == 200
    assert response.context["course_level"] == "B1"
    assert response.context["total"] >= 30


@pytest.mark.django_db
def test_b1_weekly_and_monthly_reports_render(client, user):
    client.force_login(user)
    weekly = client.get(reverse("curriculum:weekly_report_level", args=["b1"]))
    monthly = client.get(reverse("curriculum:monthly_report_level", args=["b1"]))
    assert weekly.status_code == 200
    assert monthly.status_code == 200
    assert weekly.context["course_level"] == "B1"
    assert monthly.context["course_level"] == "B1"


@pytest.mark.django_db
def test_a1_grammar_hub_unchanged(client, user):
    client.force_login(user)
    response = client.get(reverse("grammar:index"))
    assert response.status_code == 200
    assert response.context["course_level"] == "A1"
    assert response.context["total"] > 0
