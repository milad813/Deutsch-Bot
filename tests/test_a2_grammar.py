"""A2 surfaces that must render before any A2 content is seeded."""
import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_a2_grammar_hub_renders(client, user):
    client.force_login(user)
    response = client.get(reverse("grammar:level_index", args=["a2"]))
    assert response.status_code == 200
    assert response.context["course_level"] == "A2"
    assert response.context["total"] >= 2


@pytest.mark.django_db
def test_a2_weekly_and_monthly_reports_render(client, user):
    client.force_login(user)
    weekly = client.get(reverse("curriculum:weekly_report_level", args=["a2"]))
    monthly = client.get(reverse("curriculum:monthly_report_level", args=["a2"]))
    assert weekly.status_code == 200
    assert monthly.status_code == 200
    assert weekly.context["course_level"] == "A2"
    assert monthly.context["course_level"] == "A2"


@pytest.mark.django_db
def test_a1_grammar_hub_unchanged(client, user):
    client.force_login(user)
    response = client.get(reverse("grammar:index"))
    assert response.status_code == 200
    assert response.context["course_level"] == "A1"
    assert response.context["total"] > 0
