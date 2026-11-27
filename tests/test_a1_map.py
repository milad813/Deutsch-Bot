"""A1 map and monthly assessment: access + honest empty states."""
import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_a1_map_requires_login(client):
    response = client.get(reverse("curriculum:starten_path"))
    assert response.status_code == 302


@pytest.mark.django_db
def test_a1_map_renders_for_logged_user(client, user):
    client.force_login(user)
    response = client.get(reverse("curriculum:starten_path"))
    assert response.status_code == 200
    assert "نقشهٔ A1" in response.content.decode()


@pytest.mark.django_db
def test_monthly_report_empty_state_is_honest(client, user):
    client.force_login(user)
    response = client.get(reverse("curriculum:monthly_report"))
    assert response.status_code == 200
    html = response.content.decode()
    assert "ارزیابی تجمعی" in html
    assert "دادهٔ کافی نداریم" in html
