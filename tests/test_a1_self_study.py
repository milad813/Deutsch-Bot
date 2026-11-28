"""Regression tests for the redesigned Starten Wir path."""
import csv
import json
import uuid
from pathlib import Path

import pytest
from django.core.management import call_command
from django.urls import reverse

from apps.accounts.export import build_export
from apps.curriculum.content.a1_self_study import build_self_study_pack, self_study_gaps
from apps.curriculum.content.tutorpack import load_pack, validate_pack
from apps.curriculum.models import Lesson
from apps.exercises.grading import grade_with_policy
from apps.learning import services
from apps.learning.models import ActivityKind, GoetheSampleResult
from apps.learning.tutor import start_night_session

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


def test_revised_course_has_independent_tasks_and_only_two_sample_nights(revised_packs):
    assert [pack["lektion"]["number"] for pack in revised_packs] == list(range(1, 13))
    sample_nights = []
    for pack in revised_packs:
        assert validate_pack(pack) == []
        assert self_study_gaps(pack) == []
        orders = [item["order"] for item in pack["exercises"]]
        assert len(set(orders)) == len(orders)
        for night in pack["nights"]:
            for beat in night["beats"]:
                payload = beat.get("payload", {})
                assert not payload.get("workbook")
                assert "-fluency-" not in beat["stable_key"]
                if night["number"] < 5 and beat["type"] == "input":
                    assert payload.get("speaking")
                if payload.get("goethe_sample"):
                    sample_nights.append((pack["lektion"]["number"], night["number"], night["estimated_minutes"]))
    assert sample_nights == [(12, 4, 45), (12, 5, 35)]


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
def test_contextual_audio_transcript_appears_after_typed_detail_only(client, user, revised_lesson):
    session, _ = start_night_session(user=user, lesson=revised_lesson, night_number=1)
    gist, detail = list(session.activities.order_by("order")[:2])
    assert gist.kind == detail.kind == ActivityKind.EXERCISE
    assert gist.exercise.kind == "listening_choice" and detail.exercise.skill == "listening"
    client.force_login(user)
    url = reverse("learning:runner", args=[session.id])

    for activity in (gist, detail):
        presentation = services.present_activity(user=user, session_id=session.id, order=activity.order)
        assert "Mario: Ich heiße Mario." not in client.get(url).content.decode()
        answer = {"type": "text", "value": "Amanda"}
        if activity == gist:
            option = activity.revision.options.get(is_correct=True)
            answer = {"type": "option", "option_id": str(option.id)}
        services.submit_attempt(
            user=user, session_id=session.id, order=activity.order, presentation_id=str(presentation.id),
            idempotency_key=uuid.uuid4().hex, answer=answer,
        )
        html = client.get(url).content.decode()
        assert ("Mario: Ich heiße Mario." in html) == (activity == detail)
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
                if not key.startswith(f"a1-study-{number:02d}-grammar-"):
                    continue
                count += 1
                assert any(prior.get("payload", {}).get("reference_fa") for prior in beats[:index])
                policy = by_key[key]["policy"]
                assert by_key[key]["skill"] == "grammar"
                assert grade_with_policy({"type": "text", "value": policy["accepted"][0]}, policy).category == "correct_independent"
                assert grade_with_policy({"type": "text", "value": "andere Antwort"}, policy).feedback["body_fa"]
        lexical = [item for item in by_key.values() if "-word-context-" in item["key"]]
        assert len(lexical) == 4
        for item in lexical:
            template = item["prompt"]["template_de"]
            assert "___" in template
            assert item["policy"]["accepted"][0].casefold() not in template.casefold()
    assert count == 48


@pytest.mark.django_db
def test_teaching_runner_explains_grammar_answer(client, user, revised_lesson):
    session, _ = start_night_session(user=user, lesson=revised_lesson, night_number=1)
    client.force_login(user)
    url = reverse("learning:runner", args=[session.id])
    for order in (0, 1):
        services.mark_unavailable(user=user, session_id=session.id, order=order)
    current = services.get_snapshot(user=user, session_id=session.id)["current"]
    while current.get("kind") == ActivityKind.DIALOG_READING:
        services.observe_activity(user=user, session_id=session.id, order=current["order"])
        current = services.get_snapshot(user=user, session_id=session.id)["current"]
    teaching = client.get(url).content.decode()
    assert "تلفظ · الفبا و نام" in teaching
    assert "Grammatik A1" in teaching
    assert "گفت‌وگوی نمونه" in teaching
    services.observe_activity(user=user, session_id=session.id, order=current["order"])
    question = services.get_snapshot(user=user, session_id=session.id)["current"]
    assert question["exercise"]["prompt"]["template_de"] == "Wie ___ Sie, bitte?"
    presentation = services.present_activity(user=user, session_id=session.id, order=question["order"])
    response, _ = services.submit_attempt(
        user=user, session_id=session.id, order=question["order"],
        presentation_id=str(presentation.id), idempotency_key=uuid.uuid4().hex,
        answer={"type": "text", "value": "heißt"},
    )
    assert response.result == "incorrect"
    assert "مخاطب Sie است" in client.get(url).content.decode()
