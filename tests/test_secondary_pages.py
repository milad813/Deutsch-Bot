"""Secondary-page redesign contracts (spec 7.6–7.8)."""
import pytest
from django.templatetags.static import static
from django.urls import reverse
from django.utils import timezone

from apps.learning import services
from apps.learning.models import Attempt, AttemptEvaluation, Presentation
from apps.mistakes.models import ErrorInstance, ErrorStatus
from apps.reviews.models import ReviewCard, ReviewDirection

pytestmark = pytest.mark.django_db


@pytest.fixture
def due_reviews(user, lesson, seed_review_cards):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    services.finish(user=user, session_id=session.id, force=True)
    seed_review_cards(user, lesson)
    ReviewCard.objects.filter(user=user).update(
        due_at=timezone.now() - timezone.timedelta(minutes=1)
    )
    return list(ReviewCard.objects.filter(user=user).order_by("due_at"))


def _error(user, key, title, status=ErrorStatus.OPEN):
    now = timezone.now()
    return ErrorInstance.objects.create(
        user=user,
        source_key=f"exercise:{key}",
        title_fa=title,
        skill="vocabulary",
        error_type="article",
        status=status,
        user_answer={"type": "text", "value": "das Name"},
        reference_answer="der Name",
        note_fa="آرتیکل را با اسم بسنج.",
        first_seen_at=now,
        last_seen_at=now,
        next_check_at=now if status == ErrorStatus.OPEN else None,
        resolved_at=now if status == ErrorStatus.RESOLVED else None,
    )


@pytest.mark.parametrize(
    ("url_name", "symbols"),
    [
        ("reviews:queue", ("repeat",)),
        ("mistakes:list", ()),
        ("curriculum:progress", ("target", "book", "check", "alert", "clock")),
    ],
)
def test_secondary_pages_use_shared_icon_sprite(client, user, lesson, due_reviews, url_name, symbols):
    if url_name == "mistakes:list":
        _error(user, "icons", "خطای آیکون")
    client.force_login(user)

    response = client.get(reverse(url_name), {"partial": 1})

    assert response.status_code == 200
    html = response.json()["data"]["html"]
    assert 'href="#icon-' not in html
    for symbol in symbols:
        assert f'href="{static("icons/ui.svg")}#{symbol}"' in html


def test_reviews_summary_and_filter_tabs(client, user, lesson, due_reviews):
    client.force_login(user)
    response = client.get(reverse("reviews:queue"))

    assert response.status_code == 200
    assert response.context["total_due"] == 10
    assert response.context["recognition_count"] == 5
    assert response.context["production_count"] == 5
    html = response.content.decode()
    assert 'data-nav-key="reviews"' in html
    assert 'class="review-summary' in html
    assert 'class="filter-tabs' in html
    assert 'class="review-list' in html
    assert "۱۰" in html and "۵" in html
    assert "شروع جلسهٔ مرور" in html
    assert f'href="{reverse("reviews:queue")}" class="filter-tab is-active" aria-current="page"' in html
    for direction in (ReviewDirection.RECOGNITION, ReviewDirection.PRODUCTION):
        url = f'{reverse("reviews:queue")}?direction={direction}'
        assert f'href="{url}" class="filter-tab"' in html


def test_review_production_rows_never_show_german_answer(client, user, lesson, due_reviews):
    client.force_login(user)
    response = client.get(reverse("reviews:queue"), {"direction": "production"})

    assert response.status_code == 200
    assert response.context["items"]
    assert all(item["direction"] == ReviewDirection.PRODUCTION for item in response.context["items"])
    html = response.content.decode()
    for item in response.context["items"]:
        assert item["base_form"] not in html
        assert item["meaning_fa"] in html
    assert "صورت آلمانی درست" in html


def test_review_direction_filter_partial_preserves_selection(client, user, lesson, due_reviews):
    client.force_login(user)
    response = client.get(reverse("reviews:queue"), {"direction": "production", "partial": 1})

    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["data"]["nav_key"] == "reviews"
    html = body["data"]["html"]
    assert "<html" not in html
    assert f'href="{reverse("reviews:queue")}?direction=production" class="filter-tab is-active" aria-current="page"' in html
    assert "تولید (فارسی → آلمانی)" in html


def test_reviews_empty_state_has_lesson_action(client, user):
    client.force_login(user)
    response = client.get(reverse("reviews:queue"))

    html = response.content.decode()
    assert response.context["total_due"] == 0
    assert 'class="empty-state' in html
    assert "فعلاً مرور موعدداری نداری" in html
    assert reverse("curriculum:today") in html


def test_mistakes_cards_show_next_check_and_native_actions(client, user):
    error = _error(user, "open", "آرتیکل اسم")
    client.force_login(user)
    response = client.get(reverse("mistakes:list"))

    assert response.status_code == 200
    html = response.content.decode()
    assert 'data-nav-key="mistakes"' in html
    assert 'class="error-card' in html
    assert 'class="filter-tabs' in html
    assert "موعد بررسی بعدی" in html
    assert error.reference_answer in html
    assert error.note_fa in html
    assert "بایگانی ≠ حل‌شدن" in html
    assert "<details" in html
    assert reverse("mistakes:archive", args=[error.id]) in html
    assert reverse("mistakes:ignore", args=[error.id]) in html
    assert reverse("mistakes:report", args=[error.id]) in html
    for action in (
        reverse("mistakes:archive", args=[error.id]),
        reverse("mistakes:ignore", args=[error.id]),
        reverse("mistakes:report", args=[error.id]),
    ):
        form_start = html.index(f'action="{action}"')
        form_end = html.index("</form>", form_start)
        assert "csrfmiddlewaretoken" in html[form_start:form_end]
    assert "2026-" not in html


def test_mistakes_status_filter_partial_keeps_global_counts(client, user):
    _error(user, "open", "خطای باز", ErrorStatus.OPEN)
    _error(user, "practice", "خطای ترمیم", ErrorStatus.PRACTICING)
    _error(user, "done", "خطای حل‌شده", ErrorStatus.RESOLVED)
    client.force_login(user)
    response = client.get(
        reverse("mistakes:list"),
        {"status": ErrorStatus.PRACTICING, "partial": 1},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["data"]["nav_key"] == "mistakes"
    html = body["data"]["html"]
    assert "خطای ترمیم" in html
    assert "خطای باز" not in html
    assert "خطای حل‌شده" not in html
    selected = f'{reverse("mistakes:list")}?status={ErrorStatus.PRACTICING}'
    assert f'href="{selected}" class="filter-tab is-active" aria-current="page"' in html
    assert "شمارش وضعیت‌ها" in html


def test_progress_has_kpis_breakdown_and_jalali_week(client, user):
    user.daily_goal_minutes = 37
    user.daily_goal_new_words = 9
    user.save(update_fields=["daily_goal_minutes", "daily_goal_new_words"])
    client.force_login(user)
    response = client.get(reverse("curriculum:progress"))

    assert response.status_code == 200
    assert "<strong>۳۷</strong> دقیقه" in response.content.decode()
    assert "<strong>۹</strong> واژهٔ جدید" in response.content.decode()
    html = response.content.decode()
    assert 'data-nav-key="progress"' in html
    assert 'class="kpi-grid' in html
    assert 'class="bar-chart' in html
    assert 'class="breakdown-bar' in html
    assert "روزهای پیوسته" in html
    assert "واژه‌های دیده‌شده" in html
    assert "دادهٔ کافی نداریم" in html
    assert "۱۴۰۵" in html
    assert "2026-" not in html
    assert 'for="goal-minutes"' in html
    assert 'for="goal-words"' in html
    assert "هدف دقیقهٔ روزانه" in html
    assert "هدف واژهٔ جدید روزانه" in html
    assert reverse("settings") in html


def test_progress_breakdown_uses_real_evaluation(client, user, lesson):
    from apps.learning import services as learning_services

    session, _ = learning_services.start_lesson_session(user=user, lesson=lesson)
    activity = session.activities.filter(kind="exercise").first()
    presentation = Presentation.objects.create(activity=activity, is_open=False)
    attempt = Attempt.objects.create(
        user=user,
        session=session,
        activity=activity,
        presentation=presentation,
        idempotency_key="secondary-breakdown",
        answer={"type": "text", "value": "x"},
        source="web",
        state="evaluated",
        submitted_at=timezone.now(),
    )
    AttemptEvaluation.objects.create(
        attempt=attempt,
        result="correct_independent",
        dimensions=[],
        feedback={},
    )
    client.force_login(user)

    response = client.get(reverse("curriculum:progress"))

    assert response.context["breakdown_total"] == 1
    assert response.context["breakdown_rows"][0]["percent"] == 100
    assert response.context["accuracy"]["all_attempts"]["percent"] == 100
    html = response.content.decode()
    assert "۱ تلاش" in html
    assert "۱۰۰٪" in html
    assert "۱ درست مستقل از ۱ تلاش" in html
    assert 'style="width: 100%"' in html


@pytest.mark.parametrize(
    ("url_name", "nav_key", "marker"),
    [
        ("reviews:queue", "reviews", "filter-tabs"),
        ("mistakes:list", "mistakes", "filter-tabs"),
        ("curriculum:progress", "progress", "bar-chart"),
    ],
)
def test_secondary_partials_keep_page_structure(client, user, url_name, nav_key, marker):
    client.force_login(user)
    response = client.get(reverse(url_name), {"partial": 1})

    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["data"]["nav_key"] == nav_key
    assert marker in body["data"]["html"]
    assert "<html" not in body["data"]["html"]
