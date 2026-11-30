"""A1 cumulative exam: composition, isolation from FSRS, and HTTP start."""
from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.curriculum.models import Course, LessonBeat, LessonNight, Unit
from apps.curriculum.selectors import starten_exam_available
from apps.exercises.models import LessonExercise
from apps.learning import services
from apps.learning.exam import apply_writing_form, exam_snapshot, finalize_exam, sync_exam
from apps.learning.models import (
    ActivityKind,
    ActivityState,
    ExamRun,
    ExamSection,
    LearningSession,
    ResultCategory,
    SessionActivity,
    SessionMode,
    SessionState,
)
from apps.learning.tutor import start_a1_exam
from apps.reviews.models import ReviewCard


@pytest.mark.django_db
def test_a1_exam_uses_assessment_and_schedules_no_cards(user, lesson):
    course = Course.objects.create(slug="starten-wir-a1", title_fa="Starten Wir A1", status="published")
    unit = Unit.objects.create(course=course, order=1, title_fa="Lektion 1")
    lesson.unit = unit
    lesson.status = "published"
    lesson.save(update_fields=["unit", "status"])

    night = LessonNight.objects.create(
        lesson=lesson, number=5, title_fa="آزمون", estimated_minutes=60
    )
    exercise = lesson.exercises.first().exercise
    LessonExercise.objects.filter(lesson=lesson, exercise=exercise).update(
        stage=LessonExercise.Stage.ASSESSMENT
    )
    LessonBeat.objects.create(
        night=night,
        order=1,
        beat_type="assessment",
        stable_key="test-exam-item",
        payload={},
        exercise_keys=[exercise.source],
    )

    session, created = start_a1_exam(user=user)
    assert created is True
    kinds = list(session.activities.order_by("order").values_list("kind", flat=True))
    assert kinds[0] == "teach_card"
    assert kinds[-1] == "summary"
    assert "assessment_item" in kinds
    assert set(kinds[1:-1]) == {"assessment_item"}

    services.finish(user=user, session_id=session.id, force=True)
    assert ReviewCard.objects.filter(user=user).count() == 0


@pytest.mark.django_db
def test_a1_exam_view_requires_post(client, user):
    client.force_login(user)
    assert client.get(reverse("learning:a1_exam")).status_code == 405
    assert client.post(reverse("learning:a1_exam")).status_code == 302


@pytest.mark.django_db
def test_exam_gate_ignores_unrelated_and_unscheduled_nights(user, lesson):
    LearningSession.objects.bulk_create(
        LearningSession(user=user, lesson=lesson, state=SessionState.COMPLETED, night_number=number)
        for number in range(1, 61)
    )
    assert not starten_exam_available(user)

    course = Course.objects.create(slug="starten-wir-a1", title_fa="Starten Wir A1", status="published")
    lesson.unit = Unit.objects.create(course=course, order=1, title_fa="Lektion 1")
    lesson.save(update_fields=["unit"])
    assert not starten_exam_available(user, through_unit=4)


def _session(user, *, started=None):
    now = timezone.now()
    return LearningSession.objects.create(
        user=user, mode=SessionMode.REVIEW, state=SessionState.ACTIVE,
        time_budget_minutes=45, started_at=started or now, last_active_at=now,
    )


def _run(user, session, *, now=None):
    now = now or timezone.now()
    return ExamRun.objects.create(
        user=user, session=session, started_at=now - timedelta(minutes=5),
        deadline_at=now + timedelta(minutes=40),
    )


def _activity(session, order, section=None, *, result="", state=ActivityState.READY):
    return SessionActivity.objects.create(
        session=session, order=order, kind=ActivityKind.ASSESSMENT_ITEM,
        payload={"schema_version": 1, "exam": True, "exam_section": section} if section else {"schema_version": 1},
        state=state, result=result,
    )


def test_finalize_scores_sections_and_pass_threshold(user):
    now = timezone.now()
    session = _session(user)
    run = _run(user, session, now=now)
    sections = [
        ExamSection.objects.create(run=run, key="hoeren", order=0, points_max=35,
                                   starts_at=now, deadline_at=now + timedelta(minutes=10)),
        ExamSection.objects.create(run=run, key="lesen", order=1, points_max=35,
                                   starts_at=now, deadline_at=now + timedelta(minutes=20)),
        ExamSection.objects.create(run=run, key="schreiben", order=2, points_max=30,
                                   starts_at=now, deadline_at=now + timedelta(minutes=30)),
    ]
    activities = []
    for section, correct_count in (("hoeren", 6), ("lesen", 6)):
        for index in range(7):
            result = (
                ResultCategory.CORRECT_INDEPENDENT if index < correct_count else ResultCategory.INCORRECT
            )
            activities.append(_activity(session, len(activities) + 1, section,
                                         result=result, state=ActivityState.EVALUATED))
    summary = finalize_exam(session, activities, now)
    run.refresh_from_db()
    assert summary["total_points"] == 60.0
    assert run.passed is True
    assert summary["writing_pending"] is False

    incorrect = finalize_exam(session, activities, now)  # idempotent recompute
    assert incorrect["total_points"] == 60.0


def test_writing_self_check_adds_points_and_unlocks_pass(user):
    now = timezone.now()
    session = _session(user)
    run = _run(user, session, now=now)
    ExamSection.objects.create(run=run, key="hoeren", order=0, points_max=35,
                               starts_at=now, deadline_at=now + timedelta(minutes=10))
    writing = ExamSection.objects.create(
        run=run, key="schreiben", order=1, points_max=30,
        starts_at=now, deadline_at=now + timedelta(minutes=30),
        detail={"tasks": [{"gate": True, "checklist": ["تشکر"], "checked": [False],
                           "confirmed": False, "points": 15.0}]},
        points_earned=15,
    )
    apply_writing_form(run, {"check_0_0": "on"})
    writing.refresh_from_db()
    run.refresh_from_db()
    assert writing.detail["tasks"][0]["confirmed"] is True
    assert run.total_points == 30
    assert run.passed is False


def test_sync_exam_skips_expired_section_and_moves_pointer(user):
    now = timezone.now()
    session = _session(user, started=now - timedelta(minutes=20))
    run = _run(user, session, now=now)
    hoeren = ExamSection.objects.create(
        run=run, key="hoeren", order=0, points_max=35,
        starts_at=now - timedelta(minutes=10), deadline_at=now - timedelta(minutes=1),
    )
    ExamSection.objects.create(
        run=run, key="lesen", order=1, points_max=35,
        starts_at=now, deadline_at=now + timedelta(minutes=10),
    )
    first = _activity(session, 1, "hoeren")
    second = _activity(session, 2, "lesen", state=ActivityState.READY)
    session.current_activity = first
    session.save(update_fields=["current_activity"])
    sync_exam(session, now)
    first.refresh_from_db()
    hoeren.refresh_from_db()
    session.refresh_from_db()
    assert first.state == ActivityState.SKIPPED
    assert hoeren.status == ExamSection.Status.EXPIRED
    assert session.current_activity_id == second.id


def test_exam_snapshot_exposes_seconds_but_no_answers(user):
    now = timezone.now()
    session = _session(user)
    run = _run(user, session, now=now)
    ExamSection.objects.create(run=run, key="hoeren", order=0, points_max=35,
                               starts_at=now, deadline_at=now + timedelta(minutes=10))
    current = _activity(session, 1, "hoeren", state=ActivityState.PRESENTED)
    block = exam_snapshot(run, current, now=now)
    assert block["section_label"] == "شنیدن"
    assert block["remaining_sec"] == 600
    assert "answers" not in block and "correct" not in block


@pytest.mark.django_db
def test_exam_result_page_is_owner_only(client, user, second_user):
    session = _session(user)
    run = ExamRun.objects.create(
        user=user, session=session,
        started_at=timezone.now() - timedelta(minutes=50),
        deadline_at=timezone.now() - timedelta(minutes=5),
        status=ExamRun.Status.SUBMITTED,
    )
    client.force_login(second_user)
    assert client.get(reverse("learning:exam_result", args=[run.id])).status_code == 404
    client.force_login(user)
    response = client.get(reverse("learning:exam_result", args=[run.id]))
    assert response.status_code == 200
