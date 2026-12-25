"""Night-session composition and seeding tests (plan §3/§5)."""
import json
import uuid

import pytest
from django.core.management import call_command
from django.urls import reverse

from apps.curriculum.models import Lesson, LessonBeat, LessonNight, Unit
from apps.curriculum.selectors import completed_lesson_ids, today_data
from apps.learning import services
from apps.learning.models import ActivityKind, LearningSession
from apps.learning.tutor import start_night_session


def _pack() -> dict:
    return {
        "schema_version": 1,
        "course": {"slug": "starten-wir-a1", "title_fa": "Starten Wir A1 — تست"},
        "lektion": {
            "number": 1,
            "unit_title_fa": "سلام و معرفی",
            "slug": "sw-test-l01",
            "title_fa": "Lektion 1 تست",
            "topic": "سلام",
            "summary_fa": "خلاصهٔ تست",
            "minutes": 300,
            "objectives": [["sw-test-1", "سلام کنم."], ["sw-test-2", "معرفی کنم."]],
        },
        "vocab": [
            {"kind": "lexeme", "pos": "noun", "base_form": "Name", "article": "der",
             "meaning_fa": "نام", "example_de": "Mein Name ist Ali."},
        ],
        "exercises": [
            {
                "key": "d1",
                "kind": "cloze_typed",
                "skill": "grammar",
                "prompt": {"source_de": "Ich ___ gut."},
                "policy": {"answer_kind": "text", "accepted": ["bin"]},
            },
        ],
        "media": [],
        "nights": [
            {
                "number": number,
                "title_fa": f"شب {number}",
                "estimated_minutes": 60,
                "beats": [
                    {"stable_key": f"n{number}-teach", "type": "teach", "minutes": 5,
                     "payload": {"title_fa": "کارت", "body_fa": "توضیح"}},
                    {"stable_key": f"n{number}-input", "type": "input", "minutes": 5,
                     "payload": {"title_fa": "ورودی", "lines": [
                         {"speaker": "A", "de": "Hallo."}, {"speaker": "B", "de": "Hi."}]}},
                    {"stable_key": f"n{number}-drill", "type": "drill", "minutes": 2, "exercise_key": "d1"},
                    {"stable_key": f"n{number}-wrap", "type": "wrap", "minutes": 2,
                     "payload": {"summary_fa": "خلاصه"}},
                ],
            }
            for number in range(1, 6)
        ],
    }


@pytest.fixture
def pack_path(tmp_path):
    path = tmp_path / "pack.json"
    path.write_text(json.dumps(_pack(), ensure_ascii=False), encoding="utf-8")
    return path


@pytest.fixture
def starten_lesson(pack_path, db):
    call_command("validate_tutor_pack", path=str(pack_path), verbosity=0)
    call_command("seed_tutor_pack", path=str(pack_path), verbosity=0)
    return Lesson.objects.get(slug="sw-test-l01")


@pytest.mark.django_db
def test_seed_is_idempotent(pack_path):
    call_command("seed_tutor_pack", path=str(pack_path), verbosity=0)
    lesson = Lesson.objects.get(slug="sw-test-l01")
    first = (lesson.nights.count(), LessonBeat.objects.filter(night__lesson=lesson).count())
    call_command("seed_tutor_pack", path=str(pack_path), verbosity=0)
    lesson.refresh_from_db()
    second = (lesson.nights.count(), LessonBeat.objects.filter(night__lesson=lesson).count())
    assert first == second == (5, 20)


@pytest.mark.django_db
def test_night_composition_and_resume(user, starten_lesson):
    session, created = start_night_session(user=user, lesson=starten_lesson, night_number=1)
    assert created is True
    assert session.night_number == 1
    assert session.time_budget_minutes == 60
    kinds = [activity.kind for activity in session.activities.order_by("order")]
    assert kinds == [
        ActivityKind.TEACH_CARD,
        ActivityKind.DIALOG_READING,
        ActivityKind.EXERCISE,
        ActivityKind.SUMMARY,
    ]
    with pytest.raises(services.ConflictError):
        start_night_session(user=user, lesson=starten_lesson, night_number=2)


@pytest.mark.django_db
def test_lesson_start_uses_the_configured_night_numbers(user, starten_lesson):
    starten_lesson.nights.exclude(number=5).delete()
    session, created = services.start_lesson_session(user=user, lesson=starten_lesson)
    assert created and session.night_number == 5


@pytest.mark.django_db
def test_snapshot_never_leaks_answer_keys(user, starten_lesson):
    session, _ = start_night_session(user=user, lesson=starten_lesson, night_number=1)
    snapshot = services.get_snapshot(user=user, session_id=session.id)
    serialized = json.dumps(snapshot, ensure_ascii=False)
    assert "accepted" not in serialized
    assert "is_correct" not in serialized
    assert "correct_order" not in serialized
    for activity in session.activities.all():
        payload = json.dumps(activity.payload, ensure_ascii=False)
        assert "accepted" not in payload
        assert "is_correct" not in payload


@pytest.mark.django_db
def test_teach_card_observation_advances(user, starten_lesson):
    session, _ = start_night_session(user=user, lesson=starten_lesson, night_number=1)
    services.observe_activity(user=user, session_id=session.id, order=0)
    session.refresh_from_db()
    assert session.current_activity.kind == ActivityKind.DIALOG_READING
    services.observe_activity(user=user, session_id=session.id, order=1)
    session.refresh_from_db()
    assert session.current_activity.kind == ActivityKind.EXERCISE


@pytest.mark.django_db
def test_session_is_one_open_session_per_lesson(user, starten_lesson):
    first, _ = start_night_session(user=user, lesson=starten_lesson, night_number=1)
    with pytest.raises(services.ConflictError):
        start_night_session(user=user, lesson=starten_lesson, night_number=5)
    assert LearningSession.objects.filter(user=user, lesson=starten_lesson).count() == 1


@pytest.mark.django_db
def test_start_night_view_redirects_to_runner(client, user, starten_lesson):
    client.force_login(user)
    get_response = client.get(f"/learn/starten/{starten_lesson.slug}/night/1/")
    assert get_response.status_code == 405
    response = client.post(f"/learn/starten/{starten_lesson.slug}/night/1/")
    assert response.status_code == 302
    assert "/learn/sessions/" in response.url
    assert LearningSession.objects.filter(user=user, night_number=1).exists()


@pytest.mark.django_db
def test_archive_api_starts_night_and_renders_runner(client, user, starten_lesson):
    client.force_login(user)
    response = client.post(f"/api/v1/archive/lessons/{starten_lesson.slug}/nights/1/")
    assert response.status_code == 200
    body = response.json()
    session = LearningSession.objects.get(user=user, night_number=1)
    assert body["redirect"] == f"/learn/sessions/{session.pk}/"
    assert 'id="runner-root"' in body["ui"]["html"]
    assert client.post("/api/v1/archive/exam/").json()["error"]["code"] == "locked"


@pytest.mark.django_db
def test_today_lists_starten_nights(client, user, starten_lesson):
    client.force_login(user)
    body = client.get("/today/").content.decode("utf-8")
    assert "امشب" in body
    assert "شروع شب" in body
    assert "نقشهٔ کامل A1" in body


@pytest.mark.django_db
def test_lesson_start_delegates_to_the_next_night(user, starten_lesson):
    first, _ = services.start_lesson_session(user=user, lesson=starten_lesson)
    assert first.night_number == 1
    services.finish(user=user, session_id=first.id, force=True)
    second, _ = services.start_lesson_session(user=user, lesson=starten_lesson)
    assert second.night_number == 2


@pytest.mark.django_db
def test_snapshot_exposes_night_time_and_position(user, starten_lesson):
    session, _ = start_night_session(user=user, lesson=starten_lesson, night_number=1)
    snapshot = services.get_snapshot(user=user, session_id=session.id)
    data = snapshot["session"]
    assert data["night_number"] == 1
    assert data["night_title_fa"]
    assert data["activity_index"] == 1
    assert data["activity_total"] == 3  # summary excluded from learner denominator
    assert data["estimated_remaining_minutes"] > 0
    assert data["stage_label_fa"] == "آموزش"


@pytest.mark.django_db
def test_runner_marks_ready_exercise_for_autopresent(client, user, starten_lesson):
    session, _ = start_night_session(user=user, lesson=starten_lesson, night_number=1)
    services.observe_activity(user=user, session_id=session.id, order=0)
    services.observe_activity(user=user, session_id=session.id, order=1)
    client.force_login(user)
    html = client.get(f"/learn/sessions/{session.id}/").content.decode()
    assert "data-autopresent" in html
    assert "شب ۱ از ۵" in html


@pytest.mark.django_db
def test_feedback_uses_one_advance_action(client, user, starten_lesson):
    session, _ = start_night_session(user=user, lesson=starten_lesson, night_number=1)
    services.observe_activity(user=user, session_id=session.id, order=0)
    services.observe_activity(user=user, session_id=session.id, order=1)
    presentation = services.present_activity(user=user, session_id=session.id, order=2)
    services.submit_attempt(
        user=user,
        session_id=session.id,
        order=2,
        presentation_id=str(presentation.id),
        idempotency_key=uuid.uuid4().hex,
        answer={"type": "text", "value": "bin"},
    )
    client.force_login(user)
    html = client.get(f"/learn/sessions/{session.id}/").content.decode()
    assert "درست" in html
    assert "بعدی" in html
    assert html.count(f'action="/learn/sessions/{session.id}/advance/"') == 1


@pytest.mark.django_db
def test_summary_offers_the_next_night(client, user, starten_lesson):
    session, _ = start_night_session(user=user, lesson=starten_lesson, night_number=1)
    services.finish(user=user, session_id=session.id, force=True)
    client.force_login(user)
    html = client.get(f"/learn/sessions/{session.id}/").content.decode()
    assert "شب ۱ از ۵ تمام شد" in html
    assert "ادامه به شب ۲" in html
    assert "امشب یاد گرفتی" in html
    assert html.count("data-summary-next") == 1


@pytest.mark.django_db
def test_summary_of_last_night_offers_first_night_of_next_lesson(client, user, starten_lesson):
    unit = Unit.objects.create(course=starten_lesson.unit.course, order=2, title_fa="درس دوم")
    next_lesson = Lesson.objects.create(unit=unit, slug="next-night-lesson", title_fa="درس دوم", status="published")
    LessonNight.objects.create(lesson=next_lesson, number=1, title_fa="شب نخست")
    for number in range(1, 5):
        LearningSession.objects.create(user=user, lesson=starten_lesson, state="completed", night_number=number)
    session, _ = start_night_session(user=user, lesson=starten_lesson, night_number=5)
    services.finish(user=user, session_id=session.id, force=True)
    client.force_login(user)
    page = client.get(reverse("learning:runner", args=[session.pk]))
    html = page.content.decode()
    assert html.count("data-summary-next") == 1
    assert "درس بعدی · درس دوم" in html
    assert reverse("api:archive_night", args=[next_lesson.slug, 1]) in html


@pytest.mark.django_db
def test_four_nights_do_not_complete_the_lesson(user, starten_lesson):
    for night_number in range(1, 5):
        LearningSession.objects.create(
            user=user,
            lesson=starten_lesson,
            mode="lesson",
            state="completed",
            night_number=night_number,
        )
    assert starten_lesson.id not in completed_lesson_ids(user)
    data = today_data(user)
    assert data["next_night"]["night_number"] == 5
    assert data["next_night"]["completed_nights"] == 4

    LearningSession.objects.create(
        user=user,
        lesson=starten_lesson,
        mode="lesson",
        state="completed",
        night_number=5,
    )
    assert starten_lesson.id in completed_lesson_ids(user)
    with pytest.raises(services.InvalidError):
        services.start_lesson_session(user=user, lesson=starten_lesson)


@pytest.mark.django_db
def test_finishing_night_schedules_review_cards(user, starten_lesson):
    from apps.reviews.models import ReviewCard

    session, _ = start_night_session(user=user, lesson=starten_lesson, night_number=1)
    for order in (0, 1):
        services.observe_activity(user=user, session_id=session.id, order=order)
    presentation = services.present_activity(user=user, session_id=session.id, order=2)
    services.submit_attempt(
        user=user,
        session_id=session.id,
        order=2,
        presentation_id=str(presentation.id),
        idempotency_key=uuid.uuid4().hex,
        answer={"type": "text", "value": "bin"},
    )
    summary = services.finish(user=user, session_id=session.id, force=True)
    assert summary["counts"]["correct_independent"] == 1
    assert summary["counts"]["skipped"] == 0
    assert ReviewCard.objects.filter(user=user).count() >= 1


