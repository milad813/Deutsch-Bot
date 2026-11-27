"""Placement test: optional, server-graded, recommends a starting lesson."""
import pytest
from django.core.management import call_command
from django.urls import reverse

from apps.placement import services
from apps.placement.models import PlacementResult

pytestmark = pytest.mark.django_db


@pytest.fixture
def a1(db):
    call_command("seed_a1_curriculum", verbosity=0)


def test_placement_requires_login(client, a1):
    response = client.get(reverse("placement:test"))
    assert response.status_code == 302
    assert "/accounts/login/" in response.url


def test_placement_renders_questions_and_skip(client, user, a1):
    client.force_login(user)
    html = client.get(reverse("placement:test")).content.decode()
    assert "تعیین سطح" in html
    assert "رد کردن" in html
    assert html.count("<fieldset") == 10


def test_placement_scores_answers_and_recommends(client, user, a1):
    client.force_login(user)
    questions = services.build_questions()
    payload = {}
    for index, question in enumerate(questions):
        payload[f"q{index}"] = str(next(option for option in question["options"] if option.is_correct).id)

    response = client.post(reverse("placement:test"), payload)

    assert response.status_code == 302
    row = PlacementResult.objects.get(user=user)
    assert row.score == row.total == 10
    assert row.recommended_lesson is not None and row.recommended_lesson.slug != "stell-dich-vor"


def test_empty_answers_score_zero_and_recommend_the_first_lesson(client, user, a1):
    client.force_login(user)
    client.post(reverse("placement:test"), {})
    row = PlacementResult.objects.get(user=user)
    assert row.score == 0
    assert row.recommended_lesson.slug == "stell-dich-vor"


def test_result_page_is_private(client, user, second_user, a1):
    client.force_login(user)
    client.post(reverse("placement:test"), {})
    row = PlacementResult.objects.get(user=user)
    client.force_login(second_user)
    response = client.get(reverse("placement:result", args=[row.id]))
    assert response.status_code == 302
    assert response.url == reverse("placement:test")
