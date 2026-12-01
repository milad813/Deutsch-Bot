"""Level-aware routes: A1 stays byte-identical, A2 pages exist before content."""
import pytest
from django.urls import reverse


def test_a1_routes_unchanged():
    assert reverse("curriculum:starten_path") == "/courses/starten-a1/"
    assert reverse("learning:a1_exam") == "/learn/starten/exam/"
    assert reverse("learning:l1_l4_check") == "/learn/starten/check/"
    assert reverse("curriculum:a1_section", args=["sw-a1-l01", "grammar"]) == "/lessons/sw-a1-l01/sections/grammar/"


def test_level_routes_reverse():
    assert reverse("curriculum:course_path", args=["a2"]) == "/courses/starten-a2/"
    assert reverse("curriculum:course_path", args=["a1"]) == "/courses/starten-a1/"
    assert reverse("curriculum:course_path", args=["b1"]) == "/courses/starten-b1/"
    assert reverse("learning:course_exam", args=["a2"]) == "/learn/starten/a2/exam/"
    assert reverse("learning:course_check", args=["a2"]) == "/learn/starten/a2/check/"
    assert reverse("learning:course_exam", args=["b1"]) == "/learn/starten/b1/exam/"
    assert reverse("grammar:level_index", args=["a2"]).endswith("/level/a2/")


@pytest.mark.django_db
def test_a2_path_renders_even_without_content(client, user):
    client.force_login(user)
    response = client.get("/courses/starten-a2/")
    assert response.status_code == 200
    assert response.context["course_level"] == "A2"


@pytest.mark.django_db
def test_b1_path_renders_even_without_content(client, user):
    client.force_login(user)
    response = client.get("/courses/starten-b1/")
    assert response.status_code == 200
    assert response.context["course_level"] == "B1"


@pytest.mark.django_db
def test_unknown_level_is_404(client, user):
    client.force_login(user)
    assert client.get("/courses/starten-b2/").status_code == 404


@pytest.mark.django_db
def test_a2_exam_locked_before_content(client, user):
    client.force_login(user)
    response = client.post("/learn/starten/a2/exam/")
    assert response.status_code == 302
    assert response.url == "/courses/starten-a2/"


@pytest.mark.django_db
def test_course_lessons_are_level_scoped(db):
    from apps.curriculum.models import ContentStatus, Course, Lesson, Unit
    from apps.curriculum.selectors import course_lessons

    a1 = Course.objects.create(slug="starten-wir-a1", title_fa="A1", level="A1")
    a2 = Course.objects.create(slug="starten-wir-a2", title_fa="A2", level="A2")
    unit1 = Unit.objects.create(course=a1, order=1, title_fa="u1")
    unit2 = Unit.objects.create(course=a2, order=1, title_fa="u2")
    lesson1 = Lesson.objects.create(
        unit=unit1, slug="level-scope-a1", title_fa="a", status=ContentStatus.PUBLISHED, level="A1"
    )
    lesson2 = Lesson.objects.create(
        unit=unit2, slug="level-scope-a2", title_fa="b", status=ContentStatus.PUBLISHED, level="A2"
    )
    assert list(course_lessons("A1")) == [lesson1]
    assert list(course_lessons("A2")) == [lesson2]
