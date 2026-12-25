"""Phase 0 regression: deliberately wrong coverage must never look like completion.

Reuses the real A1 lesson-1 fixture shape (12 lessons, real CSV vocabulary,
authored grammar topics) and drives the public learning services only. No
attempt/result rows are updated directly.
"""
import uuid

import pytest
from django.core.management import call_command
from django.urls import reverse

from apps.curriculum.content.a1_topics import TOPICS
from apps.curriculum.models import Course, Lesson, Unit
from apps.curriculum.selectors import starten_exam_available
from apps.learning import a1_course, services
from apps.learning.models import (
    ActivityKind,
    LearningSession,
    ResultCategory,
    SessionState,
)
from apps.learning.snapshots import get_snapshot

ANSWER_KINDS = {ActivityKind.EXERCISE, ActivityKind.ASSESSMENT_ITEM, ActivityKind.REVIEW_WARMUP_ITEM}


@pytest.fixture
def roadmap_a1(db):
    course = Course.objects.create(slug="starten-wir-a1", title_fa="Starten wir", level="A1")
    lessons = {}
    for number in range(1, 13):
        unit = Unit.objects.create(course=course, order=number, title_fa=f"درس {number}")
        lessons[number] = Lesson.objects.create(
            unit=unit, slug=f"starten-a1-{number}", title_fa=f"درس {number}",
            title_de=f"Lektion {number}", status="published", level="A1",
        )
    call_command("import_vocabulary_csv", verbosity=0)
    return lessons


def _wrong_choice(activity):
    option = activity.revision.options.filter(is_correct=False).first()
    assert option is not None
    return {"type": "option", "option_id": str(option.pk)}


def _drive_session(user, session, *, bound=500):
    """Answer every item wrong through public services, ending the session."""
    step = 0
    while session.state != SessionState.COMPLETED:
        step += 1
        assert step < bound, "session did not terminate"
        session.refresh_from_db()
        activity = session.current_activity
        assert activity is not None
        if activity.kind == ActivityKind.SUMMARY:
            services.finish(user=user, session_id=session.pk)
            break
        if activity.kind in ANSWER_KINDS:
            presentation = activity.presentations.filter(is_open=True).first()
            if presentation is None:
                presentation = services.present_activity(
                    user=user, session_id=session.pk, order=activity.order,
                )
            services.submit_attempt(
                user=user, session_id=session.pk, order=activity.order,
                presentation_id=str(presentation.pk),
                idempotency_key=uuid.uuid4().hex,
                answer=_wrong_choice(activity),
            )
            session.refresh_from_db()
            if session.current_activity_id == activity.pk:
                nxt = services.advance(user=user, session_id=session.pk, expected_order=activity.order)
                services.prepare_activity(user=user, session_id=session.pk, activity=nxt)
        else:
            services.observe_activity(user=user, session_id=session.pk, order=activity.order, payload={})
            session.refresh_from_db()
            if session.state == SessionState.ACTIVE:
                services.prepare_activity(
                    user=user, session_id=session.pk, activity=session.current_activity,
                )
    session.refresh_from_db()
    assert session.state == SessionState.COMPLETED
    return session


@pytest.mark.django_db
def test_all_wrong_coverage_is_activity_not_achievement(client, user, roadmap_a1, monkeypatch):
    # This fixture has legacy-authored content (no authored checkpoint): the
    # Phase 0 guard describes lessons without a checkpoint. Phase 2 covers the
    # authored pilot lesson separately; disable the flag here to keep the two
    # evidence paths independent.
    from apps.learning import pilot

    monkeypatch.setattr(pilot, "ENABLED_LESSONS", set())
    lesson = roadmap_a1[1]
    entries = a1_course.entries_for(lesson)
    assert len(entries) == 64
    topics = list(TOPICS[1])
    assert len(topics) == 4

    # Cover every vocabulary word through the real quiz flow (12 per round).
    for _ in range(12):
        if a1_course.progress(user, [lesson])[0].study["tested"] == len(entries):
            break
        session = a1_course.start(user, lesson=lesson, action="vocab-quiz")
        _drive_session(user, session)

    # Cover each main grammar topic through the real grammar flow.
    for topic in topics:
        session = a1_course.start(user=user, lesson=lesson, action="grammar", part=topic.key)
        _drive_session(user, session)

    study = a1_course.progress(user, [lesson])[0].study
    assert study["words"] == len(entries)
    assert study["tested"] == len(entries)  # coverage is complete
    assert study["grammar_done"] == len(topics)  # activity coverage visible
    assert study["wrong"] == len(entries)
    assert study["independent"] == 0
    assert study["needs_review"] == len(entries)
    # Activity was recorded, but no objective/lesson achievement was earned.
    assert study["done"] is False
    assert study.get("checkpoint_achieved", False) is False
    assert study.get("needs_support", False) is True
    assert study.get("coverage_complete", False) is True
    assert LearningSession.objects.filter(user=user, state=SessionState.COMPLETED).count() >= 6

    client.force_login(user)
    path = client.get(reverse("curriculum:starten_path"))
    path_html = path.content.decode()
    assert "درس کامل شده" not in path_html
    assert "واژه‌های یادگرفته" not in path_html
    assert "واژه‌های تمرین‌شده" in path_html
    assert "پاسخ درست بدون راهنما" in path_html
    assert "نیازمند مرور" in path_html

    today = client.get(reverse("curriculum:today"))
    assert today.status_code == 200
    today_html = today.content.decode()
    assert "vocab-repair" in today_html  # a recovery action, not the next lesson
    lesson_detail = client.get(reverse("curriculum:a1_section", args=[lesson.slug, "vocabulary"]))
    detail_html = lesson_detail.content.decode()
    assert "واژه‌های تمرین‌شده" in detail_html
    assert "درس کامل" not in detail_html

    # The summary of the last failed session points to recovery.
    last = LearningSession.objects.filter(
        user=user, state=SessionState.COMPLETED, mode="a1_course", lesson=lesson,
    ).order_by("-completed_at").first()
    snapshot = get_snapshot(user=user, session_id=last.pk)
    action = snapshot["completion_navigation"]["primary"]
    assert "vocab-repair" in action.get("api", "") or "vocab-repair" in action.get("url", "")

    # Failed coverage must not unlock an exam (no checkpoint evidence exists).
    assert starten_exam_available(user, through_unit=1) is False
    assert starten_exam_available(user) is False

    # The policy adapter exposes the new, separate dimensions.
    detail = a1_course.progress(user, [lesson])[0].study
    assert detail["policy_version"] == "course-progress-v1"
    assert detail["checkpoint_achieved"] is False
    assert detail["coverage_complete"] is True
    assert detail["legacy_coverage_only"] in {True, False}
