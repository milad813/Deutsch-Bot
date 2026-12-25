"""View-level tests: ownership (AC24) and RTL/LTR templates (AC30, AC39)."""
import uuid

import pytest
from django.template.loader import render_to_string
from django.test import RequestFactory
from django.urls import reverse

from apps.exercises.models import RevisionOption
from apps.learning import services
from tests.test_learning_flow import _drive_to_first_exercise


@pytest.fixture
def logged_in_client(client, user):
    client.force_login(user)
    return client


def _other_user_session(second_user, lesson):
    session, _ = services.start_lesson_session(user=second_user, lesson=lesson)
    return session


def test_ac24_cannot_open_other_users_session(logged_in_client, second_user, lesson):
    session = _other_user_session(second_user, lesson)
    response = logged_in_client.get(reverse("learning:runner", args=[session.id]))
    assert response.status_code == 404


def test_ac24_cannot_mutate_other_users_session(logged_in_client, second_user, lesson):
    session = _other_user_session(second_user, lesson)
    url = reverse("learning:present", args=[session.id, 0])
    response = logged_in_client.post(url)
    assert response.status_code == 302  # rejected with a Persian error message
    session.refresh_from_db()
    assert session.current_activity.order == 0
    assert session.state_version == 1  # nothing changed for the real owner


def test_ac24_cannot_finish_other_users_session(logged_in_client, second_user, lesson):
    session = _other_user_session(second_user, lesson)
    response = logged_in_client.post(reverse("learning:finish", args=[session.id]))
    assert response.status_code == 302
    session.refresh_from_db()
    assert session.state == "active"


def test_anonymous_redirected_to_login(client, second_user, lesson):
    session = _other_user_session(second_user, lesson)
    response = client.get(reverse("learning:runner", args=[session.id]))
    assert response.status_code == 302
    assert "/accounts/login/" in response.url


def test_login_page_is_rtl_persian(client):
    response = client.get(reverse("accounts:login"))
    html = response.content.decode()
    assert 'lang="fa"' in html
    assert 'dir="rtl"' in html


def test_login_page_has_accessible_fields_and_no_duplicate_cta(client):
    response = client.get(reverse("accounts:login"))
    html = response.content.decode()

    assert 'autocomplete="username"' in html
    assert "autofocus" in html
    assert 'autocomplete="current-password"' in html
    assert 'aria-describedby="username-error"' in html
    assert 'aria-describedby="password-error"' in html
    assert 'data-password-toggle="id_password"' in html
    assert 'aria-controls="id_password"' in html
    assert 'aria-pressed="false"' in html
    assert f'href="{reverse("accounts:login")}"' not in html


def test_failed_login_has_focusable_summary_and_field_error_targets(client, user):
    response = client.post(
        reverse("accounts:login"),
        {"username": user.username, "password": "wrong-password", "next": ""},
    )
    html = response.content.decode()

    assert response.status_code == 200
    assert response.context["login_failed"] is True
    assert 'role="alert" tabindex="-1"' in html
    assert "نام کاربری یا گذرواژه درست نیست." in html
    assert 'id="username-error"' in html
    assert 'id="password-error"' in html


@pytest.mark.parametrize("template", ["forbidden", "csrf_failure", "not_found", "server_error"])
def test_error_pages_use_svg_and_one_primary_content_action(template):
    request = RequestFactory().get("/")
    html = render_to_string(f"errors/{template}.html", request=request)

    assert "<svg" in html
    main = html.split("<main", 1)[1]
    assert 'class="btn btn-primary' in main
    assert main.count('class="btn btn-primary') == 1
    for emoji in ("⛔", "🔍", "🛠"):
        assert emoji not in html


def test_base_shell_has_description_and_favicon(client):
    html = client.get(reverse("accounts:login")).content.decode()

    assert 'name="description"' in html
    assert 'rel="icon" type="image/svg+xml"' in html
    assert "favicon.svg" in html


def test_base_pages_render_for_logged_in_user(logged_in_client, lesson):
    for url_name in ["curriculum:today", "curriculum:courses", "reviews:queue"]:
        response = logged_in_client.get(reverse(url_name))
        assert response.status_code == 200
    response = logged_in_client.get(reverse("curriculum:lesson_detail", args=[lesson.slug]))
    assert response.status_code == 200
    assert lesson.title_fa in response.content.decode()


def test_ac30_german_answer_input_is_ltr_with_umlaut_keys(logged_in_client, user, lesson):
    """German options must be dir=ltr lang=de; learner never types (AC30)."""
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    _drive_to_first_exercise(user, session)
    from tests.test_learning_flow import _answer_for

    while True:
        session.refresh_from_db()
        current = session.current_activity
        assert current is not None and current.kind != "summary", "typed recall not reached"
        if current.kind == "exercise":
            if current.revision.exercise.kind == "typed_recall":
                break
            presentation = services.present_activity(user=user, session_id=session.id, order=current.order)
            services.submit_attempt(
                user=user, session_id=session.id, order=current.order,
                presentation_id=str(presentation.id), idempotency_key=uuid.uuid4().hex,
                answer=_answer_for(session, current.order, presentation),
            )
            services.advance(user=user, session_id=session.id)
        else:
            services.observe_activity(
                user=user, session_id=session.id, order=current.order, payload={"confirmed_ready": True}
            )
    services.present_activity(user=user, session_id=session.id, order=current.order)

    response = logged_in_client.get(reverse("learning:runner", args=[session.id]))
    html = response.content.decode()
    assert response.status_code == 200
    assert 'dir="ltr"' in html
    assert 'lang="de"' in html
    # Tap-only: German options are LTR; no typing field or umlaut keyboard.
    assert 'name="option_id"' in html
    assert 'data-insert-char' not in html


def test_ac39_german_dialog_isolated_from_persian_flow(logged_in_client, user, lesson):
    """German lines read LTR with isolation while the page stays RTL (AC39)."""
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    services.observe_activity(user=user, session_id=session.id, order=0, payload={})
    # now the dialog reading activity is current and its German lines render
    response = logged_in_client.get(reverse("learning:runner", args=[session.id]))
    html = response.content.decode()
    assert response.status_code == 200
    assert 'dir="rtl"' in html
    assert 'class="de"' in html  # bidi isolation for German
    assert "Guten Tag" in html
    assert "Ich wohne in Berlin." in html


def test_home_page_honest_landing(client, lesson):
    response = client.get(reverse("curriculum:home"))
    html = response.content.decode()
    assert response.status_code == 200
    assert "همراه کلاس" in html
    assert lesson.title_fa in html  # sample lesson shown honestly
