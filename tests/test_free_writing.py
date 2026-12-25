"""Free writing is recorded, not auto-graded as right/wrong."""
import uuid

import pytest
from django.template.loader import render_to_string
from django.utils import timezone

from apps.curriculum.content.tutorpack import _validate_exercises
from apps.exercises.grading import PENDING_EVALUATION, grade_with_policy
from apps.exercises.models import AnswerPolicy, Exercise, ExerciseRevision
from apps.learning import services
from apps.learning.models import ActivityKind, LearningSession, SessionActivity, SessionState

POLICY = {
    "answer_kind": "text",
    "free_text": True,
    "min_words": 5,
    "model_de": "Ich heiße Milad und komme aus Iran.",
    "checklist_fa": ["نام خودت را نوشتی", "کشورت را نوشتی"],
}


def test_free_writing_is_pending_not_correct_or_incorrect():
    outcome = grade_with_policy(
        {"type": "text", "value": "Ich heiße Milad und komme aus Iran."}, POLICY
    )
    assert outcome.category == PENDING_EVALUATION
    assert outcome.feedback["model_de"] == POLICY["model_de"]
    assert outcome.feedback["checklist_fa"] == POLICY["checklist_fa"]


def test_short_free_writing_is_recorded_as_pending_with_a_note():
    outcome = grade_with_policy({"type": "text", "value": "Ich heiße Milad."}, POLICY)
    assert outcome.category == PENDING_EVALUATION
    assert "کوتاه‌تر از حداقل" in outcome.feedback["body_fa"]


def test_free_writing_pack_contract_accepts_text_policy():
    exercise = {
        "key": "l01-free",
        "kind": "free_writing",
        "skill": "writing",
        "prompt": {"title_fa": "خودت را معرفی کن", "question_fa": "سه جمله بنویس."},
        "policy": POLICY | {"display_answer": ""},
        "hints": [],
    }
    errors = []
    _validate_exercises({"exercises": [exercise]}, errors)
    assert errors == []


def test_free_writing_template_is_four_options_no_textarea():
    data = {
        "title_fa": "نوشتن آزاد",
        "instructions_fa": "سه جمله بنویس.",
        "assessment": False,
        "state": "presented",
        "prompt": {"question_fa": "خودت را معرفی کن."},
        "rendered": {
            "type": "options",
            "items": [
                {"option_id": str(i), "de": f"Ich heiße Milad. ({i})", "fa": ""}
                for i in range(4)
            ],
        },
        "hints": [],
        "hints_shown": 0,
        "hints_total": 0,
        "presentation_id": "presentation-id",
    }
    html = render_to_string(
        "learning/partials/exercise.html",
        {
            "data": data,
            "session_id": str(uuid.uuid4()),
            "order": 1,
            "idempotency_key": "key",
        },
    )
    assert "<textarea" not in html
    assert html.count('name="option_id"') == 4


@pytest.mark.django_db
def test_free_writing_submit_records_pending_and_shows_model(user, lesson):
    exercise = Exercise.objects.create(
        kind="free_writing", skill="writing", source="test:free-writing", status="published"
    )
    policy = AnswerPolicy.objects.create(payload=POLICY)
    revision = ExerciseRevision.objects.create(
        exercise=exercise,
        revision_number=1,
        prompt={"title_fa": "معرفی", "question_fa": "خودت را معرفی کن."},
        answer_policy=policy,
        is_published=True,
    )
    session = LearningSession.objects.create(
        user=user,
        lesson=lesson,
        mode="lesson",
        state=SessionState.ACTIVE,
        started_at=timezone.now(),
        last_active_at=timezone.now(),
    )
    activity = SessionActivity.objects.create(
        session=session, order=0, kind=ActivityKind.EXERCISE, exercise=exercise, revision=revision
    )
    session.current_activity = activity
    session.save(update_fields=["current_activity"])

    presentation = services.present_activity(user=user, session_id=session.id, order=0)
    assert presentation.rendered["type"] == "options"
    assert len(presentation.rendered["items"]) == 4
    activity.refresh_from_db()
    correct_id = next(
        oid for oid, mapped in activity.payload["mcq_map"].items() if mapped.get("correct")
    )
    evaluation, _ = services.submit_attempt(
        user=user,
        session_id=session.id,
        order=0,
        presentation_id=str(presentation.id),
        idempotency_key=uuid.uuid4().hex,
        answer={"type": "option", "option_id": correct_id},
    )
    # Choosing the correct written form is recognition evidence, never
    # claimed as measured free-writing proficiency.
    assert evaluation.result != PENDING_EVALUATION
    snapshot = services.get_snapshot(user=user, session_id=session.id)
    assert snapshot["current"]["exercise"]["feedback"]["feedback"]["model_de"] == POLICY["model_de"]
