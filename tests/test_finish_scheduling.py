"""Finishing a lesson without any answered item must not schedule reviews."""
import pytest

from apps.learning import services
from apps.reviews.models import ReviewCard

pytestmark = pytest.mark.django_db


def test_finish_without_any_answer_creates_no_review_cards(user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    before = ReviewCard.objects.filter(user=user).count()

    services.finish(user=user, session_id=session.id, force=True)

    assert ReviewCard.objects.filter(user=user).count() == before
