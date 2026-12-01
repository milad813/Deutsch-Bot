import json
from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import Role, User
from apps.ai import crypto, services
from apps.ai.exceptions import AIError, AIQuotaExceeded, AIUnavailable
from apps.ai.models import AIConfiguration, AIConversation, AIRequest
from apps.content import services as content_services
from apps.content.models import VocabularyBook, VocabularyChapter
from apps.learning.models import (
    ActivityKind, Attempt, AttemptEvaluation, LearningSession, Presentation, SessionActivity,
)
from apps.reviews.models import ReviewCard, ReviewTargetType


@pytest.fixture
def admin(db):
    return User.objects.create_user(username="admin", password="test-pass-123", role=Role.ADMIN)


@pytest.fixture
def configured(admin):
    return AIConfiguration.objects.create(
        base_url="https://api.example.com/v1",
        model="test-model",
        encrypted_key=crypto.encrypt("sk-secret-value"),
        key_last4=crypto.key_last4("sk-secret-value"),
        enabled=True,
        daily_limit=40,
        timeout_seconds=10,
        updated_by=admin,
    )


@pytest.fixture
def fake_chat(monkeypatch):
    calls = []

    def _chat(config, messages, *, max_tokens=700, temperature=0.2):
        calls.append(messages)
        text = messages[-1]["content"]
        if "تمرین تولید" in text:
            payload = {"items": [{"prompt_fa": "با «Name» جمله بساز", "answer_de": "Mein Name ist Ali.", "hint_fa": "از mein استفاده کن."}]}
        elif "تصحیح" in text:
            payload = {"corrected_de": "Ich heiße Ali.", "changes": [{"from": "Ich heise", "to": "Ich heiße", "reason_fa": "املای ß"}], "rewrite_task_fa": "خودت را معرفی کن."}
        elif "گفت‌وگو تا اینجا" in text or "گفت‌وگوی کامل" in text:
            if "جمع‌بندی" in text:
                payload = {"summary_fa": "خوب بود.", "phrases": [{"de": "Guten Tag", "fa": "روز بخیر"}]}
            else:
                payload = {"de": "Guten Tag! Wie heißen Sie?", "fa": "روز بخیر! نام شما چیست؟"}
        elif "نقش هم‌صحبت" in text:
            payload = {"opening": {"de": "Guten Tag!", "fa": "روز بخیر!"}}
        elif "خلاصهٔ کوتاه فارسی" in text:
            payload = {"summary_fa": "جلسهٔ خوبی بود؛ یک کارت مرور جدید ساخته شد و تمرین بعدی کوتاه است."}
        elif "خلاصهٔ هفتگی فارسی" in text:
            payload = {"summary_fa": "این هفته تمرین‌ها را ادامه دادی؛ قدم بعدی یک مرور کوتاه است."}
        elif "الگوهای خطای داخل" in text:
            payload = {"summary_fa": "الگوی اصلی ترتیب جمله بود؛ با دو مثال کوتاه تمرین کن."}
        elif "JSON با کلید answer_fa" in text:
            payload = {"answer_fa": "این واژه در سطح A1 یعنی نام."}
        else:
            payload = {
                "explanation_fa": "چون اسم آلمانی آرتیکل دارد.",
                "micro_drill_fa": "آرتیکل Name را بگو.",
                "examples": [{"de": "der Name", "fa": "نام"}],
            }
        return {
            "content": json.dumps(payload, ensure_ascii=False),
            "latency_ms": 12,
            "request_tokens": 5,
            "response_tokens": 7,
            "model": "test-model",
        }

    monkeypatch.setattr("apps.ai.client.chat", _chat)
    return calls


def _evaluated_activity(user, lesson, *, kind=ActivityKind.EXERCISE):
    revision = lesson.exercises.first().exercise.published_revision
    session = LearningSession.objects.create(user=user, lesson=lesson, mode="lesson", state="active")
    activity = SessionActivity.objects.create(
        session=session,
        order=1,
        kind=kind,
        exercise=revision.exercise,
        revision=revision,
        state="evaluated",
        result="incorrect",
    )
    presentation = Presentation.objects.create(activity=activity, revision=revision, rendered={}, is_open=False)
    attempt = Attempt.objects.create(
        user=user,
        session=session,
        activity=activity,
        presentation=presentation,
        idempotency_key="k1",
        answer={"value": "falsch"},
        state="evaluated",
        submitted_at=timezone.now(),
    )
    AttemptEvaluation.objects.create(
        attempt=attempt, result="incorrect", dimensions=[], feedback={"body_fa": "دوباره تلاش کن."}
    )
    return activity


@pytest.mark.django_db
def test_key_is_encrypted_and_never_returned(client, admin):
    client.force_login(admin)
    response = client.post(
        "/api/v1/ai/connection/",
        data=json.dumps(
            {
                "base_url": "https://api.example.com/v1",
                "model": "test-model",
                "api_key": "sk-super-secret",
                "enabled": True,
                "daily_limit": 20,
                "timeout_seconds": 15,
            }
        ),
        content_type="application/json",
    )
    assert response.status_code == 200
    config = AIConfiguration.objects.get(pk=1)
    assert config.encrypted_key and "sk-super-secret" not in config.encrypted_key
    body = response.content.decode()
    assert "sk-super-secret" not in body
    read = client.get("/api/v1/ai/connection/").json()["data"]
    assert read["has_key"] is True
    assert read["key_mask"] == "••••cret"
    assert "sk-super-secret" not in json.dumps(read)


@pytest.mark.django_db
def test_connection_is_admin_only(client, user):
    client.force_login(user)
    assert client.get("/api/v1/ai/connection/").status_code == 403


@pytest.mark.django_db
def test_features_fail_honestly_without_config(client, user):
    client.force_login(user)
    response = client.post(
        "/api/v1/ai/explain/",
        data=json.dumps({"activity_id": "00000000-0000-0000-0000-000000000000"}),
        content_type="application/json",
    )
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "ai_unavailable"


@pytest.mark.django_db
def test_explain_is_cached_and_assessment_is_rejected(user, lesson, configured, fake_chat):
    activity = _evaluated_activity(user, lesson)
    first = services.explain_attempt(user, activity.pk)
    assert "آرتیکل" in first["explanation_fa"]
    assert first["cached"] is False
    calls_before = len(fake_chat)
    second = services.explain_attempt(user, activity.pk)
    assert second["cached"] is True
    assert len(fake_chat) == calls_before

    activity.session.state = "completed"
    activity.session.save(update_fields=["state"])
    assessment = _evaluated_activity(user, lesson, kind=ActivityKind.ASSESSMENT_ITEM)
    with pytest.raises(AIError) as exc:
        services.explain_attempt(user, assessment.pk)
    assert exc.value.code == "ai_not_allowed"


@pytest.mark.django_db
def test_quota_blocks_new_calls(user, configured, fake_chat):
    configured.daily_limit = 1
    configured.save(update_fields=["daily_limit"])
    services.ask_tutor(user, context_type="word", context_id=_word_entry().pk, question="این چیست؟")
    with pytest.raises(AIQuotaExceeded):
        services.ask_tutor(user, context_type="word", context_id=_word_entry().pk, question="دوباره؟")


@pytest.mark.django_db
def test_writing_only_for_writing_or_guided_production(user, lesson, configured, fake_chat):
    activity = _evaluated_activity(user, lesson)
    skill = activity.revision.exercise.skill
    if skill != "writing":
        with pytest.raises(AIError) as exc:
            services.writing_feedback(user, activity.pk)
        assert exc.value.code == "ai_not_allowed"


@pytest.mark.django_db
def test_drill_and_roleplay_roundtrip(user, lesson, configured, fake_chat):
    entry = _word_entry()
    ReviewCard.objects.create(
        user=user,
        target_type=ReviewTargetType.SENSE,
        target_id=entry.sense_id,
        direction="recognition",
        due_at=timezone.now() - timedelta(minutes=1),
    )
    drill = services.make_drill(user)
    assert drill["items"][0]["prompt_fa"]
    assert drill["source_words"]

    started = services.start_roleplay(user, lesson.slug)
    conversation = AIConversation.objects.get(pk=started["conversation_id"])
    reply = services.reply_roleplay(user, conversation.pk, "Guten Tag")
    assert reply["reply"]["de"]
    summary = services.finish_roleplay(user, conversation.pk)
    assert summary["summary_fa"] == "خوب بود."


@pytest.mark.django_db
def test_ask_endpoint_validates_and_answers(client, user, configured, fake_chat):
    entry = _word_entry()
    client.force_login(user)
    response = client.post(
        "/api/v1/ai/ask/",
        data=json.dumps({"context_type": "word", "context_id": str(entry.pk), "question": "این چیست؟"}),
        content_type="application/json",
    )
    assert response.status_code == 200
    assert "نام" in response.json()["data"]["answer_fa"]


def test_ask_lesson_context(configured, fake_chat, user, lesson):
    data = services.ask_tutor(
        user, context_type="lesson", context_id=lesson.pk, question="این درس دربارهٔ چیست؟"
    )
    assert data["answer_fa"]


def test_model_routing_prefers_fast_and_deep(configured):
    configured.fast_model = "fast-model"
    configured.deep_model = "deep-model"
    configured.save(update_fields=["fast_model", "deep_model"])

    assert services._model_for(configured, AIRequest.Kind.EXPLAIN) == "fast-model"
    assert services._model_for(configured, AIRequest.Kind.ASK) == "fast-model"
    assert services._model_for(configured, AIRequest.Kind.ROLEPLAY) == "fast-model"
    assert services._model_for(configured, AIRequest.Kind.WRITING) == "deep-model"

    configured.deep_model = ""
    configured.save(update_fields=["deep_model"])
    assert services._model_for(configured, AIRequest.Kind.WRITING) == configured.model


def test_night_summary_uses_recorded_counts(configured, fake_chat, user, lesson):
    session = LearningSession.objects.create(
        user=user, lesson=lesson, mode="lesson", state="completed", night_number=1
    )
    SessionActivity.objects.create(
        session=session,
        order=1,
        kind=ActivityKind.SUMMARY,
        payload={
            "summary": {
                "counts": {"correct_independent": 2, "incorrect": 1},
                "assessment": {"grammar": {"tested": 2, "correct_independent": 1}},
                "review_cards_new": 2,
            },
            "next_preview_fa": "شب بعد: خانواده.",
        },
    )
    data = services.summarize_night(user, str(session.id))
    assert data["summary_fa"]
    assert "کارت" in data["summary_fa"]


def test_weekly_summary_uses_real_report(configured, fake_chat, user):
    data = services.summarize_week(user)
    assert data["summary_fa"]


def test_error_summary_uses_session_errors(configured, fake_chat, user, lesson):
    from apps.mistakes.models import ErrorInstance

    session = LearningSession.objects.create(
        user=user, lesson=lesson, mode="lesson", state="completed", night_number=1
    )
    SessionActivity.objects.create(
        session=session, order=1, kind=ActivityKind.SUMMARY, payload={"summary": {"counts": {}}}
    )
    now = timezone.now()
    ErrorInstance.objects.create(
        user=user,
        session=session,
        source_key="test-error",
        skill="grammar",
        error_type="word_order",
        title_fa="ترتیب جمله",
        first_seen_at=now,
        last_seen_at=now,
    )
    data = services.summarize_errors(user, str(session.id))
    assert data["summary_fa"]
    assert "ترتیب" in data["summary_fa"]


def _word_entry():
    from apps.content.models import VocabularyEntry

    entry = VocabularyEntry.objects.first()
    if entry is not None:
        return entry
    book = VocabularyBook.objects.create(slug="test-book", title="Test", level="A1")
    chapter = VocabularyChapter.objects.create(book=book, order=1, title_de="L1", title_fa="درس")
    return content_services.save_entry(
        chapter=chapter, german="Name", word_type="Noun", meaning_fa="نام", article="der",
        plural="die Namen", link_lesson=False,
    )


@pytest.mark.django_db
def test_ai_pages_render_and_admin_settings_are_gated(client, user, admin, lesson):
    client.force_login(user)
    assert client.get(reverse("ai:drill")).status_code == 200
    assert client.get(reverse("ai:roleplay", args=[lesson.slug])).status_code == 200
    assert client.get(reverse("ai_settings")).status_code == 403

    client.force_login(admin)
    assert client.get(reverse("ai_settings")).status_code == 200
    assert client.get(reverse("settings")).status_code == 200


def test_connection_form_rejects_insecure_base_urls(admin):
    from apps.ai.forms import AIConfigurationForm

    for value in ("http://api.example.com/v1", "https://10.0.0.5/v1", "https://localhost/v1"):
        form = AIConfigurationForm({"base_url": value})
        assert not form.is_valid()
        assert "base_url" in form.errors

    assert not AIConfigurationForm({"base_url": "https://api.example.com/v1"}).errors.get("base_url")


def test_client_blocks_forbidden_hosts_before_connecting(configured, monkeypatch):
    from apps import netguard
    from apps.ai import client as ai_client

    monkeypatch.setattr(netguard, "host_resolves_public", lambda host: False)
    with pytest.raises(AIError) as exc:
        ai_client.chat(configured, [{"role": "user", "content": "hi"}])
    assert exc.value.code == "ai_upstream_error"


def test_client_does_not_follow_redirects():
    from apps.ai.client import _NoRedirect

    assert _NoRedirect().redirect_request(None, None, 302, "Found", {}, "https://evil.example/") is None

