"""Finishing a lesson without any answered item must not schedule reviews."""
import pytest

from apps.content.models import LessonVocabulary
from apps.learning import services
from apps.reviews import services as review_services
from apps.reviews.models import ReviewCard
from tests.test_learning_flow import _drive

pytestmark = pytest.mark.django_db


def test_finish_without_any_answer_creates_no_review_cards(user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    before = ReviewCard.objects.filter(user=user).count()

    services.finish(user=user, session_id=session.id, force=True)

    assert ReviewCard.objects.filter(user=user).count() == before


def _target_id(link):
    if link.lexeme_id:
        sense = link.lexeme.senses.first()
        return sense.id if sense is not None else None
    return link.phrase_id


def test_night_cards_only_cover_the_current_night(user, lesson):
    links = list(lesson.vocabulary.order_by("order"))
    assert len(links) >= 2
    first, second = links[0], links[1]
    first.night_number, first.role = 1, LessonVocabulary.ROLE_TARGET
    second.night_number, second.role = 2, LessonVocabulary.ROLE_TARGET
    first.save(update_fields=["night_number", "role"])
    second.save(update_fields=["night_number", "role"])

    created = review_services.ensure_cards_for_night(user, lesson, 1)

    assert created == 2
    cards = ReviewCard.objects.filter(user=user)
    assert cards.count() == 2
    assert set(cards.values_list("target_id", flat=True)) == {_target_id(first)}

def test_night_cards_respect_recognition_role(user, lesson):
    links = list(lesson.vocabulary.order_by("order"))
    assert len(links) >= 2
    first, second = links[0], links[1]
    first.night_number, first.role = 1, LessonVocabulary.ROLE_TARGET
    second.night_number, second.role = 1, LessonVocabulary.ROLE_RECOGNITION
    first.save(update_fields=["night_number", "role"])
    second.save(update_fields=["night_number", "role"])

    created = review_services.ensure_cards_for_night(user, lesson, 1)

    assert created == 3
    assert ReviewCard.objects.filter(user=user, direction="production").count() == 1
    assert ReviewCard.objects.filter(user=user, direction="recognition").count() == 2


def test_finish_uses_night_scoped_cards(user, lesson):
    links = list(lesson.vocabulary.order_by("order"))
    assert len(links) >= 2
    first, second = links[0], links[1]
    first.night_number, first.role = 1, LessonVocabulary.ROLE_TARGET
    second.night_number, second.role = 2, LessonVocabulary.ROLE_TARGET
    first.save(update_fields=["night_number", "role"])
    second.save(update_fields=["night_number", "role"])

    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    session.night_number = 1
    session.save(update_fields=["night_number"])
    _drive(user, session)
    services.finish(user=user, session_id=session.id, force=True)

    cards = ReviewCard.objects.filter(user=user)
    assert cards.count() == 2
    assert set(cards.values_list("target_id", flat=True)) == {_target_id(first)}
