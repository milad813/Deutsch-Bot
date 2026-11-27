"""AI feature orchestration: quota, caching, grounding, and safe outputs.

AI output is never written to attempts, review cards, mistakes or progress
metrics. It is an explanation aid, labelled as AI-generated in the UI.
"""
import hashlib
import uuid
from copy import copy

from django.db import IntegrityError
from django.utils import timezone

from apps.content.models import VocabularyEntry
from apps.curriculum.models import Lesson
from apps.learning.models import ActivityKind, ActivityState, SessionActivity
from apps.reviews import services as review_services

from . import client, prompts
from .exceptions import AIError, AIQuotaExceeded, AIUnavailable
from .models import AIConfiguration, AIConversation, AIMessage, AIRequest

MAX_QUESTION = 400
MAX_MESSAGE = 300
MAX_TURNS = 6


def config() -> AIConfiguration:
    # Read-only callers must not create a row on GET; save() handles insert.
    return AIConfiguration.objects.filter(pk=1).first() or AIConfiguration(pk=1)


def available(cfg: AIConfiguration | None = None) -> bool:
    cfg = cfg or config()
    return cfg.ready


def _require(cfg: AIConfiguration) -> None:
    if cfg.ready:
        return
    if not cfg.enabled:
        raise AIUnavailable("هوش مصنوعی توسط مدیر فعال نشده است.")
    if not cfg.has_key:
        raise AIUnavailable("کلید API هوش مصنوعی تنظیم نشده است.")
    raise AIUnavailable("آدرس یا مدل هوش مصنوعی تنظیم نشده است.")


def _day_start():
    now = timezone.localtime(timezone.now())
    return now.replace(hour=0, minute=0, second=0, microsecond=0)


def quota_remaining(user) -> int:
    cfg = config()
    used = AIRequest.objects.filter(user=user, created_at__gte=_day_start()).count()
    return max(0, cfg.daily_limit - used)


def status_payload(user) -> dict:
    cfg = config()
    return {
        "enabled": cfg.enabled,
        "has_key": cfg.has_key,
        "key_last4": cfg.key_last4,
        "model": cfg.model,
        "base_host": client.base_host(cfg.base_url),
        "remaining_today": quota_remaining(user),
        "last_check_at": cfg.last_check_at,
        "last_check_ok": cfg.last_check_ok,
        "last_check_message_fa": cfg.last_check_message_fa,
    }


def _cache_key(*parts) -> str:
    return hashlib.sha256(":".join(str(part) for part in parts).encode()).hexdigest()


def _model_for(cfg, kind):
    """Optional two-model routing; falls back to the single configured model."""
    if kind == AIRequest.Kind.WRITING and cfg.deep_model:
        return cfg.deep_model
    if kind != AIRequest.Kind.WRITING and cfg.fast_model:
        return cfg.fast_model
    return cfg.model


def _record(user, kind, cfg, *, status, error_code="", response=None, latency_ms=None,
            request_tokens=None, response_tokens=None, cache_key=None, conversation=None):
    return AIRequest.objects.create(
        user=user,
        kind=kind,
        conversation=conversation,
        cache_key=cache_key,
        status=status,
        error_code=error_code,
        model=cfg.model,
        prompt_version=prompts.PROMPT_VERSION,
        latency_ms=latency_ms,
        request_tokens=request_tokens,
        response_tokens=response_tokens,
        response=response or {},
    )


def _call(user, kind, cfg, messages, *, max_tokens=700, cache_key=None, conversation=None,
          use_cache=True):
    _require(cfg)
    if cache_key and use_cache:
        cached = AIRequest.objects.filter(
            user=user, kind=kind, cache_key=cache_key, status=AIRequest.Status.OK
        ).first()
        if cached is not None:
            return cached.response, True
    if quota_remaining(user) <= 0:
        raise AIQuotaExceeded()

    call_cfg = copy(cfg)
    call_cfg.model = _model_for(cfg, kind)
    try:
        result = client.chat(call_cfg, messages, max_tokens=max_tokens)
        data = prompts.parse_json(result["content"])
    except AIError as exc:
        _record(user, kind, call_cfg, status=AIRequest.Status.ERROR, error_code=exc.code,
                conversation=conversation)
        raise
    except ValueError:
        _record(user, kind, call_cfg, status=AIRequest.Status.ERROR, error_code="ai_bad_response",
                conversation=conversation)
        raise AIError("ai_bad_response", "پاسخ مدل قابل خواندن نبود؛ دوباره تلاش کن.", status=502) from None

    try:
        _record(
            user, kind, call_cfg,
            status=AIRequest.Status.OK,
            response=data,
            latency_ms=result["latency_ms"],
            request_tokens=result.get("request_tokens"),
            response_tokens=result.get("response_tokens"),
            cache_key=cache_key,
            conversation=conversation,
        )
    except IntegrityError:
        pass
    return data, False


def _parse_uuid(value) -> uuid.UUID:
    try:
        return uuid.UUID(str(value))
    except (TypeError, ValueError, AttributeError):
        raise AIError("not_found", "مورد درخواستی پیدا نشد.", status=404) from None


def _activity_context(user, activity_id) -> tuple[SessionActivity, dict]:
    try:
        activity = (
            SessionActivity.objects.select_related(
                "session__lesson", "revision__exercise", "revision__answer_policy"
            )
            .filter(pk=_parse_uuid(activity_id), session__user=user)
            .first()
        )
    except AIError:
        raise
    if activity is None:
        raise AIError("not_found", "این فعالیت پیدا نشد.", status=404)
    if activity.kind == ActivityKind.ASSESSMENT_ITEM:
        raise AIError("ai_not_allowed", "در حالت آزمون، کمک هوش مصنوعی ارائه نمی‌شود.", status=422)
    if activity.kind not in {ActivityKind.EXERCISE, ActivityKind.REVIEW_WARMUP_ITEM}:
        raise AIError("ai_not_allowed", "برای این فعالیت توضیح هوش مصنوعی وجود ندارد.", status=422)
    attempt = activity.attempts.select_related("evaluation").order_by("-received_at").first()
    if attempt is None or attempt.evaluation is None:
        raise AIError("ai_needs_answer", "اول پاسخ را ثبت کن؛ بعد می‌توانی توضیح بگیری.", status=422)

    revision = activity.revision
    if revision is None:
        raise AIError("ai_not_allowed", "این فعالیت محتوای قابل توضیح ندارد.", status=422)
    evaluation = attempt.evaluation
    prompt = revision.prompt or {}
    policy = revision.answer_policy.payload or {}
    reference = policy.get("display_answer") or ""
    if not reference:
        accepted = policy.get("accepted") or []
        reference = accepted[0] if accepted else ""
    hints = list(revision.hints.all())
    shown = (activity.payload or {}).get("hints_shown", 0) or 0
    lesson = activity.session.lesson
    context = {
        "lesson": {
            "title_fa": lesson.title_fa if lesson else "",
            "title_de": lesson.title_de if lesson else "",
            "level": lesson.level if lesson else "A1",
        },
        "exercise": {
            "kind": revision.exercise.kind,
            "skill": revision.exercise.skill,
            "title_fa": prompt.get("title_fa", ""),
            "instructions_fa": revision.instructions_fa,
            "prompt": {
                key: prompt[key]
                for key in ("source_de", "template_de", "item_de", "question_fa")
                if prompt.get(key)
            },
        },
        "attempt": {
            "user_answer": attempt.answer,
            "result": evaluation.result,
            "feedback": evaluation.feedback,
            "dimensions": evaluation.dimensions,
            "hints_shown": [hint.text_fa for hint in hints[:shown]],
            "reference_answer_after_submit": reference,
        },
    }
    return activity, context


def explain_attempt(user, activity_id):
    cfg = config()
    _require(cfg)
    activity, context = _activity_context(user, activity_id)
    key = _cache_key(activity.id, activity.revision_id,
                     _model_for(cfg, AIRequest.Kind.EXPLAIN),
                     prompts.PROMPT_VERSION, "explain")
    data, cached = _call(user, AIRequest.Kind.EXPLAIN, cfg, prompts.explain_messages(context),
                         max_tokens=700, cache_key=key)
    cleaned = prompts.clean_explain(data)
    if not cleaned["explanation_fa"]:
        raise AIError("ai_bad_response", "مدل توضیح قابل استفاده‌ای برنگرداند.", status=502)
    return {**cleaned, "cached": cached}


def writing_feedback(user, activity_id):
    cfg = config()
    _require(cfg)
    activity, context = _activity_context(user, activity_id)
    skill = activity.revision.exercise.skill
    if skill != "writing" and activity.revision.exercise.kind != "guided_production":
        raise AIError("ai_not_allowed", "بازخورد نوشته فقط برای تمرین‌های نوشتاری است.", status=422)
    key = _cache_key(activity.id, activity.revision_id,
                     _model_for(cfg, AIRequest.Kind.WRITING),
                     prompts.PROMPT_VERSION, "writing")
    data, cached = _call(user, AIRequest.Kind.WRITING, cfg, prompts.writing_messages(context),
                         max_tokens=800, cache_key=key)
    cleaned = prompts.clean_writing(data)
    if not cleaned["corrected_de"]:
        raise AIError("ai_bad_response", "مدل نسخهٔ اصلاح‌شده برنگرداند.", status=502)
    return {**cleaned, "cached": cached}


def ask_tutor(user, *, context_type: str, context_id, question: str):
    cfg = config()
    _require(cfg)
    question = (question or "").strip()
    if not question:
        raise AIError("invalid", "سؤال خالی است.", status=422)
    if len(question) > MAX_QUESTION:
        raise AIError("invalid", f"سؤال حداکثر {MAX_QUESTION} نویسه است.", status=422)

    if context_type == "exercise":
        _activity, context = _activity_context(user, context_id)
    elif context_type == "word":
        entry = VocabularyEntry.objects.select_related("sense", "lexeme").filter(
            pk=_parse_uuid(context_id), is_active=True
        ).first()
        if entry is None:
            raise AIError("not_found", "این واژه پیدا نشد.", status=404)
        context = {
            "word": {
                "german": entry.spoken_german,
                "meaning_fa": entry.meaning_fa,
                "word_type": entry.word_type,
                "plural": entry.plural,
                "example_de": entry.example_de,
                "collocation_de": entry.collocation_de,
            },
            "level": "A1",
        }
    elif context_type == "lesson":
        lesson = Lesson.objects.filter(pk=_parse_uuid(context_id), status="published").first()
        if lesson is None:
            raise AIError("not_found", "این درس پیدا نشد.", status=404)
        context = {
            "lesson_title_fa": lesson.title_fa,
            "lesson_title_de": lesson.title_de,
            "summary_fa": lesson.summary_fa,
            "objectives": [
                link.objective.description_fa
                for link in lesson.lesson_objectives.select_related("objective").order_by("order")
            ],
            "level": lesson.level,
        }
    else:
        raise AIError("invalid", "نوع زمینهٔ پرسش معتبر نیست.", status=422)

    data, cached = _call(user, AIRequest.Kind.ASK, cfg,
                         prompts.ask_messages(context, question), max_tokens=500)
    answer = str(data.get("answer_fa") or "").strip()
    if not answer:
        raise AIError("ai_bad_response", "پاسخ قابل استفاده‌ای برنگشت.", status=502)
    return {"answer_fa": answer[:4000], "cached": cached}


def summarize_night(user, session_id: str):
    """Short AI recap from the recorded session summary; never changes data."""
    cfg = config()
    _require(cfg)
    activity = (
        SessionActivity.objects.select_related("session__lesson")
        .filter(
            session__user=user,
            session_id=_parse_uuid(session_id),
            kind=ActivityKind.SUMMARY,
        )
        .first()
    )
    if activity is None:
        raise AIError("not_found", "این جلسه پیدا نشد.", status=404)
    session = activity.session
    if session.state != "completed":
        raise AIError("ai_night_open", "جلسه هنوز تمام نشده است.", status=422)
    payload = activity.payload or {}
    summary = payload.get("summary") or {}
    if not summary:
        raise AIError("ai_night_open", "خلاصهٔ این جلسه ثبت نشده است.", status=422)

    assessment = {
        skill: {
            "tested": entry.get("tested", 0),
            "correct_independent": entry.get("correct_independent", 0),
        }
        for skill, entry in (summary.get("assessment") or {}).items()
    }
    context = {
        "lesson": session.lesson.title_fa if session.lesson_id else "",
        "counts": summary.get("counts") or {},
        "assessment": assessment,
        "skills_tested": summary.get("skills_tested") or {},
        "review_cards_new": summary.get("review_cards_new", 0),
        "next_preview_fa": payload.get("next_preview_fa", ""),
        "level": "A1",
    }
    key = _cache_key(
        "night_summary",
        str(session.id),
        _model_for(cfg, AIRequest.Kind.NIGHT_SUMMARY),
        prompts.PROMPT_VERSION,
    )
    data, cached = _call(
        user,
        AIRequest.Kind.NIGHT_SUMMARY,
        cfg,
        prompts.night_summary_messages(context),
        max_tokens=300,
        cache_key=key,
    )
    text = str(data.get("summary_fa") or "").strip()
    if not text:
        raise AIError("ai_bad_response", "خلاصهٔ قابل استفاده‌ای برنگشت.", status=502)
    return {"summary_fa": text[:2000], "cached": cached}


def summarize_week(user):
    """Weekly AI recap from the deterministic weekly report; numbers are read-only."""
    cfg = config()
    _require(cfg)
    from apps.curriculum.selectors import weekly_report_data

    data = weekly_report_data(user)
    recent = [
        {
            "lesson": item["lesson"].title_fa,
            "night": item["session"].night_number,
        }
        for item in data["completed_nights"]
    ]
    next_night = data["next_night"]
    context = {
        "stats": data["stats"],
        "due_count": data["due_count"],
        "open_mistakes": data["open_mistakes"],
        "suggestions": data["suggestions"],
        "completed_nights": recent,
        "next_night": (
            {
                "lesson": next_night["lesson"].title_fa,
                "night": next_night["night"].number,
            }
            if next_night
            else None
        ),
        "level": "A1",
    }
    key = _cache_key(
        "weekly_summary",
        user.pk,
        data["week_start"].isoformat(),
        _model_for(cfg, AIRequest.Kind.WEEKLY_SUMMARY),
        prompts.PROMPT_VERSION,
    )
    payload, cached = _call(
        user,
        AIRequest.Kind.WEEKLY_SUMMARY,
        cfg,
        prompts.weekly_summary_messages(context),
        max_tokens=350,
        cache_key=key,
    )
    text = str(payload.get("summary_fa") or "").strip()
    if not text:
        raise AIError("ai_bad_response", "خلاصهٔ قابل استفاده‌ای برنگشت.", status=502)
    return {"summary_fa": text[:2500], "cached": cached}


def summarize_errors(user, session_id: str):
    """2–3 error patterns from this session only; no answer keys or data changes."""
    cfg = config()
    _require(cfg)
    activity = (
        SessionActivity.objects.select_related("session__lesson")
        .filter(
            session__user=user,
            session_id=_parse_uuid(session_id),
            kind=ActivityKind.SUMMARY,
        )
        .first()
    )
    if activity is None:
        raise AIError("not_found", "این جلسه پیدا نشد.", status=404)
    session = activity.session
    if session.state != "completed":
        raise AIError("ai_night_open", "جلسه هنوز تمام نشده است.", status=422)

    from apps.mistakes.models import ErrorInstance

    rows = list(
        ErrorInstance.objects.filter(user=user, session_id=session.id)
        .order_by("-times_seen", "-last_seen_at")[:3]
    )
    if not rows:
        raise AIError("ai_no_errors", "در این جلسه خطای ثبت‌شده‌ای نیست.", status=422)
    context = {
        "lesson": session.lesson.title_fa if session.lesson_id else "",
        "errors": [
            {
                "title_fa": row.title_fa,
                "error_type": row.error_type,
                "skill": row.skill,
                "times_seen": row.times_seen,
            }
            for row in rows
        ],
        "level": "A1",
    }
    key = _cache_key(
        "error_summary",
        str(session.id),
        _model_for(cfg, AIRequest.Kind.ERROR_SUMMARY),
        prompts.PROMPT_VERSION,
    )
    payload, cached = _call(
        user,
        AIRequest.Kind.ERROR_SUMMARY,
        cfg,
        prompts.error_summary_messages(context),
        max_tokens=300,
        cache_key=key,
    )
    text = str(payload.get("summary_fa") or "").strip()
    if not text:
        raise AIError("ai_bad_response", "خلاصهٔ قابل استفاده‌ای برنگشت.", status=502)
    return {"summary_fa": text[:2000], "cached": cached}


def make_drill(user, *, refresh: bool = False):
    cfg = config()
    _require(cfg)
    cards = list(review_services.due_cards(user)[:8])
    if not cards:
        raise AIError("ai_no_due_words", "فعلاً واژهٔ موعدداری نداری؛ بعد از یک درس برگرد.", status=422)
    details = review_services.review_target_details(cards)
    words = []
    for card in cards:
        detail = details.get(card.id)
        if not detail:
            continue
        words.append(
            {
                "german": (f"{detail['article']} {detail['base_form']}".strip()),
                "meaning_fa": detail["meaning_fa"],
                "plural": detail.get("plural_form", ""),
                "example_de": detail.get("example_de", ""),
            }
        )
    if not words:
        raise AIError("ai_no_due_words", "واژهٔ قابل استفاده‌ای برای تمرین پیدا نشد.", status=422)

    local_day = timezone.localdate().isoformat()
    key = _cache_key("drill", user.pk, local_day,
                     _model_for(cfg, AIRequest.Kind.DRILL), prompts.PROMPT_VERSION,
                     ":".join(sorted(item["german"] for item in words)))
    if not refresh:
        cached = AIRequest.objects.filter(
            user=user, kind=AIRequest.Kind.DRILL, cache_key=key, status=AIRequest.Status.OK
        ).first()
        if cached is not None:
            return {
                **cached.response,
                "source_words": cached.response.get(
                    "source_words", [item["german"] for item in words]
                ),
                "cached": True,
            }
    data, cached = _call(user, AIRequest.Kind.DRILL, cfg, prompts.drill_messages(words),
                         max_tokens=900,
                         cache_key=None if refresh else key,
                         use_cache=not refresh)
    cleaned = prompts.clean_drill(data)
    if not cleaned["items"]:
        raise AIError("ai_bad_response", "تمرین قابل استفاده‌ای ساخته نشد.", status=502)
    result = {**cleaned, "source_words": [item["german"] for item in words]}
    AIRequest.objects.filter(
        user=user, kind=AIRequest.Kind.DRILL, cache_key=key, status=AIRequest.Status.OK
    ).update(response=result)
    return {**result, "cached": cached}


def _scene(lesson: Lesson) -> dict:
    passage = lesson.passages.first()
    lines = []
    if passage is not None:
        for line in (passage.lines or []):
            if isinstance(line, dict) and line.get("de"):
                lines.append({"speaker": line.get("speaker", ""), "de": line["de"]})
    return {
        "lesson_title_fa": lesson.title_fa,
        "lesson_title_de": lesson.title_de,
        "summary_fa": lesson.summary_fa,
        "objectives": [objective.description_fa for objective in lesson.objectives.all()],
        "dialog": lines[:12],
        "level": lesson.level,
    }


def start_roleplay(user, lesson_slug: str):
    cfg = config()
    _require(cfg)
    lesson = Lesson.objects.filter(slug=lesson_slug, status="published").first()
    if lesson is None:
        raise AIError("not_found", "این درس پیدا نشد.", status=404)
    scene = _scene(lesson)
    scene_fa = f"موقعیت: {lesson.title_fa}"
    conversation = AIConversation.objects.create(
        user=user, kind=AIConversation.Kind.ROLEPLAY, lesson=lesson, scene_fa=scene_fa
    )
    try:
        data, _cached = _call(
            user, AIRequest.Kind.ROLEPLAY, cfg,
            prompts.roleplay_start_messages(scene),
            max_tokens=300,
            conversation=conversation,
        )
        opening = prompts.clean_roleplay(data.get("opening") or {})
        if not opening["de"]:
            raise AIError("ai_bad_response", "شروع مکالمه ساخته نشد.", status=502)
    except AIError:
        conversation.delete()
        raise
    AIMessage.objects.create(
        conversation=conversation, role=AIMessage.Role.ASSISTANT, content=opening
    )
    return {
        "conversation_id": str(conversation.id),
        "scene_fa": scene_fa,
        "opening": opening,
    }


def conversation_for(user, conversation_id) -> AIConversation | None:
    return AIConversation.objects.filter(pk=_parse_uuid(conversation_id), user=user).first()


def reply_roleplay(user, conversation_id, message: str):
    cfg = config()
    _require(cfg)
    conversation = conversation_for(user, conversation_id)
    if conversation is None:
        raise AIError("not_found", "این مکالمه پیدا نشد.", status=404)
    if conversation.state != AIConversation.State.ACTIVE:
        raise AIError("ai_roleplay_finished", "این مکالمه تمام شده است.", status=422)
    if conversation.turns_used >= MAX_TURNS:
        raise AIError("ai_roleplay_finished", "نوبت‌های این مکالمه تمام شده‌اند؛ جمع‌بندی را ببین.", status=422)
    message = (message or "").strip()
    if not message:
        raise AIError("invalid", "پیام خالی است.", status=422)
    if len(message) > MAX_MESSAGE:
        raise AIError("invalid", f"پیام حداکثر {MAX_MESSAGE} نویسه است.", status=422)

    AIMessage.objects.create(
        conversation=conversation, role=AIMessage.Role.USER, content={"text": message}
    )
    transcript = _transcript(conversation)
    scene = _scene(conversation.lesson) if conversation.lesson else {}
    data, _cached = _call(
        user, AIRequest.Kind.ROLEPLAY, cfg,
        prompts.roleplay_reply_messages(scene, transcript, message),
        max_tokens=400,
        conversation=conversation,
    )
    reply = prompts.clean_roleplay(data)
    if not reply["de"]:
        raise AIError("ai_bad_response", "پاسخ قابل استفاده‌ای برنگشت.", status=502)
    AIMessage.objects.create(
        conversation=conversation, role=AIMessage.Role.ASSISTANT, content=reply
    )
    conversation.turns_used += 1
    conversation.save(update_fields=["turns_used", "updated_at"])
    return {
        "reply": reply,
        "turn": conversation.turns_used,
        "done": conversation.turns_used >= MAX_TURNS,
    }


def finish_roleplay(user, conversation_id):
    conversation = conversation_for(user, conversation_id)
    if conversation is None:
        raise AIError("not_found", "این مکالمه پیدا نشد.", status=404)
    if conversation.summary_fa:
        return {"summary_fa": conversation.summary_fa, "phrases": conversation.phrases, "cached": True}
    cfg = config()
    _require(cfg)
    scene = _scene(conversation.lesson) if conversation.lesson else {}
    data, cached = _call(
        user, AIRequest.Kind.ROLEPLAY, cfg,
        prompts.roleplay_finish_messages(scene, _transcript(conversation)),
        max_tokens=500,
        conversation=conversation,
    )
    summary = prompts.clean_summary(data)
    conversation.summary_fa = summary["summary_fa"]
    conversation.phrases = summary["phrases"]
    conversation.state = AIConversation.State.FINISHED
    conversation.save(update_fields=["summary_fa", "phrases", "state", "updated_at"])
    return {**summary, "cached": cached}


def _transcript(conversation) -> list[dict]:
    lines = []
    for message in conversation.messages.all():
        if message.role == AIMessage.Role.USER:
            lines.append({"role": "user", "text": message.content.get("text", "")})
        else:
            text = message.content.get("de", "")
            if message.content.get("fa"):
                text += f" (ترجمه: {message.content['fa']})"
            lines.append({"role": "assistant", "text": text})
    return lines


def test_connection(user):
    cfg = config()
    if not cfg.base_url or not cfg.model or not cfg.has_key:
        raise AIUnavailable("برای تست، آدرس، مدل و کلید را کامل کن.")
    try:
        result = client.chat(
            cfg,
            [{"role": "user", "content": "پاسخ فقط: OK"}],
            max_tokens=5,
            temperature=0,
        )
    except AIError as exc:
        cfg.last_check_at = timezone.now()
        cfg.last_check_ok = False
        cfg.last_check_message_fa = exc.message_fa
        cfg.save(update_fields=["last_check_at", "last_check_ok", "last_check_message_fa", "updated_at"])
        _record(user, AIRequest.Kind.TEST, cfg, status=AIRequest.Status.ERROR, error_code=exc.code)
        raise
    cfg.last_check_at = timezone.now()
    cfg.last_check_ok = True
    cfg.last_check_message_fa = "اتصال برقرار است."
    cfg.save(update_fields=["last_check_at", "last_check_ok", "last_check_message_fa", "updated_at"])
    _record(user, AIRequest.Kind.TEST, cfg, status=AIRequest.Status.OK,
            latency_ms=result["latency_ms"], response_tokens=result.get("response_tokens"))
    return {"latency_ms": result["latency_ms"], "model": result["model"]}
