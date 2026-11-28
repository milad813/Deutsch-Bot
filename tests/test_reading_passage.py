"""Reading questions must carry their source text into the exercise page."""
import pytest

from apps.curriculum.content.a1.l02_zahlen_und_buchstabieren import SPEC
from apps.curriculum.content.builder import build_lesson
from apps.learning import services
from apps.learning.models import ActivityKind
from tests.test_learning_flow import _drive_to_first_exercise

pytestmark = pytest.mark.django_db


def test_reading_question_renders_its_passage(client, user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    activity = _drive_to_first_exercise(user, session)
    assert activity.revision.exercise.kind == "reading_question"

    revision = activity.revision
    revision.prompt = {
        **revision.prompt,
        "text_de": "Daniel kommt aus der Schweiz. Er wohnt in Bern.",
        "text_fa": "دانیل اهل سوئیس است. او در برن زندگی می‌کند.",
        "glossary": [{"de": "die Schweiz", "fa": "سوئیس"}],
    }
    revision.save(update_fields=["prompt"])

    snapshot = services.get_snapshot(user=user, session_id=session.id)
    rendered_prompt = snapshot["current"]["exercise"]["prompt"]
    assert rendered_prompt["text_de"].startswith("Daniel kommt")
    assert rendered_prompt["text_fa"].startswith("دانیل")

    client.force_login(user)
    html = client.get(f"/learn/sessions/{session.id}/").content.decode()
    assert "Daniel kommt aus der Schweiz." in html
    assert "دانیل اهل سوئیس است." in html
    assert "واژه‌نامهٔ متن" in html
    assert "Reading passage: visible" not in html


@pytest.mark.parametrize("inline", [False, True])
def test_number_lesson_shows_its_dialogue_next_to_the_question(client, user, inline):
    lesson = build_lesson(SPEC, course_slug="a1-foundation", source_prefix="test:a1-numbers").lesson
    if not inline:
        revision = lesson.exercises.get(exercise__kind="reading_question").exercise.published_revision
        revision.prompt.pop("dialogue_inline")
        revision.save(update_fields=["prompt"])
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    assert session.activities.filter(kind=ActivityKind.DIALOG_READING).exists() is not inline
    services.observe_activity(user=user, session_id=session.id, order=0)
    if not inline:
        services.observe_activity(user=user, session_id=session.id, order=1)
    session.refresh_from_db()
    activity = session.current_activity
    assert not activity.revision.prompt.get("text_de")

    client.force_login(user)
    html = client.get(f"/learn/sessions/{session.id}/").content.decode()
    assert "مولایی چند سال دارد؟" in html
    assert "Ich bin 27 Jahre alt." in html
    assert "Reading passage: visible" not in html
