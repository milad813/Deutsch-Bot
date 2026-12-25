"""Phase 2 pilot: A1 lesson 1 tap-only loop, end to end through real services."""
import uuid

import pytest
from django.core.management import call_command
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from apps.curriculum.content.a1_topics import TOPICS
from apps.curriculum.models import Course, Lesson, Unit
from apps.learning import course_progress, pilot, pilot_content, pilot_flow, services
from apps.learning.models import ActivityKind, LearningSession, ResultCategory, SessionState

ANSWER_KINDS = {ActivityKind.EXERCISE, ActivityKind.ASSESSMENT_ITEM, ActivityKind.REVIEW_WARMUP_ITEM}


@pytest.fixture
def real_course(db):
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


def _answer(activity, correct):
    option = activity.revision.options.filter(is_correct=correct).first()
    return {"type": "option", "option_id": str(option.pk)}, option


def _drive(user, session, policies, *, bound=200):
    """policies: list/callable choosing correct (bool) per exercise attempt."""
    step = 0
    while session.state != SessionState.COMPLETED:
        step += 1
        assert step < bound, "session did not terminate"
        session.refresh_from_db()
        activity = session.current_activity
        if activity.kind == ActivityKind.SUMMARY:
            services.finish(user=user, session_id=session.pk)
            break
        if activity.kind in ANSWER_KINDS:
            presentation = activity.presentations.filter(is_open=True).first()
            if presentation is None:
                presentation = services.present_activity(user=user, session_id=session.pk, order=activity.order)
            correct = (policies(activity) if callable(policies) else
                       policies if isinstance(policies, bool) else policies.get(activity.order, True))
            answer, option = _answer(activity, correct)
            services.submit_attempt(
                user=user, session_id=session.pk, order=activity.order,
                presentation_id=str(presentation.pk), idempotency_key=uuid.uuid4().hex,
                answer=answer, smooth=True,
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


def test_pilot_content_gates(real_course):
    assert pilot.is_enabled(real_course[1])
    assert not pilot.is_enabled(real_course[2])
    assert pilot_content.validate_content() == []
    content = pilot.content_for(real_course[1])
    assert len(content["checkpoint"]) == 12 and len(content["recovery"]) == 12
    assert all(len(task["options"]) == 4 for task in content["checkpoint"])
    assert sum(1 for task in content["practice"] if task["objective"] == content["optional_extension"]) == 1
    assert content["objectives"] == pilot.checkpoint_objectives(real_course[1])


@pytest.mark.django_db
def test_pilot_practice_loop_tap_only_resumes(client, user, real_course):
    lesson = real_course[1]
    client.force_login(user)
    page = client.get(reverse("curriculum:a1_section", args=[lesson.slug, "vocabulary"]))
    assert "آشنایی با هم‌کلاسی" in page.content.decode()
    assert "pilot_start" not in page.content.decode()
    assert page.content.count(b'name="viewport"') == 1
    response = client.post(reverse("curriculum:pilot_start", args=[lesson.slug, "pilot"]))
    assert response.status_code == 302
    session = LearningSession.objects.get(user=user, study_key=f"{lesson.slug}:pilot")
    assert session.current_activity.kind == ActivityKind.TEACH_CARD
    # First screen = encounter with replay and separate transcript control.
    runner = client.get(response.url)
    html = runner.content.decode()
    assert "data-speak" in html and "نمایش ترجمه (کمک)" in html
    # resume: a second POST returns the same open session
    second = client.post(reverse("curriculum:pilot_start", args=[lesson.slug, "pilot"]))
    assert second.url == response.url
    assert LearningSession.objects.filter(user=user, lesson=lesson, study_key__endswith=":pilot").count() == 1

    _drive(user, session, lambda activity: activity.kind != ActivityKind.EXERCISE or activity.order % 2 == 0)
    assert session.state == SessionState.COMPLETED
    study = pilot_flow.progress_snapshot(user, lesson)
    # practice only: no achievement claims
    assert study["checkpoint_achieved"] is False
    assert study["done"] is False
    # All pilot exercises are four-option and answerable by tap.
    assert all(a.revision.options.count() == 4 for a in session.activities.filter(kind="exercise"))
    report = client.get(reverse("curriculum:pilot_report", args=[lesson.slug]))
    assert report.status_code == 200
    assert "سنجش درس هنوز انجام نشده است" in report.content.decode()


@pytest.mark.django_db
def test_pilot_checkpoint_all_wrong_and_recovery(client, user, real_course):
    lesson = real_course[1]
    client.force_login(user)
    response = client.post(reverse("curriculum:pilot_start", args=[lesson.slug, "pilot-checkpoint"]))
    session = LearningSession.objects.get(user=user, study_key=f"{lesson.slug}:pilot-checkpoint")
    assert len([a for a in session.activities.all() if a.kind == "exercise"]) == 12
    _drive(user, session, False)
    study = pilot_flow.progress_snapshot(user, lesson)
    assert study["checkpoint_achieved"] is False and study["done"] is False
    assert study["needs_support"] is True
    # nothing in checkpoints passed
    for row in study["objective_progress"]:
        assert not row["demonstrated"]
    report = client.get(reverse("curriculum:pilot_report", args=[lesson.slug]))
    report_html = report.content.decode()
    assert "برای سنجش درس هنوز شواهد کافی نیست" in report_html
    assert "تمرین جبرانی" in report_html
    assert "هدف‌های اصلی درس" in report_html
    assert "دادهٔ کافی نداریم" in report_html  # no delayed evidence yet
    # fresh recovery checkpoint uses different items
    recovery = client.post(reverse("curriculum:pilot_start", args=[lesson.slug, "pilot-recovery"]))
    recovery_session = LearningSession.objects.get(user=user, study_key=f"{lesson.slug}:pilot-recovery")
    checkpoint_ids = set(session.activities.exclude(revision=None).values_list("revision_id", flat=True))
    recovery_ids = set(recovery_session.activities.exclude(revision=None).values_list("revision_id", flat=True))
    assert checkpoint_ids.isdisjoint(recovery_ids)
    _drive(user, recovery_session, True)
    study = pilot_flow.progress_snapshot(user, lesson)
    assert study["checkpoint_achieved"] is True and study["done"] is True


@pytest.mark.django_db
def test_pilot_strong_learner_checkpoint_then_probe(client, user, real_course):
    lesson = real_course[1]
    client.force_login(user)
    client.post(reverse("curriculum:pilot_start", args=[lesson.slug, "pilot-checkpoint"]))
    session = LearningSession.objects.get(user=user, study_key=f"{lesson.slug}:pilot-checkpoint")
    _drive(user, session, True)
    study = pilot_flow.progress_snapshot(user, lesson)
    assert study["checkpoint_achieved"] is True and study["done"] is True
    assert study["needs_support"] is False
    # 1-day window has not arrived yet -> pending, due is zero
    assert study["delayed"]["1d"]["pending"] is True
    assert study["delayed"]["1d"]["due"] == 0
    # Fast-forward: anchor exists and now is in the window
    import datetime as dt
    tz = timezone.now().tzinfo
    now = timezone.now() + dt.timedelta(hours=30)
    rows = course_progress.lesson_evidence(user, [lesson])
    summary = course_progress.summarize(rows, pilot.checkpoint_objectives(lesson), now=now)
    assert summary["checkpoint_achieved"] is True
    assert summary["delayed"]["1d"]["due"] > 0
    # start probe for the window; simulate "delivered 30h after the checkpoint"
    # by shifting the stored probe delivery timestamps (server ledger field,
    # not a client-supplied time) after the attempt is recorded.
    response = client.post(reverse("curriculum:pilot_start", args=[lesson.slug, "pilot-probe-1d"]))
    probe_session = LearningSession.objects.get(user=user, study_key=f"{lesson.slug}:pilot-probe-1d")
    _drive(user, probe_session, True)
    lesson.activities_shift = None
    from apps.learning.models import Attempt
    shift = dt.timedelta(hours=30)
    Attempt.objects.filter(session=probe_session).update(submitted_at=timezone.now() + shift)
    rows = course_progress.lesson_evidence(user, [lesson])
    summary = course_progress.summarize(rows, pilot.checkpoint_objectives(lesson), now=now)
    assert summary["delayed"]["1d"]["eligible"] == 3
    assert summary["delayed"]["1d"]["successes"] == 3
    assert summary["delayed"]["7d"]["pending"] is True


@pytest.mark.django_db
def test_pilot_summary_shows_demonstrated_and_next(client, user, real_course):
    lesson = real_course[1]
    client.force_login(user)
    client.post(reverse("curriculum:pilot_start", args=[lesson.slug, "pilot-checkpoint"]))
    session = LearningSession.objects.get(user=user, study_key=f"{lesson.slug}:pilot-checkpoint")
    _drive(user, session, True)
    summary = pilot_flow.attach_summary(user, session)
    assert summary["checkpoint_achieved"] is True
    assert len(summary["demonstrated"]) == 3
    navigation = client.get(reverse("learning:runner", args=[session.pk])).context["snapshot"]["completion_navigation"]
    assert navigation["primary"]["label"] in {"دیدن خلاصهٔ سنجش و گام بعدی", summary["next_action"]["label"]}
