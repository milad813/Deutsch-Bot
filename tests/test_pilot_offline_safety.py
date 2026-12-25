"""Phase 5: pilot checkpoint stays out of untrusted pre-answer HTML/JSON.

Offline practice bundles (vocabulary round) may include local feedback keys.
Checkpoint, placement, delayed probe and mock exam keys may not.
"""
import pytest
from django.core.management import call_command

from apps.curriculum.models import Course, Lesson, Unit
from apps.learning import pilot_flow, services
from apps.learning.models import ActivityKind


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


def _pilot_session(client, user, lesson, purpose):
    url = f"/lessons/{lesson.slug}/pilot/{purpose}/"
    return client.post(url)


@pytest.mark.django_db
def test_pilot_checkpoint_has_no_answer_keys_in_pre_answer_html(client, user, real_course):
    lesson = real_course[1]
    client.force_login(user)
    response = _pilot_session(client, user, lesson, "pilot-checkpoint")
    assert response.status_code == 302
    runner = client.get(response.url)
    html = runner.content.decode()
    body = runner.content
    assert 'name="option_id"' in html
    assert html.count("data-round-correct") == 0
    assert "data-round-question" not in html
    # Correctness is never present in the pre-answer presentation.
    session = runner.context["snapshot"]["session"]
    assert session["state"] == "active"
    for activity in runner.context["snapshot"]["activities"]:
        assert "correct" not in activity
    assert '"is_correct"' not in html
    # No pilot offline package includes the answer key.
    assert runner.context["vocabulary_round"] is None


@pytest.mark.django_db
def test_pilot_display_renders_four_full_width_options(client, user, real_course):
    lesson = real_course[1]
    client.force_login(user)
    response = _pilot_session(client, user, lesson, "pilot-checkpoint")
    runner = client.get(response.url)
    html = runner.content.decode()
    assert html.count('name="option_id"') == 4
    assert html.count('class="a1-option') >= 4
    assert html.count('class="a1-option a1-option-de"') == 4
    assert 'data-a1-question' in html
    assert "use_hint" not in html


@pytest.mark.django_db
def test_accessible_feedback_has_persian_rationale(client, user, real_course):
    lesson = real_course[1]
    client.force_login(user)
    response = client.post(f"/lessons/{lesson.slug}/pilot/pilot-checkpoint/")
    import re
    from apps.learning.models import LearningSession
    session = LearningSession.objects.get(user=user, study_key=f"{lesson.slug}:pilot-checkpoint")
    activity = session.activities.filter(kind=ActivityKind.EXERCISE).order_by("order").first()
    presentation = services.present_activity(user=user, session_id=session.pk, order=activity.order)
    wrong = activity.revision.options.filter(is_correct=False).first()
    services.submit_attempt(
        user=user, session_id=session.pk, order=activity.order,
        presentation_id=str(presentation.pk), idempotency_key="wrong-key",
        answer={"type": "option", "option_id": str(wrong.pk)},
    )
    runner = client.get(f"/learn/sessions/{session.pk}/")
    html = runner.content.decode()
    assert "نادرست" in html
    assert "پاسخ درست" in html or "body_fa" in html or "feedback" in runner.context["snapshot"]["feedback"]
    # A distractor-specific Persian rationale is recorded on the attempt.
    attempt = session.attempts.get()
    assert attempt.evaluation.feedback["body_fa"]
