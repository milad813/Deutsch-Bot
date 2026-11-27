"""Read API for progress/reviews/mistakes (task 6).

Contracts pinned here:
- progress mirrors ``progress_data`` (goals + breakdown present),
- reviews returns the queue shape but never the card object or answer keys,
- mistakes exposes ``next_check_at`` for the notebook,
- every new endpoint refuses anonymous callers.
"""
import pytest


@pytest.mark.django_db
def test_progress_api_returns_goals_and_breakdown(client, user):
    client.force_login(user)
    body = client.get("/api/v1/progress/").json()
    assert body["ok"] is True
    assert body["data"]["goals"]["minutes"] == user.daily_goal_minutes
    assert "breakdown" in body["data"]


@pytest.mark.django_db
def test_mistakes_api_exposes_next_check(client, user, lesson):
    from apps.mistakes.models import ErrorInstance
    from django.utils import timezone

    ErrorInstance.objects.create(
        user=user, source_key="exercise:x", skill="vocabulary", error_type="meaning",
        first_seen_at=timezone.now(), last_seen_at=timezone.now(), next_check_at=timezone.now(),
    )
    client.force_login(user)
    body = client.get("/api/v1/mistakes/").json()
    assert body["data"]["active"][0]["next_check_at"] is not None


@pytest.mark.django_db
def test_reviews_api_returns_queue_shape(client, user, lesson, seed_review_cards):
    from apps.learning import services
    from apps.reviews.models import ReviewCard
    from django.utils import timezone

    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    services.finish(user=user, session_id=session.id, force=True)
    seed_review_cards(user, lesson)
    ReviewCard.objects.filter(user=user).update(due_at=timezone.now() - timezone.timedelta(minutes=1))

    client.force_login(user)
    body = client.get("/api/v1/reviews/").json()
    data = body["data"]
    assert body["ok"] is True
    assert isinstance(data["items"], list) and data["items"]
    assert isinstance(data["total_due"], int)
    assert isinstance(data["recognition_count"], int)
    assert isinstance(data["production_count"], int)
    assert data["total_due"] == data["recognition_count"] + data["production_count"]
    for item in data["items"]:
        assert set(item) == {"id", "direction", "direction_label", "meaning_fa", "base_form"}
        assert "card" not in item


@pytest.mark.django_db
def test_reviews_api_direction_filter_keeps_unfiltered_totals(client, user, lesson, seed_review_cards):
    """?direction=production narrows items only; totals stay unfiltered and
    production ``base_form`` (the graded answer) is masked."""
    from apps.learning import services
    from apps.reviews.models import ReviewCard, ReviewDirection
    from django.utils import timezone

    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    services.finish(user=user, session_id=session.id, force=True)
    seed_review_cards(user, lesson)
    ReviewCard.objects.filter(user=user).update(due_at=timezone.now() - timezone.timedelta(minutes=1))
    client.force_login(user)

    unfiltered = client.get("/api/v1/reviews/").json()["data"]
    assert unfiltered["total_due"] > 0

    filtered = client.get(f"/api/v1/reviews/?direction={ReviewDirection.PRODUCTION}").json()["data"]
    assert filtered["direction"] == ReviewDirection.PRODUCTION
    assert filtered["items"]
    assert all(item["direction"] == ReviewDirection.PRODUCTION for item in filtered["items"])
    assert filtered["total_due"] == unfiltered["total_due"]

    for item in filtered["items"]:
        assert item["base_form"] == ""
    recognition_items = [i for i in unfiltered["items"] if i["direction"] == ReviewDirection.RECOGNITION]
    assert recognition_items
    for item in recognition_items:
        assert item["base_form"] != ""


@pytest.mark.django_db
def test_reviews_api_ignores_invalid_direction(client, user, lesson):
    client.force_login(user)
    body = client.get("/api/v1/reviews/?direction=bogus").json()
    assert body["ok"] is True
    assert body["data"]["direction"] == ""


@pytest.mark.django_db
def test_mistakes_api_ignores_invalid_status(client, user, lesson):
    client.force_login(user)
    body = client.get("/api/v1/mistakes/?status=bogus").json()
    assert body["ok"] is True
    assert body["data"]["status"] == ""
    assert set(body["data"]["counts"]) == {"open", "practicing", "awaiting", "resolved"}


@pytest.mark.django_db
def test_mistakes_api_filters_resolved_status(client, user, lesson):
    from apps.mistakes.models import ErrorInstance, ErrorStatus
    from django.utils import timezone

    ErrorInstance.objects.create(
        user=user, source_key="exercise:open", skill="vocabulary", error_type="meaning",
        first_seen_at=timezone.now(), last_seen_at=timezone.now(),
    )
    ErrorInstance.objects.create(
        user=user, source_key="exercise:done", skill="vocabulary", error_type="meaning",
        status=ErrorStatus.RESOLVED, first_seen_at=timezone.now(), last_seen_at=timezone.now(),
        resolved_at=timezone.now(),
    )
    client.force_login(user)

    filtered = client.get(f"/api/v1/mistakes/?status={ErrorStatus.RESOLVED}").json()["data"]
    assert filtered["active"] == []
    assert [row["status"] for row in filtered["resolved"]] == [ErrorStatus.RESOLVED]

    open_only = client.get(f"/api/v1/mistakes/?status={ErrorStatus.OPEN}").json()["data"]
    assert [row["status"] for row in open_only["active"]] == [ErrorStatus.OPEN]
    assert open_only["resolved"] == []


@pytest.mark.django_db
def test_mistakes_api_status_filter_is_coherent(client, user, lesson):
    """Each status filters one bucket: active statuses empty ``resolved``,
    closed statuses (resolved/archived/ignored) empty ``active``."""
    from apps.mistakes.models import ErrorInstance, ErrorStatus
    from django.utils import timezone

    def seed(key, status):
        return ErrorInstance.objects.create(
            user=user, source_key=key, skill="vocabulary", error_type="meaning",
            status=status, first_seen_at=timezone.now(), last_seen_at=timezone.now(),
            resolved_at=timezone.now() if status == ErrorStatus.RESOLVED else None,
        )

    seed("exercise:open", ErrorStatus.OPEN)
    seed("exercise:practicing", ErrorStatus.PRACTICING)
    seed("exercise:resolved", ErrorStatus.RESOLVED)
    seed("exercise:archived", ErrorStatus.ARCHIVED)
    client.force_login(user)

    def fetch(status):
        return client.get(f"/api/v1/mistakes/?status={status}").json()["data"]

    open_only = fetch(ErrorStatus.OPEN)
    assert [row["status"] for row in open_only["active"]] == [ErrorStatus.OPEN]
    assert open_only["resolved"] == []

    practicing = fetch(ErrorStatus.PRACTICING)
    assert [row["status"] for row in practicing["active"]] == [ErrorStatus.PRACTICING]
    assert practicing["resolved"] == []

    archived = fetch(ErrorStatus.ARCHIVED)
    assert archived["active"] == []
    assert [row["status"] for row in archived["resolved"]] == [ErrorStatus.ARCHIVED]

    resolved = fetch(ErrorStatus.RESOLVED)
    assert resolved["active"] == []
    assert [row["status"] for row in resolved["resolved"]] == [ErrorStatus.RESOLVED]

    # counts stay global regardless of the filter
    assert resolved["counts"] == {
        "open": 1, "practicing": 1, "awaiting": 0, "resolved": 1,
    }


@pytest.mark.django_db
def test_read_more_api_requires_login(client):
    for path in ("/api/v1/progress/", "/api/v1/reviews/", "/api/v1/mistakes/"):
        response = client.get(path)
        assert response.status_code == 401, path
        assert response.json()["error"]["code"] == "auth_required"
