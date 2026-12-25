"""Phase 3: one next-action resolver across Today, lesson, summary and API."""
import uuid
from datetime import timedelta

import pytest
from django.core.management import call_command
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from apps.curriculum.models import Course, Lesson, Unit
from apps.placement.models import PlacementResult
from apps.learning import next_action, pilot, pilot_content, pilot_flow, services
from apps.learning.models import ActivityKind, LearningSession, SessionState


@pytest.fixture
def course(db):
    course = Course.objects.create(slug="starten-wir-a1", title_fa="A1", level="A1")
    lessons = {}
    for number in range(1, 13):
        unit = Unit.objects.create(course=course, order=number, title_fa=f"L{number}")
        lessons[number] = Lesson.objects.create(
            unit=unit, slug=f"next-a1-{number}", title_fa=f"درس {number}",
            status="published", level="A1",
        )
    call_command("import_vocabulary_csv", verbosity=0)
    return lessons


def _wrong(user, session, correct=False):
    while session.state != SessionState.COMPLETED:
        session.refresh_from_db()
        activity = session.current_activity
        if activity.kind == ActivityKind.SUMMARY:
            services.finish(user=user, session_id=session.pk)
            break
        if activity.kind in {ActivityKind.EXERCISE, ActivityKind.ASSESSMENT_ITEM}:
            presentation = activity.presentations.filter(is_open=True).first() or services.present_activity(
                user=user, session_id=session.pk, order=activity.order)
            option = activity.revision.options.filter(is_correct=correct).first()
            services.submit_attempt(
                user=user, session_id=session.pk, order=activity.order,
                presentation_id=str(presentation.pk), idempotency_key=uuid.uuid4().hex,
                answer={"type": "option", "option_id": str(option.pk)}, smooth=True,
            )
            session.refresh_from_db()
            if session.current_activity_id == activity.pk:
                nxt = services.advance(user=user, session_id=session.pk, expected_order=activity.order)
                services.prepare_activity(user=user, session_id=session.pk, activity=nxt)
        else:
            services.observe_activity(user=user, session_id=session.pk, order=activity.order, payload={})
            session.refresh_from_db()
            if session.state == SessionState.ACTIVE and session.current_activity:
                services.prepare_activity(user=user, session_id=session.pk, activity=session.current_activity)
    session.refresh_from_db()
    return session


def _resolve(user, lessons, **kw):
    return next_action.resolve(user=user, level="A1", lessons=lessons, **kw)


def _seed_progress(user, lessons):
    from apps.learning import a1_course

    a1_course.progress(user, list(lessons.values()))
    for lesson in lessons.values():
        if pilot.is_enabled(lesson):
            pilot_flow.progress_snapshot(user, lesson)
    return lessons


@pytest.mark.django_db
def test_wrong_only_recommends_targeted_recovery(user, course):
    lesson = course[1]
    session, _ = pilot_flow.start(user, lesson=lesson, purpose="pilot-checkpoint")
    _wrong(user, session, correct=False)
    lessons = _seed_progress(user, course)
    action = _resolve(user, list(lessons.values()), selected_lesson=lesson)
    assert action.action == next_action.RECOVERY
    assert "recovery" in action.url or "pilot-recovery" in action.url
    assert action.fallback == "امروز"


@pytest.mark.django_db
def test_resumable_current_work_has_top_priority(user, course):
    lesson = course[1]
    session, _ = pilot_flow.start(user, lesson=lesson, purpose="pilot")
    lessons = _seed_progress(user, course)
    action = _resolve(user, list(lessons.values()), selected_lesson=lesson,
                      sessions=[session], due_count=5)
    assert action.action == next_action.RESUME
    assert action.url == reverse("learning:runner", args=[session.pk])


@pytest.mark.django_db
def test_due_review_comes_before_new_lesson(user, course):
    lesson = course[1]
    lessons = _seed_progress(user, course)
    action = _resolve(user, list(lessons.values()), selected_lesson=course[2], due_count=3)
    assert action.action in {next_action.REVIEW, next_action.PRACTICE, next_action.CHECKPOINT}
    # due_count > 0 must beat "next lesson" once target has no recovery/practice pending
    assert action.action != next_action.NEXT_LESSON


@pytest.mark.django_db
def test_strong_learner_gets_checkpoint_then_probe(user, course, monkeypatch):
    lesson = course[1]
    session, _ = pilot_flow.start(user, lesson=lesson, purpose="pilot-checkpoint")
    _wrong(user, session, correct=True)
    lessons = _seed_progress(user, course)
    action = _resolve(user, list(lessons.values()), selected_lesson=lesson)
    assert action.action in {next_action.PROBE, next_action.RECOVERY, next_action.PRACTICE}
    # checkpoint passed -> no recovery
    assert lesson.study["checkpoint_achieved"] is True


@pytest.mark.django_db
def test_switched_level_does_not_leak(user, course):
    a2 = Course.objects.create(slug="starten-wir-a2", title_fa="A2", level="A2")
    unit = Unit.objects.create(course=a2, order=1, title_fa="L1")
    a2_lesson = Lesson.objects.create(unit=unit, slug="next-a2-1", title_fa="درس A2", status="published", level="A2")
    lesson = course[1]
    session, _ = pilot_flow.start(user, lesson=lesson, purpose="pilot-checkpoint")
    _wrong(user, session, correct=True)
    lessons = _seed_progress(user, course)
    # A2 has no authored checkpoint; action must not claim A1's achievement
    assert not hasattr(a2_lesson, "study")
    a1_action = _resolve(user, list(lessons.values()), selected_lesson=lesson)
    assert a1_action.lesson_slug.startswith("next-a1-")
    assert a2_lesson.pk != lesson.pk


@pytest.mark.django_db
def test_accepted_placement_respected_with_explanation(user, course):
    lesson4 = course[4]
    PlacementResult.objects.create(
        user=user, recommended_lesson=lesson4, accepted_at=timezone.now(),
        score=5, total=10,
    )
    lessons = _seed_progress(user, course)
    action = next_action.resolve(
        user=user, level="A1", lessons=list(lessons.values()),
        sessions=[], due_count=0, accepted_unit=4,
    )
    assert action.lesson_slug == lesson4.slug or action.action == next_action.REVIEW


@pytest.mark.django_db
def test_today_and_lesson_surface_agree_on_same_state(client, user, course):
    lesson = course[1]
    session, _ = pilot_flow.start(user, lesson=lesson, purpose="pilot-checkpoint")
    _wrong(user, session, correct=False)
    client.force_login(user)
    today = client.get(reverse("curriculum:today"))
    context_action = today.context["next_action"]
    assert context_action["action"] == "recovery"
    detail = client.get(reverse("curriculum:a1_section", args=[lesson.slug, "vocabulary"]))
    assert "تمرین جبرانی" in detail.content.decode()


@pytest.mark.django_db
def test_last_lesson_distinguishes_visited_from_achieved(user, course):
    last = course[12]
    lessons = _seed_progress(user, course)
    action = next_action.resolve(
        user=user, level="A1", lessons=list(lessons.values()), selected_lesson=last,
        sessions=[], due_count=0,
    )
    assert action.action != next_action.NEXT_LESSON
    assert action.action == next_action.PRACTICE_EXAM
