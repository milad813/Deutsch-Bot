"""Page body partials: every page returns {ok, data:{title, nav_key, html}} for ?partial=1.

The JSON client (Task 8) swaps <main> with the returned fragment, so a partial
must never contain the document shell (<html>/<body>).
"""
import re

import pytest
from django.urls import reverse

from apps.learning import services

PAGES = [
    # (url_name, url_kwargs, nav_key, title, login)
    ("curriculum:home", {}, "home", "دویچ‌بات", False),
    ("curriculum:today", {}, "today", "امروز", True),
    ("curriculum:courses", {}, "courses", "درس‌ها", True),
    ("curriculum:progress", {}, "progress", "پیشرفت", True),
    ("reviews:queue", {}, "reviews", "صف مرور", True),
    ("mistakes:list", {}, "mistakes", "دفترچهٔ اشتباهات", True),
    ("settings", {}, "settings", "تنظیمات", True),
]


def normalize_rendered_html(html):
    html = re.sub(
        r'<input type="hidden" name="csrfmiddlewaretoken" value="[^"]*">',
        "",
        html,
    )
    return re.sub(r">\s+<", "><", html).strip()


@pytest.mark.django_db
def test_today_partial(client, user):
    client.force_login(user)
    body = client.get(reverse("curriculum:today") + "?partial=1").json()
    assert body["ok"] is True
    assert body["data"]["nav_key"] == "today"
    assert "<section" in body["data"]["html"]


@pytest.mark.django_db
def test_partial_never_returns_full_html(client, user):
    client.force_login(user)
    html = client.get(reverse("curriculum:today") + "?partial=1").json()["data"]["html"]
    assert "<html" not in html
    assert "<body" not in html


@pytest.mark.django_db
@pytest.mark.parametrize("url_name,url_kwargs,nav_key,title,login", PAGES)
def test_partial_envelope(client, user, url_name, url_kwargs, nav_key, title, login):
    if login:
        client.force_login(user)
    response = client.get(reverse(url_name, kwargs=url_kwargs) + "?partial=1")
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["data"]["nav_key"] == nav_key
    assert body["data"]["title"] == title
    html = body["data"]["html"]
    assert html.strip()
    assert "<html" not in html
    assert "<body" not in html


@pytest.mark.django_db
def test_lesson_detail_partial(client, user, lesson):
    client.force_login(user)
    url = reverse("curriculum:lesson_detail", args=[lesson.slug]) + "?partial=1"
    body = client.get(url).json()
    assert body["ok"] is True
    assert body["data"]["nav_key"] == "courses"
    assert body["data"]["title"] == lesson.title_fa
    html = body["data"]["html"]
    assert html.strip()
    assert "<html" not in html
    assert "<body" not in html


@pytest.mark.django_db
def test_runner_partial(client, user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    for _ in range(20):
        current = services.get_snapshot(user=user, session_id=session.id)["current"]
        if current["kind"] in {"exercise", "assessment_item", "review_warmup_item"}:
            services.present_activity(user=user, session_id=session.id, order=current["order"])
            break
        services.observe_activity(user=user, session_id=session.id, order=current["order"], payload={})
    else:
        pytest.fail("Lesson runner did not reach an attempt activity")
    client.force_login(user)
    url = reverse("learning:runner", args=[session.id]) + "?partial=1"
    body = client.get(url).json()
    assert body["ok"] is True
    assert body["data"]["nav_key"] == "runner"
    assert body["data"]["title"] == "جلسهٔ تمرین"
    html = body["data"]["html"]
    assert html.strip()
    assert "<html" not in html
    assert "<body" not in html
    first_key = re.search(r'name="idempotency_key" value="([^"]+)"', html).group(1)
    second_key = re.search(
        r'name="idempotency_key" value="([^"]+)"',
        client.get(url).json()["data"]["html"],
    ).group(1)
    assert first_key != second_key


@pytest.mark.django_db
@pytest.mark.parametrize("url_name,login", [("curriculum:today", True), ("curriculum:home", False)])
def test_normal_get_returns_full_page(client, user, url_name, login):
    if login:
        client.force_login(user)
    html = client.get(reverse(url_name)).content.decode()
    assert "<html" in html
    assert "<body" in html


@pytest.mark.django_db
@pytest.mark.parametrize("url_name", ["mistakes:list", "settings", "curriculum:progress"])
def test_partial_forms_keep_csrf_token(client, user, url_name):
    client.force_login(user)
    html = client.get(reverse(url_name) + "?partial=1").json()["data"]["html"]
    assert "csrfmiddlewaretoken" in html


@pytest.mark.django_db
@pytest.mark.parametrize("url_name,url_kwargs,nav_key,title,login", PAGES)
def test_full_page_embeds_the_same_body(client, user, url_name, url_kwargs, nav_key, title, login):
    """The wrapper renders exactly the extracted body — nothing was lost."""
    if login:
        client.force_login(user)
    url = reverse(url_name, kwargs=url_kwargs)
    fragment = client.get(url + "?partial=1").json()["data"]["html"]
    page = client.get(url).content.decode()
    assert normalize_rendered_html(fragment) in normalize_rendered_html(page)
