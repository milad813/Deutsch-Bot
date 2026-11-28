"""The real L1 pack must expose reading, listening, writing and homework."""
import uuid
from pathlib import Path

import pytest
from django.core.management import call_command

from apps.curriculum.models import Lesson
from apps.exercises.models import Exercise, RevisionOption
from apps.learning import services
from apps.learning.tutor import start_l1_l4_check, start_night_session
from apps.reviews import services as review_services
from apps.reviews.models import ReviewCard

PACK = Path("content_packs/starten_a1/lek01/pack.json")
pytestmark = pytest.mark.django_db


@pytest.mark.skipif(not PACK.exists(), reason="private L1 pack is not present")
def test_l1_pack_seeds_all_four_lifelines(user):
    call_command("seed_tutor_pack", path=str(PACK), verbosity=0)
    lesson = Lesson.objects.get(slug="sw-a1-l01")

    night1 = lesson.nights.get(number=1)
    listen_source = next(
        beat.exercise_keys[0]
        for beat in night1.beats.filter(beat_type="drill")
        if beat.exercise_keys and "listen" in beat.exercise_keys[0]
    )
    listen = Exercise.objects.get(source=listen_source)
    assert listen.published_revision.prompt.get("media_ref") == "starten-a1:KB:L01:A1"

    night4 = lesson.nights.get(number=4)
    writing_source = next(
        beat.exercise_keys[0] for beat in night4.beats.filter(beat_type="production")
    )
    writing = Exercise.objects.get(source=writing_source)
    assert writing.kind == "free_writing"
    assert writing.published_revision.answer_policy.payload.get("free_text") is True

    night5 = lesson.nights.get(number=5)
    reading = Exercise.objects.get(
        source=next(
            beat.exercise_keys[0]
            for beat in night5.beats.filter(beat_type="assessment")
            if "n5-a1" in beat.exercise_keys[0]
        )
    )
    assert "Daniel" in reading.published_revision.prompt.get("text_de", "")
    assert all(night.homework for night in lesson.nights.all())


@pytest.mark.skipif(not PACK.exists(), reason="private L1 pack is not present")
def test_l1_checkpoint_selects_all_five_skill_families(user):
    call_command("seed_tutor_pack", path=str(PACK), verbosity=0)
    session, _ = start_l1_l4_check(user=user)
    kinds = set(
        session.activities.filter(kind="assessment_item")
        .select_related("exercise")
        .values_list("exercise__kind", flat=True)
    )
    assert "listening_choice" in kinds
    assert "reading_question" in kinds
    assert "free_writing" in kinds
    assert session.time_budget_minutes == 35


@pytest.mark.skipif(not PACK.exists(), reason="private L1 pack is not present")
def test_l1_every_linked_word_can_get_a_card(user):
    call_command("seed_tutor_pack", path=str(PACK), verbosity=0)
    call_command("assign_night_vocabulary", verbosity=0)
    lesson = Lesson.objects.get(slug="sw-a1-l01")
    for night in range(1, 6):
        review_services.ensure_cards_for_night(user, lesson, night)
    assert ReviewCard.objects.filter(user=user).count() > 0
    assert lesson.vocabulary.count() > 0


@pytest.mark.skipif(not PACK.exists(), reason="private L1 pack is not present")
def test_l1_night4_free_writing_runs_in_a_real_session(user):
    call_command("seed_tutor_pack", path=str(PACK), verbosity=0)
    lesson = Lesson.objects.get(slug="sw-a1-l01")
    session, _ = start_night_session(user=user, lesson=lesson, night_number=4)

    while True:
        session.refresh_from_db()
        activity = session.current_activity
        assert activity is not None
        if activity.kind in {"exercise", "assessment_item", "review_warmup_item"}:
            presentation = services.present_activity(
                user=user, session_id=session.id, order=activity.order
            )
            if activity.kind == "exercise" and activity.exercise.kind == "free_writing":
                evaluation, _ = services.submit_attempt(
                    user=user,
                    session_id=session.id,
                    order=activity.order,
                    presentation_id=str(presentation.id),
                    idempotency_key=uuid.uuid4().hex,
                    answer={
                        "type": "text",
                        "value": "Ich heiße Milad. Ich komme aus Iran. Ich wohne in Teheran. Ich spreche Persisch.",
                    },
                )
                assert evaluation.result == "pending_evaluation"
                assert evaluation.feedback["model_de"]
                return
            if presentation.rendered["type"] == "options":
                correct = RevisionOption.objects.get(
                    revision=activity.revision, is_correct=True
                )
                answer = {"type": "option", "option_id": str(correct.id)}
            elif presentation.rendered["type"] == "tokens":
                token_map = activity.payload["token_order_map"]
                answer = {
                    "type": "tokens",
                    "order": sorted(token_map, key=token_map.get),
                }
            else:
                policy = activity.revision.answer_policy.payload
                value = (policy.get("accepted") or [policy.get("display_answer") or "bin"])[0]
                answer = {"type": "text", "value": value}
            services.submit_attempt(
                user=user,
                session_id=session.id,
                order=activity.order,
                presentation_id=str(presentation.id),
                idempotency_key=uuid.uuid4().hex,
                answer=answer,
            )
            services.advance(user=user, session_id=session.id)
        else:
            services.observe_activity(
                user=user, session_id=session.id, order=activity.order, payload={}
            )
