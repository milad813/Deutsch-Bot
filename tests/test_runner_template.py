import re
import uuid
from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.learning import services
from apps.reviews.models import ReviewCard
from tests.test_learning_flow import _answer_for, _drive_to_first_exercise, _present_and_submit
from tests.test_reviews import finished_lesson_session


def _drive_to_exercise_kind(user, session, kind):
    while True:
        session.refresh_from_db()
        activity = session.current_activity
        if activity is None or activity.kind == "summary":
            raise AssertionError(f"exercise {kind} not found")
        if activity.kind == "exercise" and activity.revision.exercise.kind == kind:
            return activity
        if activity.kind == "exercise":
            presentation = services.present_activity(
                user=user, session_id=session.id, order=activity.order
            )
            services.submit_attempt(
                user=user,
                session_id=session.id,
                order=activity.order,
                presentation_id=str(presentation.id),
                idempotency_key=uuid.uuid4().hex,
                answer=_answer_for(session, activity.order, presentation),
            )
            services.advance(user=user, session_id=session.id)
        else:
            services.observe_activity(
                user=user, session_id=session.id, order=activity.order, payload={}
            )


def test_runner_renders_single_root_with_stage_rail(client, user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    client.force_login(user)

    response = client.get(reverse("learning:runner", args=[session.id]))
    html = response.content.decode()

    assert response.status_code == 200
    assert "session-page" in html
    assert html.count('id="runner-root"') == 1
    assert "session-layout" in html
    assert "session-rail" in html
    assert "stage-timeline" in html
    assert "action-bar" in html
    current_stage = re.search(
        r'<li\b[^>]*aria-current="step"[^>]*>(.*?)</li>', html, re.DOTALL
    )
    assert current_stage is not None
    assert "ورودی" in current_stage.group(1)


def test_runner_partial_keeps_single_root(client, user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    client.force_login(user)

    body = client.get(
        reverse("learning:runner", args=[session.id]) + "?partial=1"
    ).json()

    assert body["ok"] is True
    assert body["data"]["html"].count('id="runner-root"') == 1


def test_evaluated_exercise_shows_feedback_with_visible_prompt(client, user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    _drive_to_first_exercise(user, session)
    _present_and_submit(session, 2, _answer_for(session, 2))
    client.force_login(user)

    html = client.get(reverse("learning:runner", args=[session.id])).content.decode()

    assert html.index('class="answered-prompt"') < html.index('id="session-feedback"')
    assert "نمایش سؤال" not in html
    assert 'name="option_id"' not in html
    assert "ارسال پاسخ" not in html
    assert "data-runner-form" in html
    assert f'/api/v1/sessions/{session.id}/advance/' in html


def test_evaluated_review_item_keeps_prompt_visible_and_offers_advance(
    client, user, finished_lesson_session
):
    ReviewCard.objects.filter(user=user).update(due_at=timezone.now() - timedelta(minutes=5))
    session, _ = services.start_review_session(user=user)
    activity = session.current_activity
    presentation = services.present_activity(
        user=user, session_id=session.id, order=activity.order
    )
    if activity.payload["direction"] == "recognition":
        answer = {
            "type": "option",
            "option_id": str(activity.payload["policy"]["correct_option"]),
        }
    else:
        answer = {"type": "text", "value": activity.payload["target"]["base_form"]}
    services.submit_attempt(
        user=user,
        session_id=session.id,
        order=activity.order,
        presentation_id=str(presentation.id),
        idempotency_key=uuid.uuid4().hex,
        answer=answer,
    )
    client.force_login(user)

    html = client.get(reverse("learning:runner", args=[session.id])).content.decode()

    assert 'class="answered-prompt"' in html
    assert 'name="option_id"' not in html
    assert 'name="answer"' not in html
    assert f'/api/v1/sessions/{session.id}/advance/' in html


def test_token_partial_renders_enabled_no_javascript_fallback(client, user, lesson):
    """Reorder is four sentence options; plain POST works without JS."""
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    activity = _drive_to_exercise_kind(user, session, "reorder")
    presentation = services.present_activity(
        user=user, session_id=session.id, order=activity.order
    )
    client.force_login(user)
    html = client.get(reverse("learning:runner", args=[session.id])).content.decode()
    assert presentation.rendered["type"] == "options"
    assert len(presentation.rendered["items"]) == 4
    for item in presentation.rendered["items"]:
        assert f'value="{item["option_id"]}"' in html
        assert item["de"] in html
    assert 'name="token_order' not in html


def test_no_javascript_token_order_form_completes_exercise(client, user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    activity = _drive_to_exercise_kind(user, session, "reorder")
    presentation = services.present_activity(
        user=user, session_id=session.id, order=activity.order
    )
    client.force_login(user)
    activity.refresh_from_db()
    expected = activity.revision.answer_policy.payload["correct_order"]
    correct_id = next(
        oid for oid, mapped in activity.payload["mcq_map"].items()
        if mapped.get("order") == expected
    )
    response = client.post(
        reverse("learning:submit", args=[session.id, activity.order]),
        {
            "presentation_id": str(presentation.id),
            "idempotency_key": uuid.uuid4().hex,
            "answer_type": "option",
            "option_id": correct_id,
        },
    )
    assert response.status_code == 302
    activity.refresh_from_db()
    assert activity.result == "correct_independent"


def test_text_answer_input_does_not_force_open_mobile_keyboard(client, user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    while True:
        activity = session.current_activity
        if (
            activity.kind in {"exercise", "assessment_item"}
            and activity.revision.exercise.kind == "typed_recall"
        ):
            services.present_activity(user=user, session_id=session.id, order=activity.order)
            break
        if activity.kind == "exercise":
            presentation = services.present_activity(
                user=user, session_id=session.id, order=activity.order
            )
            services.submit_attempt(
                user=user,
                session_id=session.id,
                order=activity.order,
                presentation_id=str(presentation.id),
                idempotency_key=uuid.uuid4().hex,
                answer=_answer_for(session, activity.order, presentation),
            )
            services.advance(user=user, session_id=session.id)
        else:
            services.observe_activity(
                user=user, session_id=session.id, order=activity.order, payload={}
            )
        session.refresh_from_db()
    client.force_login(user)

    html = client.get(reverse("learning:runner", args=[session.id])).content.decode()
    # Tap-only: no text answer field (mobile keyboard never opens).
    assert 'name="answer"' not in html
    assert html.count('name="option_id"') >= 4
