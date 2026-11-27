"""Shared fixtures for the webapp test suite (real PostgreSQL)."""
import pytest

from apps.accounts.models import User
from apps.curriculum.content.a1.l01_stell_dich_vor import SPEC
from apps.curriculum.content.builder import build_lesson
from apps.curriculum.models import Lesson


@pytest.fixture
def user(db):
    return User.objects.create_user(username="learner", password="test-pass-123", display_name="Learner")


@pytest.fixture
def second_user(db):
    return User.objects.create_user(username="other", password="test-pass-123", display_name="Other")


@pytest.fixture
def lesson(db):
    build_lesson(SPEC, source_prefix="seed:a1:v1:stell-dich-vor")
    return Lesson.objects.get(slug="stell-dich-vor")


@pytest.fixture
def seed_review_cards():
    """Schedule the lesson's review cards without finishing a session."""
    from apps.reviews import services as review_services

    def _seed(user, lesson_obj):
        return review_services.ensure_cards_for_lesson(user, lesson_obj)

    return _seed
