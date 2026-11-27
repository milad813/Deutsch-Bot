import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_shell_has_sidebar_bottom_nav_and_user_menu(client, user):
    client.force_login(user)
    html = client.get(reverse("curriculum:today")).content.decode()
    assert 'class="app-sidebar"' in html
    assert 'class="bottom-nav"' in html
    assert 'data-nav-key="today"' in html
    assert 'aria-current="page"' in html
    assert 'id="main"' in html and 'tabindex="-1"' in html
    assert 'id="ajax-progress"' in html
    assert 'id="toast-region"' in html
    assert 'action="/accounts/logout/"' in html  # logout stays POST
    assert 'method="post"' in html


@pytest.mark.django_db
def test_anonymous_shell_keeps_header_and_login(client):
    html = client.get(reverse("curriculum:home")).content.decode()
    assert 'class="app-header"' in html
    assert 'class="app-sidebar"' not in html
    assert 'has-sidebar' not in html
    assert 'data-theme-toggle' in html
    assert reverse("accounts:login") in html


@pytest.mark.django_db
def test_lesson_detail_marks_courses_nav(client, user, lesson):
    client.force_login(user)
    response = client.get(reverse("curriculum:lesson_detail", args=[lesson.slug]))
    assert response.status_code == 200
    html = response.content.decode()
    assert 'data-nav-key="courses"' in html
    # both nav landmarks (sidebar + bottom nav) mark courses as the current page
    assert html.count('data-nav-key="courses" class="nav-link') == 2
    assert html.count('data-nav-key="courses" class="nav-link" aria-current="page"') == 1
    assert html.count('data-nav-key="courses" class="nav-link bottom-link" aria-current="page"') == 1
    assert f'<span aria-current="page">{lesson.title_fa}</span>' in html
    assert 'data-nav-key="today" class="nav-link" aria-current' not in html


class _Match:
    app_name = "accounts"
    url_name = "settings"


def test_nav_key_map_covers_settings_and_unknown():
    from apps.accounts.navigation import nav_key_for_match
    assert nav_key_for_match(_Match()) == "settings"
    assert nav_key_for_match(None) == "none"
    class _Other:
        app_name = "admin"
        url_name = "index"
    assert nav_key_for_match(_Other()) == "none"
