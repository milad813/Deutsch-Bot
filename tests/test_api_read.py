import pytest


@pytest.mark.django_db
def test_today_api_matches_dashboard_numbers(client, user, lesson):
    client.force_login(user)
    body = client.get("/api/v1/today/").json()
    assert body["ok"] is True
    assert body["data"]["lessons"][0]["slug"] == lesson.slug
    assert body["data"]["goals"]["minutes"] == user.daily_goal_minutes
    assert isinstance(body["data"]["today"]["attempts"], int)


@pytest.mark.django_db
def test_lesson_api_has_key_vocab_and_structure(client, user, lesson):
    client.force_login(user)
    body = client.get(f"/api/v1/lessons/{lesson.slug}/").json()
    assert body["ok"] is True
    assert 1 <= len(body["data"]["key_vocab"]) <= 5
    assert body["data"]["structure"]["vocab_count"] >= 1
    assert all("base_form" in item for item in body["data"]["key_vocab"])


@pytest.mark.django_db
def test_courses_api_lists_published_course_tree(client, user, lesson):
    client.force_login(user)
    body = client.get("/api/v1/courses/").json()
    assert body["ok"] is True
    assert "courses" in body["data"]

    course_slugs = {course["slug"] for course in body["data"]["courses"]}
    assert lesson.unit.course.slug in course_slugs

    course = next(c for c in body["data"]["courses"] if c["slug"] == lesson.unit.course.slug)
    unit_titles = {unit["title_fa"] for unit in course["units"]}
    assert lesson.unit.title_fa in unit_titles

    unit = next(u for u in course["units"] if u["title_fa"] == lesson.unit.title_fa)
    lesson_slugs = {item["slug"] for item in unit["lessons"]}
    assert lesson.slug in lesson_slugs

    item = next(i for i in unit["lessons"] if i["slug"] == lesson.slug)
    assert item["published"] is True
    assert item["completed"] is False

    for listed_course in body["data"]["courses"]:
        for listed_unit in listed_course["units"]:
            for listed_lesson in listed_unit["lessons"]:
                assert set(listed_lesson) == {
                    "slug",
                    "title_fa",
                    "title_de",
                    "minutes",
                    "published",
                    "completed",
                }


@pytest.mark.django_db
def test_courses_api_does_not_expose_draft_lesson_metadata(client, user, lesson):
    client.force_login(user)
    lesson.status = "draft"
    lesson.save(update_fields=["status"])

    body = client.get("/api/v1/courses/").json()
    serialized = str(body["data"])

    assert body["ok"] is True
    assert lesson.slug not in serialized
    assert lesson.title_fa not in serialized
    assert lesson.title_de not in serialized


@pytest.mark.django_db
def test_lesson_api_404_for_unknown_and_unpublished(client, user, lesson):
    client.force_login(user)

    missing = client.get("/api/v1/lessons/does-not-exist/")
    assert missing.status_code == 404
    missing_body = missing.json()
    assert missing_body["ok"] is False
    assert missing_body["error"]["code"] == "not_found"

    lesson.status = "draft"
    lesson.save(update_fields=["status"])

    hidden = client.get(f"/api/v1/lessons/{lesson.slug}/")
    assert hidden.status_code == 404
    hidden_body = hidden.json()
    assert hidden_body["ok"] is False
    assert hidden_body["error"]["code"] == "not_found"


@pytest.mark.django_db
def test_read_api_requires_login(client):
    response = client.get("/api/v1/courses/")
    assert response.status_code == 401
    body = response.json()
    assert body["ok"] is False
    assert body["error"]["code"] == "auth_required"
