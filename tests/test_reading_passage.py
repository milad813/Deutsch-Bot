"""Reading questions must carry their source text into the exercise page."""
import pytest

from apps.learning import services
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
