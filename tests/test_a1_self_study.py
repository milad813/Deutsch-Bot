"""Regression tests for the redesigned Starten Wir path."""
import csv
import json
import uuid
from copy import deepcopy
from datetime import timedelta
from pathlib import Path

import pytest
from django.core.management import call_command
from django.urls import reverse
from django.utils import timezone

from apps.accounts.export import build_export
from apps.curriculum.content.a1_self_study import build_self_study_pack, self_study_gaps
from apps.curriculum.content.tutorpack import load_pack, validate_pack
from apps.curriculum.models import Lesson
from apps.exercises.models import LessonExercise
from apps.learning import services
from apps.learning.models import ActivityKind, Attempt, GoetheSampleResult, SessionState
from apps.learning.tutor import start_extra_practice, start_night_session
from apps.reviews.models import ReviewCard, ReviewCardState

ROOT = Path("content_packs/starten_a1")
TRANSCRIPTS = ROOT / "self_study_transcripts.json"


@pytest.fixture(scope="module")
def revised_packs():
    if not TRANSCRIPTS.is_file():
        pytest.skip("private Starten Wir transcripts are unavailable")
    transcripts = json.loads(TRANSCRIPTS.read_text(encoding="utf-8"))
    with Path("data/startenA1Final.csv").open(encoding="utf-8-sig", newline="") as handle:
        word_rows = list(csv.DictReader(handle))
    return [
        build_self_study_pack(
            load_pack(ROOT / f"lek{number:02d}" / "pack.json"),
            transcripts,
            [row for row in word_rows if int(row["lesson_number"]) == number],
        )
        for number in range(1, 13)
    ]


def test_revised_course_has_sixty_mobile_nights_with_a_separate_final_check(revised_packs):
    assert [pack["lektion"]["number"] for pack in revised_packs] == list(range(1, 13))
    for pack in revised_packs:
        assert validate_pack(pack) == []
        assert self_study_gaps(pack) == []
        orders = [item["order"] for item in pack["exercises"]]
        assert len(set(orders)) == len(orders)
        for night in pack["nights"]:
            assert 40 <= night["estimated_minutes"] <= 60
            for beat in night["beats"]:
                payload = beat.get("payload", {})
                assert not payload.get("workbook")
                assert "-fluency-" not in beat["stable_key"]
                if night["number"] < 5 and beat["type"] == "input":
                    assert payload.get("speaking")
                assert not payload.get("goethe_sample")
    last = revised_packs[-1]
    assert last["final_speaking"]["speaking"]
    assert {item["skill"] for item in last["exercises"] if item["key"].startswith("a1-mobile-final-")} == {
        "reading", "listening", "writing",
    }


@pytest.mark.django_db
def test_sample_scores_preserve_other_part_and_distinguish_zero_from_unassessed(client, user):
    url = reverse("learning:goethe_sample")
    assert client.get(url).status_code == 302
    client.force_login(user)
    assert client.post(url, {"part": "1", "listening": 0, "reading": 14}).status_code == 302
    assert client.post(url, {"part": "2", "writing": 12, "everyday_tasks": ["message"]}).status_code == 302
    result = GoetheSampleResult.objects.get(user=user)
    assert (result.listening, result.reading, result.writing, result.speaking) == (0, 14, 12, None)
    assert result.everyday_tasks == ["message"]
    assert build_export(user)["goethe_sample"]["listening"] == 0
    assert client.post(url, {"part": "1", "listening": 16}).status_code == 200
    result.refresh_from_db()
    assert result.listening == 0


@pytest.fixture
def revised_lesson(revised_packs, tmp_path, db):
    pack = revised_packs[0]
    path = tmp_path / "pack.json"
    path.write_text(json.dumps(pack, ensure_ascii=False), encoding="utf-8")
    call_command("seed_tutor_pack", path=str(path), verbosity=0)
    return Lesson.objects.get(slug=pack["lektion"]["slug"])


@pytest.mark.django_db
def test_contextual_audio_transcript_appears_after_a_listening_attempt(client, user, revised_lesson):
    session, _ = start_night_session(user=user, lesson=revised_lesson, night_number=1)
    gist = next(
        activity
        for activity in session.activities.filter(exercise__kind="listening_choice")
        if str((activity.revision.prompt or {}).get("media_ref") or "").startswith("starten-a1:KB:L01:")
    )
    client.force_login(user)
    url = reverse("learning:runner", args=[session.id])

    for activity in session.activities.filter(order__lte=gist.order).order_by("order"):
        if activity.kind == ActivityKind.TEACH_CARD:
            services.observe_activity(user=user, session_id=session.id, order=activity.order)
            continue
        presentation = services.present_activity(user=user, session_id=session.id, order=activity.order)
        assert "Mario: Ich heiße Mario." not in client.get(url).content.decode()
        if presentation.rendered["type"] == "options":
            option = activity.revision.options.get(is_correct=True)
            answer = {"type": "option", "option_id": str(option.id)}
        else:
            activity.refresh_from_db()
            order = activity.payload["token_order_map"]
            answer = {"type": "tokens", "order": sorted(order, key=order.get)}
        services.submit_attempt(
            user=user, session_id=session.id, order=activity.order, presentation_id=str(presentation.id),
            idempotency_key=uuid.uuid4().hex, answer=answer,
        )
        html = client.get(url).content.decode()
        assert ("Mario: Ich heiße Mario." in html) == (activity == gist)
        assert "پاسخ تو" in html
        services.advance(user=user, session_id=session.id)


def test_each_grammar_point_is_practised_after_its_explanation(revised_packs):
    count = 0
    for pack in revised_packs:
        number = pack["lektion"]["number"]
        by_key = {item["key"]: item for item in pack["exercises"]}
        for night in pack["nights"]:
            beats = night["beats"]
            for index, beat in enumerate(beats):
                key = beat.get("exercise_key", "")
                if not key.startswith(f"a1-mobile-{number:02d}-") or not key.endswith("-choice"):
                    continue
                count += 1
                assert any(prior.get("payload", {}).get("reference_fa") for prior in beats[:index])
                assert by_key[key]["skill"] == "grammar"
                assert by_key[key]["policy"]["wrong_note_fa"]
                assert sum(correct for _, correct in by_key[key]["options"]) == 1
        lexical = [item for item in by_key.values() if "-word-context-" in item["key"]]
        assert len(lexical) == 4
        for item in lexical:
            template = item["prompt"]["template_de"]
            assert "___" in template
            assert item["policy"]["accepted"][0].casefold() not in template.casefold()
    assert count == 48
    with_missing_prerequisite = deepcopy(revised_packs[0])
    beats = with_missing_prerequisite["nights"][0]["beats"]
    beats[0], beats[1] = beats[1], beats[0]
    assert any(
        "prerequisite" in error or "قبل از آموزش" in error
        for error in validate_pack(with_missing_prerequisite)
    )


@pytest.mark.django_db
def test_teaching_runner_explains_grammar_answer(client, user, revised_lesson):
    session, _ = start_night_session(user=user, lesson=revised_lesson, night_number=1)
    client.force_login(user)
    url = reverse("learning:runner", args=[session.id])
    current = services.get_snapshot(user=user, session_id=session.id)["current"]
    while current.get("kind") == ActivityKind.DIALOG_READING:
        services.observe_activity(user=user, session_id=session.id, order=current["order"])
        current = services.get_snapshot(user=user, session_id=session.id)["current"]
    teaching = client.get(url).content.decode()
    assert "تلفظ · الفبا و نام" in teaching
    assert "Grammatik A1" in teaching
    assert "گفت‌وگوی نمونه" in teaching
    assert "اشتباه‌های رایج" in teaching
    assert "du یا Sie؟" in teaching
    assert "grammar-table" in teaching
    services.observe_activity(user=user, session_id=session.id, order=current["order"])
    while True:
        question = services.get_snapshot(user=user, session_id=session.id)["current"]
        if question["exercise"]["prompt"].get("template_de") == "Wie ___ Sie, bitte?":
            break
        activity = session.activities.get(order=question["order"])
        presentation = services.present_activity(user=user, session_id=session.id, order=question["order"])
        services.submit_attempt(
            user=user, session_id=session.id, order=question["order"], presentation_id=str(presentation.id),
            idempotency_key=uuid.uuid4().hex, answer={"type": "option", "option_id": str(activity.revision.options.get(is_correct=True).id)},
        )
        services.advance(user=user, session_id=session.id)
    assert question["exercise"]["prompt"]["template_de"] == "Wie ___ Sie, bitte?"
    activity = session.activities.get(order=question["order"])
    presentation = services.present_activity(user=user, session_id=session.id, order=question["order"])
    response, _ = services.submit_attempt(
        user=user, session_id=session.id, order=question["order"],
        presentation_id=str(presentation.id), idempotency_key=uuid.uuid4().hex,
        answer={"type": "option", "option_id": str(activity.revision.options.get(content__de="heißt").id)},
    )
    assert response.result == "incorrect"
    assert "مخاطب Sie است" in client.get(url).content.decode()


def _submit_current(user, session, *, correct=True, smooth=False):
    session.refresh_from_db()
    activity = session.current_activity
    presentation = services.present_activity(user=user, session_id=session.id, order=activity.order)
    activity.refresh_from_db()
    if presentation.rendered["type"] == "options":
        answer = {"type": "option", "option_id": str(activity.revision.options.filter(is_correct=correct).first().id)}
    elif presentation.rendered["type"] == "tokens":
        indexes = activity.payload["token_order_map"]
        answer = {"type": "tokens", "order": sorted(indexes, key=indexes.get)}
    else:
        answer = {"type": "text", "value": activity.revision.answer_policy.payload["accepted"][0]}
    args = dict(user=user, session_id=session.id, order=activity.order, presentation_id=str(presentation.id),
                idempotency_key=uuid.uuid4().hex, answer=answer, smooth=smooth)
    result, _ = services.submit_attempt(**args)
    return result, args


@pytest.mark.django_db
def test_mobile_smooth_submit_is_retryable_and_wrong_answer_keeps_question(user, revised_lesson):
    session, _ = start_night_session(user=user, lesson=revised_lesson, night_number=1)
    services.observe_activity(user=user, session_id=session.id, order=0)
    result, payload = _submit_current(user, session, smooth=True)
    assert result.result == "correct_independent"
    following = services.get_snapshot(user=user, session_id=session.id)
    assert following["current"]["exercise"]["rendered"] is not None
    assert following["recent_feedback"]["result"] == "correct_independent"
    assert services.submit_attempt(**payload)[1] is True
    assert Attempt.objects.filter(session=session).count() == 1
    wrong, _ = _submit_current(user, session, correct=False, smooth=True)
    assert wrong.result == "incorrect"
    snapshot = services.get_snapshot(user=user, session_id=session.id)
    assert snapshot["current"]["order"] == following["current"]["order"]
    assert snapshot["feedback"]["result"] == "incorrect"
    assert session.activities.filter(payload__has_key="repair").count() == 1


@pytest.mark.django_db
def test_goal_extras_unlock_after_teaching_and_delayed_result_records_once(user, revised_lesson):
    with pytest.raises(services.ConflictError):
        start_extra_practice(user=user, lesson=revised_lesson, night_number=1)
    with pytest.raises(services.ConflictError):
        start_night_session(user=user, lesson=revised_lesson, night_number=2)
    session, _ = start_night_session(user=user, lesson=revised_lesson, night_number=1)
    services.observe_activity(user=user, session_id=session.id, order=0)
    extras = start_extra_practice(user=user, lesson=revised_lesson, night_number=1)
    assert extras.activities.filter(kind=ActivityKind.EXERCISE).count() == 4
    assert extras.activities.filter(exercise__skill="listening").count() == 1
    assert start_extra_practice(user=user, lesson=revised_lesson, night_number=1).id == extras.id
    _submit_current(user, session)
    services.finish(user=user, session_id=session.id, force=True)
    cards = dict((card.skill, card) for card in ReviewCard.objects.filter(user=user, target_type="objective"))
    assert cards["retention_30d"].due_at - cards["retention_7d"].due_at == timedelta(days=23)
    delayed = cards["retention_7d"]
    delayed.due_at = timezone.now() - timedelta(seconds=1)
    delayed.save(update_fields=["due_at"])
    review, _ = services.start_review_session(user=user)
    assert review.current_activity.card_id == delayed.id
    result, data = _submit_current(user, review, smooth=True)
    assert result.result == "correct_independent"
    assert services.submit_attempt(**data)[1]
    delayed.refresh_from_db()
    review.refresh_from_db()
    assert delayed.state == ReviewCardState.SUSPENDED and delayed.events.count() == 1
    assert review.state == SessionState.COMPLETED


@pytest.mark.django_db
def test_reseed_can_add_content_at_an_archived_exercise_order(revised_lesson, revised_packs, tmp_path):
    updated = deepcopy(revised_packs[0])
    archived = next(item for item in updated["exercises"] if item["key"] == "a1-study-01-word-context-1")
    updated["exercises"].remove(archived)
    updated["exercises"].append({**archived, "key": f"{archived['key']}-new"})
    path = tmp_path / "changed-pack.json"
    path.write_text(json.dumps(updated, ensure_ascii=False), encoding="utf-8")
    call_command("seed_tutor_pack", path=str(path), verbosity=0)
    links = LessonExercise.objects.filter(
        lesson=revised_lesson, exercise__source__in=[
            f"starten-a1:v1:{archived['key']}", f"starten-a1:v1:{archived['key']}-new",
        ],
    ).values_list("order", flat=True)
    assert len(set(links)) == 2
    assert archived["order"] in links
