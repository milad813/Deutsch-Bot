"""Read-only learner snapshots for the web runner and session API."""
from django.urls import reverse

from apps.content.media import study_assets
from apps.content.models import MediaAsset
from apps.exercises.models import ExerciseKind
from apps.learning import exam as exam_services
from apps.learning.models import (
    ActivityKind,
    ActivityState,
    ExamRun,
    ResultCategory,
    SessionActivity,
    SessionMode,
)
from apps.learning.session_state import get_session_or_404, open_presentation
from apps.learning.summary_navigation import navigation as completion_navigation
from apps.reviews.models import ReviewDirection


_STAGE_LABELS = {
    "warmup": "مرور گرم",
    "review": "مرور",
    "teach": "آموزش",
    "input": "ورودی",
    "listening": "شنیدن",
    "practice": "تمرین",
    "production": "تولید",
    "assessment": "آزمون",
    "summary": "جمع‌بندی",
}
_PRODUCTION_KINDS = {"transform", "guided_production", "free_writing"}

_PROMPT_DISPLAY_KEYS = {
    "a1_picture", "a1_picture_alt", "a1_audio", "source_de", "template_de", "item_de", "question_fa", "audio_de", "listen_note_fa",
    "text_de", "text_fa", "glossary", "task_fa", "situation_fa", "points_fa", "genre", "floor_plan",
}


def _stage_for_activity(activity, mode, *, tutor_night=False):
    if activity.kind == ActivityKind.SUMMARY:
        return "summary"
    if activity.kind == ActivityKind.REVIEW_WARMUP_ITEM:
        return "review" if mode in {SessionMode.REVIEW, SessionMode.REMEDIATION} else "warmup"
    if activity.kind == ActivityKind.TEACH_CARD:
        return "teach"
    if activity.kind == ActivityKind.DIALOG_READING and activity.payload.get("speaking"):
        return "production"
    if activity.kind in {
        ActivityKind.OBJECTIVES_INTRO,
        ActivityKind.DIALOG_READING,
        ActivityKind.VOCAB_INTRO,
    }:
        return "input"
    if activity.kind == ActivityKind.ASSESSMENT_ITEM:
        return "assessment"
    if activity.kind == ActivityKind.EXERCISE:
        if activity.payload.get("a1_review") or activity.payload.get("a1_retry"):
            return "review"
        if tutor_night and activity.exercise.skill == "listening":
            return "listening"
        if activity.exercise.skill == "writing" or activity.exercise.kind in _PRODUCTION_KINDS:
            return "production"
        return "practice"
    return "practice"


def _stage_payload(activities, current, mode, *, tutor_night=False):
    seen = []
    for activity in activities:
        key = _stage_for_activity(activity, mode, tutor_night=tutor_night)
        if key not in seen:
            seen.append(key)
    current_key = (
        _stage_for_activity(current, mode, tutor_night=tutor_night) if current else (seen[0] if seen else "none")
    )
    stages = [{"key": key, "label_fa": _STAGE_LABELS[key]} for key in seen]
    if tutor_night:
        open_stages = {
            _stage_for_activity(activity, mode, tutor_night=True)
            for activity in activities
            if activity.state not in {ActivityState.COMPLETED, ActivityState.SKIPPED, ActivityState.UNAVAILABLE}
        }
        for stage in stages:
            stage["complete"] = stage["key"] not in open_stages
    position = next((i + 1 for i, stage in enumerate(stages) if stage["key"] == current_key), 0)
    return {
        "stage_key": current_key,
        "stage_label_fa": _STAGE_LABELS.get(current_key, ""),
        "stage_position": position,
        "stage_count": len(stages),
        "stages": stages,
    }


def get_snapshot(*, user, session_id) -> dict:
    """Full server snapshot for the runner page.

    Answer keys (options.is_correct, accepted variants, correct option ids)
    are never included. The owner's own submitted answer and feedback are.
    """
    session = get_session_or_404(user, session_id)
    activities = list(session.activities.select_related("exercise").order_by("order"))
    done = sum(1 for a in activities if a.state in {ActivityState.COMPLETED, ActivityState.SKIPPED, ActivityState.UNAVAILABLE})
    summary_activity = next((a for a in activities if a.kind == ActivityKind.SUMMARY), None)
    lesson_title = session.lesson.title_fa if session.lesson else "مرور"

    current = next((activity for activity in activities if activity.id == session.current_activity_id), None)
    current_payload = None
    if current is not None:
        current.session = session
        current_payload = _activity_snapshot(current)

    last_feedback = None
    if current is not None and current.state in {ActivityState.EVALUATED, ActivityState.FEEDBACK_SHOWN}:
        item = current_payload.get("exercise") or current_payload.get("review_item") or {}
        last_feedback = item.get("feedback")
    recent_feedback = None
    if current is not None and current_payload and last_feedback is None:
        previous = next((row for row in reversed(activities) if row.order < current.order), None)
        if previous is not None and (previous.payload or {}).get("inline_feedback"):
            recent_feedback = _feedback_snapshot(previous)
            if recent_feedback and previous.revision_id and previous.exercise.skill == "listening":
                prompt = previous.revision.prompt
                if prompt.get("reveal_transcript", True):
                    asset = study_assets(user.pk, [prompt["media_ref"]], kind=MediaAsset.Kind.AUDIO).get(prompt["media_ref"]) if prompt.get("media_ref") else None
                    recent_feedback["transcript_de"] = asset.transcript_de if asset else prompt.get("audio_de", "")

    stage = _stage_payload(activities, current, session.mode, tutor_night=session.night_number is not None)
    lesson = session.lesson
    lesson_number = lesson.unit.order if lesson is not None and lesson.unit_id else None
    night = lesson.nights.filter(number=session.night_number).first() if lesson is not None and session.night_number else None
    summary = summary_activity.payload.get("summary") if summary_activity else None
    if summary is not None and night is not None:
        # Summaries recorded before homework became optional lack this field.
        summary = {"has_homework": bool(night.homework), **summary}
        if current_payload is not None and current.kind == ActivityKind.SUMMARY:
            current_payload["summary"] = summary
    current_index = next(
        (index + 1 for index, activity in enumerate(activities) if current is not None and activity.id == current.id),
        0,
    )
    remaining_minutes = sum(
        int((activity.payload or {}).get("minutes") or 1)
        for activity in activities
        if activity.state not in {ActivityState.COMPLETED, ActivityState.SKIPPED, ActivityState.UNAVAILABLE}
    )
    data = {
        "session": {
            "id": str(session.id),
            "mode": session.mode,
            "state": session.state,
            "lesson_id": str(session.lesson_id) if session.lesson_id else "",
            "lesson_title_fa": lesson_title,
            "lesson_number": lesson_number,
            "lesson_slug": lesson.slug if lesson else "",
            "study_key": session.study_key,
            "study_title": session.study_title,
            "night_number": session.night_number,
            "night_title_fa": night.title_fa if night is not None else "",
            "night_title_de": night.title_de if night is not None else "",
            "time_budget_minutes": session.time_budget_minutes,
            "activity_index": current_index,
            "activity_total": sum(1 for a in activities if a.kind != ActivityKind.SUMMARY),
            "estimated_remaining_minutes": remaining_minutes,
            "state_version": session.state_version,
            "progress_done": done,
            "progress_total": sum(1 for a in activities if a.kind != ActivityKind.SUMMARY),
            **stage,
        },
        "activities": [
            {
                "order": a.order,
                "kind": a.kind,
                "state": a.state,
                "result": a.result or "",
            }
            for a in activities
        ],
        "current": current_payload,
        "feedback": last_feedback,
        "recent_feedback": recent_feedback,
        "summary": summary,
        "completion_navigation": completion_navigation(user, session, summary) if summary is not None else None,
    }
    run = getattr(session, "exam_run", None)
    if run is not None and run.status == ExamRun.Status.ACTIVE and current is not None:
        data["exam"] = exam_services.exam_snapshot(run, current)
    return data


def _feedback_snapshot(activity: SessionActivity) -> dict | None:
    attempt_row = activity.attempts.select_related("evaluation", "presentation").order_by("-received_at").first()
    if attempt_row is None or attempt_row.evaluation is None:
        return None
    evaluation = attempt_row.evaluation
    if (activity.payload or {}).get("independent_check"):
        return {
            "result": "pending_evaluation" if evaluation.result == ResultCategory.PENDING_EVALUATION else "recorded",
            "feedback": {"title_fa": "پاسخ ثبت شد."},
            "dimensions": [],
            "user_answer": attempt_row.answer,
            "user_answer_text": attempt_row.answer.get("value", ""),
        }
    answer = attempt_row.answer
    items = attempt_row.presentation.rendered.get("items", [])
    if answer.get("type") == "option":
        chosen = next((item for item in items if item.get("option_id") == answer.get("option_id")), {})
        answer_text = chosen.get("de") or chosen.get("fa") or chosen.get("meaning_fa", "")
    elif answer.get("type") == "tokens":
        tokens = {item["token_id"]: item["text"] for item in items}
        answer_text = " ".join(tokens[token] for token in answer.get("order", []) if token in tokens)
    else:
        answer_text = answer.get("value", "")
    return {
        "result": evaluation.result,
        "feedback": evaluation.feedback,
        "dimensions": evaluation.dimensions,
        "user_answer": answer,
        "user_answer_text": answer_text,
    }


def _activity_snapshot(activity: SessionActivity) -> dict | None:
    base = {
        "order": activity.order,
        "kind": activity.kind,
        "state": activity.state,
        "result": activity.result or "",
    }
    if activity.kind in {ActivityKind.EXERCISE, ActivityKind.ASSESSMENT_ITEM}:
        return {**base, "exercise": _exercise_snapshot(activity)}
    if activity.kind == ActivityKind.REVIEW_WARMUP_ITEM:
        if activity.state == ActivityState.UNAVAILABLE:
            return {**base, "unavailable_reason": activity.payload.get("unavailable_reason", "")}
        return {**base, "review_item": _review_snapshot(activity)}
    if activity.kind == ActivityKind.SUMMARY:
        return {**base, "summary": activity.payload.get("summary")}
    # observation activities: content only
    content = {k: v for k, v in (activity.payload or {}).items() if k != "schema_version"}
    return {**base, "content": content}


def _exercise_snapshot(activity: SessionActivity) -> dict:
    revision = activity.revision
    prompt = revision.prompt or {}
    variant_index = (activity.payload or {}).get("variant_index", 0) or 0
    variants = (revision.answer_policy.payload.get("variants") or [])
    if variant_index and variant_index <= len(variants):
        prompt = {**prompt, **(variants[variant_index - 1].get("prompt") or {})}
    hints = list(revision.hints.all())
    shown = (activity.payload or {}).get("hints_shown", 0)
    assessment = activity.kind == ActivityKind.ASSESSMENT_ITEM
    answered = activity.state in {ActivityState.EVALUATED, ActivityState.FEEDBACK_SHOWN}
    prompt_display = {k: v for k, v in prompt.items() if k in _PROMPT_DISPLAY_KEYS}
    if (
        revision.exercise.kind == ExerciseKind.READING_QUESTION
        and not assessment and not prompt.get("text_de") and not prompt.get("source_de")
        and activity.session.lesson_id and activity.session.night_number is None
    ):
        # Older lessons kept their dialogue in a separate activity.
        passage = (activity.payload or {}).get("reading_dialogue")
        if passage is None:
            passage = activity.session.activities.filter(
                kind=ActivityKind.DIALOG_READING, order__lt=activity.order,
            ).order_by("-order").values_list("payload", flat=True).first()
        if passage:
            lines = [line for line in passage.get("lines", []) if line.get("de")]
            prompt_display["dialogue_lines"] = lines
            prompt_display["text_de"] = "\n".join(
                f"{line['speaker']}: {line['de']}" if line.get("speaker") else line["de"]
                for line in lines
            )
            prompt_display["text_fa"] = passage.get("translation_fa", "")
    show_help = answered and not assessment
    if assessment or not prompt.get("reveal_translation", True) or (prompt.get("help_after_answer") and not answered):
        prompt_display.pop("text_fa", None)
        prompt_display.pop("glossary", None)
    elif prompt.get("text_fa_after_answer") and not answered:
        prompt_display.pop("text_fa", None)
    media_ref = str(prompt.get("media_ref") or "").strip()
    if media_ref:
        asset = study_assets(activity.session.user_id, [media_ref], kind=MediaAsset.Kind.AUDIO).get(media_ref)
        available = asset is not None
        transcript = ""
        if available and not assessment and prompt.get("reveal_transcript", True):
            if show_help or not prompt.get("help_after_answer"):
                transcript = asset.transcript_de.strip()
        prompt_display["media"] = {
            "url": asset.file.url if available else "",
            "book_ref": asset.book_ref if asset is not None else "",
            "missing": not available,
            "has_transcript": bool(transcript),
            "transcript_de": transcript,
        }
    data = {
        "exercise_kind": revision.exercise.kind,
        "skill": revision.exercise.skill,
        "activity_id": str(activity.id),
        "state": activity.state,
        "assessment": assessment,
        "a1_choice": activity.payload.get("a1_choice", False),
        "a1_origin": activity.payload.get("a1_origin"),
        "a1_retry": activity.payload.get("a1_retry", False),
        "title_fa": prompt.get("title_fa", ""),
        "prompt": prompt_display,
        "instructions_fa": revision.instructions_fa,
        "revision_number": revision.revision_number,
        "hints_total": len(hints),
        "hints_shown": shown,
        "hints": [h.text_fa for h in hints[:shown]],
        "presentation_id": None,
        "rendered": None,
        "feedback": None,
        "user_answer": None,
    }
    lesson = activity.session.lesson
    if (
        revision.exercise.skill == "grammar"
        and lesson is not None
        and lesson.unit_id
        and activity.session.lesson_id
    ):
        data["grammar_url"] = f"{reverse('grammar:index')}?lesson={lesson.unit.order}"
    presentation = open_presentation(activity) if activity.state == ActivityState.PRESENTED else None
    if presentation is not None:
        data["presentation_id"] = str(presentation.id)
        data["rendered"] = presentation.rendered
    elif activity.state in {ActivityState.EVALUATED, ActivityState.FEEDBACK_SHOWN}:
        data["feedback"] = _feedback_snapshot(activity)
    return data


def _review_snapshot(activity: SessionActivity) -> dict:
    payload = activity.payload or {}
    target = payload.get("target", {})
    direction = payload.get("direction")
    answered = activity.state in {ActivityState.EVALUATED, ActivityState.FEEDBACK_SHOWN}
    # Production prompt is the Persian meaning: the German form must not leak
    # before the user's own attempt (spec 10.3).
    show_target_form = direction == ReviewDirection.RECOGNITION or answered
    data = {
        "state": activity.state,
        "direction": direction,
        "target": {
            "meaning_fa": target.get("meaning_fa", ""),
            "meaning_en": target.get("meaning_en", "") if answered else "",
            "example_en": target.get("example_en", "") if answered else "",
            "base_form": target.get("base_form", "") if show_target_form else "",
            "article": target.get("article", "") if show_target_form else "",
            "plural_form": target.get("plural_form", "") if show_target_form else "",
            "speak_text": target.get("speak_text", "") if show_target_form else "",
        },
        "cloze_de": (payload.get("policy") or {}).get("cloze_de", ""),
        "presentation_id": None,
        "rendered": None,
        "feedback": None,
        "user_answer": None,
    }
    presentation = open_presentation(activity) if activity.state == ActivityState.PRESENTED else None
    if presentation is not None:
        data["presentation_id"] = str(presentation.id)
        data["rendered"] = presentation.rendered
    elif answered:
        data["feedback"] = _feedback_snapshot(activity)
    return data
