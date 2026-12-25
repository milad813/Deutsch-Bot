"""A1 lesson 1 pilot — a tap-only learning loop for one flagged lesson.

Flow: Today -> encounter -> teaching -> instructional practice -> fresh
checkpoint -> summary. From the summary: recovery checkpoint (after a failed
checkpoint) or the unseen delayed probe when its window opens. Every response
is recorded through the existing learning services; evidence metadata is
attached to the immutable activity payload (see course_progress.py).

No text entry, microphone, desktop or drag is required anywhere in the loop.
"""
from __future__ import annotations

import hashlib
import uuid

from django.db import transaction
from django.urls import reverse
from django.utils import timezone

from apps.curriculum.models import ContentStatus
from apps.exercises.models import AnswerPolicy, Exercise, ExerciseKind, ExerciseRevision, RevisionOption

from . import a1_course, course_progress, pilot
from .a1_questions import Question
from .evidence_store import checkpoint_meta
from .models import ActivityKind, LearningSession, SessionActivity, SessionMode, SessionState
from .session_state import ConflictError, NotFoundError

OPEN = (SessionState.ACTIVE, SessionState.PAUSED)

PURPOSE_PRACTICE = "pilot"
PURPOSE_CHECKPOINT = "pilot-checkpoint"
PURPOSE_RECOVERY = "pilot-recovery"
PURPOSE_PROBE_1D = "pilot-probe-1d"
PURPOSE_PROBE_7D = "pilot-probe-7d"

ACTION_PURPOSES = {
    "pilot": PURPOSE_PRACTICE,
    "pilot-checkpoint": PURPOSE_CHECKPOINT,
    "pilot-recovery": PURPOSE_RECOVERY,
    "pilot-probe-1d": PURPOSE_PROBE_1D,
    "pilot-probe-7d": PURPOSE_PROBE_7D,
}


def _task_key(lesson, task):
    return f"{pilot.pilot_key(lesson)}:{task['id']}"


def _question(task):
    options = [option["text"] for option in task["options"]]
    correct = next(option["text"] for option in task["options"] if option["correct"])
    answer_de = task.get("answer_de", True)
    wrong_notes = {option["text"]: option["rationale_fa"] for option in task["options"] if not option["correct"]}
    prompt = {
        "title_fa": task["title_fa"], "question_fa": task["question_fa"],
        "practice_format": "choice", "a1_pilot": True,
    }
    if task.get("source_de"):
        prompt["source_de"] = task["source_de"]
    if task.get("glossary"):
        prompt["glossary"] = task["glossary"]
    if task.get("translation_fa"):
        prompt["translation_fa"] = task["translation_fa"]
    return Question(
        key=task["id"], skill=task["skill"], title=task["title_fa"],
        options=tuple(options), explanation=task["explanation_fa"],
        source=task.get("source_de", ""), answer_de=answer_de,
        audio=task.get("audio", ""),
        wrong_option_notes=tuple(wrong_notes.items()),
    ), correct, task


def publish_task(lesson, task):
    """Idempotently publish one authored four-option item as a revision."""
    question, correct, _ = _question(task)
    key = _task_key(lesson, task)
    digest = hashlib.sha256(
        repr((question, task["options"], task["explanation_fa"])).encode()
    ).hexdigest()
    source = f"pilot:{pilot.pilot_key(lesson)}:{task['id']}"
    exercise, _created = Exercise.objects.get_or_create(
        source=source,
        defaults={
            "id": uuid.uuid5(uuid.NAMESPACE_URL, source),
            "kind": ExerciseKind.CLOZE_CHOICE,
            "skill": task["skill"],
            "status": ContentStatus.PUBLISHED,
        },
    )
    revision = (
        ExerciseRevision.objects.filter(exercise=exercise, is_published=True)
        .order_by("-revision_number").first()
    )
    if revision is not None and (revision.prompt or {}).get("pilot_digest") == digest:
        return revision
    number = (ExerciseRevision.objects.filter(exercise=exercise).order_by("-revision_number")
              .values_list("revision_number", flat=True).first() or 0) + 1
    prompt = {
        "title_fa": task["title_fa"], "question_fa": task["question_fa"],
        "practice_format": "choice", "a1_pilot": True, "pilot_digest": digest,
        "pilot_options": [option["text"] for option in task["options"]],
    }
    if task.get("source_de"):
        prompt["source_de"] = task["source_de"]
    if task.get("glossary"):
        prompt["glossary"] = task["glossary"]
    if task.get("translation_fa"):
        prompt["translation_fa"] = task["translation_fa"]
    if task.get("audio"):
        prompt["a1_audio"] = task["audio"]
        prompt["audio_de"] = task["audio"]
    correct_note = next(
        (option["rationale_fa"] for option in task["options"] if option["correct"]), task["explanation_fa"]
    )
    policy = AnswerPolicy(payload={
        "answer_kind": "option",
        "display_answer": correct,
        "correct_note_fa": task["explanation_fa"],
        "wrong_note_fa": task["explanation_fa"],
        "wrong_option_notes_fa": {
            option["text"]: option["rationale_fa"] for option in task["options"] if not option["correct"]
        },
    })
    policy.save()
    revision = ExerciseRevision.objects.create(
        exercise=exercise, revision_number=number, prompt=prompt,
        instructions_fa="یک گزینه را انتخاب کن؛ نیازی به نوشتن نیست.",
        answer_policy=policy, is_published=True,
    )
    RevisionOption.objects.bulk_create([
        RevisionOption(
            revision=revision, order=index,
            content={"de": option["text"]} if task.get("answer_de", True) else {"fa": option["text"]},
            is_correct=option["correct"],
        )
        for index, option in enumerate(task["options"])
    ])
    return revision


def _payload_for(lesson, task, purpose):
    objective = task["objective"]
    content = pilot.content_for(lesson) or {}
    labels = content.get("objective_labels", {})
    is_cp = purpose in {
        PURPOSE_CHECKPOINT, PURPOSE_RECOVERY, PURPOSE_PROBE_1D, PURPOSE_PROBE_7D,
    }
    meta = {
        "schema_version": 1,
        "objective": objective, "objective_label_fa": labels.get(objective, ""),
        "purpose": ("checkpoint" if purpose in {PURPOSE_CHECKPOINT, PURPOSE_RECOVERY}
                    else "probe" if purpose in {PURPOSE_PROBE_1D, PURPOSE_PROBE_7D}
                    else "practice"),
        "checkpoint": task.get("checkpoint") or (
            ("a1-l1-probe-1d" if purpose == PURPOSE_PROBE_1D else
             "a1-l1-probe-7d" if purpose == PURPOSE_PROBE_7D else "")
        ),
        "context": task["context"], "family": task["family"],
        "transfer": bool(task.get("transfer")), "unseen": bool(task.get("unseen", True)),
        "size": int(task.get("size") or 0), "skill": task["skill"],
        "difficulty": int(task.get("difficulty") or 1),
        "task_id": task["id"], "policy_version": course_progress.POLICY_VERSION,
    }
    payload = {
        "a1_choice": True, "minutes": 1, "a1_pilot": True,
        "a1_checkpoint": meta,
        "pilot_purpose": purpose, "a1_objective_code": objective,
        "a1_optional": bool(task.get("extension")),
        "a1_question_fa": task["question_fa"],
        "a1_explanation_fa": task["explanation_fa"],
        "a1_rationale_by_option_fa": {
            option["text"]: option["rationale_fa"] for option in task["options"]
        },
        "a1_source_de": task.get("source_de") or task.get("audio") or "",
        "a1_audio": task.get("audio", ""),
    }
    if task.get("audio"):
        payload["a1_read_equivalent"] = task.get("source_de") or task.get("translation_fa") or ""
    return payload


def _teaching_activity(session, order, content):
    kind = ActivityKind.TEACH_CARD
    payload = {
        "a1_pilot": True, "a1_choice": False, "purpose": "pilot-teaching",
        "schema_version": 1, "minutes": 2,
    }
    if content["kind"] == "encounter":
        payload.update({
            "a1_pilot_encounter": True,
            "title_fa": content["title_fa"], "body_fa": content["body_fa"],
            "lines": content["lines"], "translation_fa": content.get("translation_fa", ""),
            "question_fa": content.get("question_fa", ""),
            "check_options": content.get("options", []),
            "explanation_fa": content.get("explanation_fa", ""),
        })
    elif content["id"] == "ext-interest":
        payload.update({
            "a1_pilot_card": True, "optional_extension": True,
            "title_fa": content["title_fa"], "title_de": content["title_de"],
            "body_fa": content["body_fa"], "examples": content.get("examples", []),
        })
    else:
        payload.update({
            "a1_pilot_card": True,
            "title_fa": content["title_fa"], "title_de": content.get("title_de", ""),
            "body_fa": content["body_fa"], "examples": content.get("examples", []),
            "contrast_fa": content.get("contrast_fa", ""),
            "mobile_version": True,
        })
    return SessionActivity(session=session, order=order, kind=kind, payload=payload)


def _build_plan(lesson, purpose, *, warmup_needed=False):
    content = pilot.content_for(lesson)
    if content is None:
        raise NotFoundError("محتوای آزمایشی این درس آماده نیست.")
    plan = []
    if purpose == PURPOSE_PRACTICE:
        plan.extend(_teaching_activity(None, i + 1, item) for i, item in enumerate(content["teaching"]))
        plan.extend(_teaching_activity(None, len(plan) + 1, item) for item in content["extension"])
        tasks = content["practice"]
    elif purpose == PURPOSE_CHECKPOINT:
        tasks = content["checkpoint"]
    elif purpose == PURPOSE_RECOVERY:
        tasks = content["recovery"]
    elif purpose == PURPOSE_PROBE_1D:
        tasks = content["probes"]["1d"]
    elif purpose == PURPOSE_PROBE_7D:
        tasks = content["probes"]["7d"]
    else:
        raise NotFoundError("نوع جلسه پیدا نشد.")
    for index, task in enumerate(tasks, start=len(plan) + 1):
        revision = publish_task(lesson, task)
        plan.append(SessionActivity(
            session=None, order=index, kind=ActivityKind.EXERCISE,
            exercise_id=revision.exercise_id, revision=revision,
            payload=_payload_for(lesson, task, purpose),
        ))
    return plan


def start(user, *, lesson, purpose):
    """Start or resume a pilot session (one open session per purpose)."""
    content = pilot.content_for(lesson)
    if content is None or not pilot.is_enabled(lesson):
        raise NotFoundError("این درس هنوز در مسیر آزمایشی نیست.")
    with transaction.atomic():
        key = f"{lesson.slug}:{purpose}"
        existing = LearningSession.objects.filter(
            user=user, mode=SessionMode.A1_COURSE, study_key=key, state__in=OPEN,
        ).select_for_update().first()
        if existing is not None:
            if existing.state == SessionState.PAUSED:
                from .services import resume

                resume(user=user, session_id=existing.pk)
            return existing, True
        plan = _build_plan(lesson, purpose)
        if not plan:
            raise NotFoundError("آیتمی برای این جلسه آماده نیست.")
        titles = {
            PURPOSE_PRACTICE: "آشنایی با هم‌کلاسی — درس ۱",
            PURPOSE_CHECKPOINT: "سنجش درس ۱ — آشنایی",
            PURPOSE_RECOVERY: "تمرین جبرانی درس ۱",
            PURPOSE_PROBE_1D: "یادآوری یک‌روزه",
            PURPOSE_PROBE_7D: "یادآوری هفت‌روزه",
        }
        now = timezone.now()
        session = LearningSession.objects.create(
            user=user, lesson=lesson, mode=SessionMode.A1_COURSE, study_key=key,
            study_title=titles[purpose], state=SessionState.ACTIVE,
            started_at=now, last_active_at=now, time_budget_minutes=len(plan) + 1,
        )
        for activity in plan:
            activity.session = session
        plan.append(SessionActivity(
            session=session, order=len(plan) + 1, kind=ActivityKind.SUMMARY,
            payload={"pilot_purpose": purpose, "a1_pilot": True},
        ))
        SessionActivity.objects.bulk_create(plan)
        session.current_activity = plan[0]
        session.save(update_fields=["current_activity"])

    from .services import prepare_activity

    if session.current_activity.kind in {ActivityKind.EXERCISE}:
        prepare_activity(user=user, session_id=session.pk, activity=session.current_activity)
    return session, False


def _objective_codes(lesson):
    return list(pilot.checkpoint_objectives(lesson))


def progress_snapshot(user, lesson):
    """Pilot-aware progress for one lesson, in the legacy study shape."""
    a1_course.progress(user, [lesson])
    content = pilot.content_for(lesson)
    if content is None:
        return lesson.study
    rows = course_progress.lesson_evidence(user, [lesson])
    summary = course_progress.summarize(
        rows, _objective_codes(lesson), now=timezone.now(),
    )
    labels = content.get("objective_labels", {})
    for row in summary["objectives"]:
        row["objective_label"] = labels.get(row["objective"], "")
    study = lesson.study
    study["checkpoint_achieved"] = summary["checkpoint_achieved"]
    study["needs_support"] = summary["needs_support"]
    study["review_due"] = summary["review_due"]
    study["objective_progress"] = summary["objectives"]
    study["delayed"] = summary["delayed"]
    study["has_authored_checkpoint"] = True
    study["done"] = summary["checkpoint_achieved"]
    study["legacy_coverage_only"] = False
    return study


def _completed_practice_task_ids(user, lesson):
    return set(
        SessionActivity.objects.filter(
            session__user=user, session__lesson=lesson, session__mode=SessionMode.A1_COURSE,
            kind=ActivityKind.EXERCISE, result__in=["correct_independent", "correct_assisted", "incorrect"],
            payload__a1_pilot=True,
            payload__a1_checkpoint__purpose="practice",
        ).values_list("payload__a1_checkpoint__task_id", flat=True)
    )


def _latest_checkpoint(study):
    """Return (checkpoint_id, passed, complete) for the latest completed attempt."""
    for row in reversed(study.get("objective_progress") or []):
        for checkpoint in row.get("checkpoints") or []:
            if checkpoint.get("complete"):
                return checkpoint
    return None


def apply_to_lessons(user, lessons):
    """Run the legacy coverage adapter and overlay pilot checkpoint evidence."""
    a1_course.progress(user, [lesson for lesson in lessons if not pilot.is_enabled(lesson)] or lessons)
    for lesson in lessons:
        if pilot.is_enabled(lesson):
            progress_snapshot(user, lesson)
    return lessons


def summary(user, session, *, now=None):
    """Summary of a pilot session: practiced / demonstrated / next step."""
    now = now or timezone.now()
    lesson_label = ""
    lesson = session.lesson
    if lesson is not None:
        lesson_label = lesson.title_fa
    study = progress_snapshot(user, lesson) if lesson is not None else {}
    objectives = study.get("objective_progress") or []
    demonstrated = [row for row in objectives if row.get("demonstrated")]
    practiced = [row for row in objectives if row.get("counts", {}).get("responses")]
    content = pilot.content_for(lesson) if lesson is not None else None
    slug = lesson.slug if lesson is not None else ""
    delayed = study.get("delayed", {})
    due_probe = next((key for key, window in delayed.items() if window.get("due")), None)
    practice_ids = {row["id"] for row in content["practice"]} if content else set()
    practice_done = bool(practice_ids) and practice_ids <= _completed_practice_task_ids(user, lesson)
    practice_incomplete = bool(practice_ids) and not practice_done
    latest = _latest_checkpoint(study) if study else None
    recovery_failed = bool(latest and latest.get("checkpoint") == "a1-l1-recovery-1" and not latest.get("passed"))

    def post_url(purpose):
        return reverse("curriculum:pilot_start", args=[slug, purpose]) if slug else ""

    next_action = None
    if study.get("checkpoint_achieved"):
        if due_probe:
            next_action = {
                "action": f"probe-{due_probe}", "label": f"یادآوری {due_probe} (سوال تازه)",
                "reason": "زمان یادآوری رسیده است؛ این سوال جدید، بدون راهنماست.",
                "url": post_url(f"pilot-probe-{due_probe}"), "method": "post",
            }
        else:
            next_action = {
                "action": "probe-pending",
                "label": "یادآوری بعدی هنوز نرسیده است",
                "reason": "برای دیدن شواهد حفظ در فاصلهٔ زمانی به این صفحه برگرد.",
                "url": reverse("curriculum:a1_section", args=[slug, "vocabulary"]) if slug else reverse("curriculum:today"),
                "method": "get",
            }
    elif study.get("needs_support"):
        if recovery_failed:
            next_action = {
                "action": "practice", "label": "تمرین دوباره با توضیح‌های تازه",
                "reason": "سنجش جبرانی هم قبول نشد؛ فعلاً تمرین و توضیح را ادامه بده و سنجش را تکرار نکن.",
                "url": post_url("pilot"), "method": "post",
            }
        else:
            next_action = {
                "action": "recovery", "label": "تمرین جبرانی (سوال‌های تازه)",
                "reason": "سنجش درس قبول نشد؛ توضیح کوتاه و تمرین تازه کمکت می‌کند.",
                "url": post_url("pilot-recovery"), "method": "post",
            }
    elif latest is not None and not latest.get("passed") and not recovery_failed:
        next_action = {
            "action": "recovery", "label": "تمرین جبرانی (سوال‌های تازه)",
            "reason": "سنجش درس قبول نشد؛ تمرین تازه پیش از سنجش بعدی.",
            "url": post_url("pilot-recovery"), "method": "post",
        }
    elif practice_incomplete:
        next_action = {
            "action": "practice", "label": "ادامهٔ تمرین درس ۱",
            "reason": "درس‌نامه و تمرین‌ها را کامل کن؛ بعد سنجش درس می‌آید.",
            "url": post_url("pilot"), "method": "post",
        }
    elif lesson is not None:
        next_action = {
            "action": "checkpoint", "label": "شروع سنجش درس ۱ (چهار سوال برای هر هدف)",
            "reason": "تمرین‌ها را انجام دادی؛ حالا با سوال‌های تازه ببین چه چیزی را واقعاً بلدی.",
            "url": post_url("pilot-checkpoint"), "method": "post",
        }
    return {
        "title_fa": session.study_title,
        "purpose": (session.activities.first().payload or {}).get("pilot_purpose", ""),
        "lesson_title_fa": lesson_label,
        "practiced": [
            {"objective": row["objective"], "responses": row["counts"]["responses"],
             "unassisted_correct": row["counts"]["unassisted_correct"]}
            for row in practiced
        ],
        "demonstrated": [
            {"objective": row["objective"], "label": row.get("objective_label", "")}
            for row in demonstrated
        ],
        "objectives": objectives,
        "checkpoint_achieved": bool(study.get("checkpoint_achieved")),
        "needs_support": bool(study.get("needs_support")),
        "delayed": delayed,
        "next_action": next_action,
        "lesson_slug": slug,
    }


def attach_summary(user, session):
    """Write the pilot summary into the session summary activity (idempotent)."""
    summary_activity = session.activities.filter(kind=ActivityKind.SUMMARY).first()
    if summary_activity is None:
        return None
    from .models import ActivityState

    stored = (summary_activity.payload or {}).get("summary")
    if stored and "checkpoint_achieved" in stored and summary_activity.state == ActivityState.COMPLETED:
        return stored
    data = summary(user, session)
    merged = stored if isinstance(stored, dict) else {}
    summary_activity.payload = {**(summary_activity.payload or {}), "summary": {**merged, **data}}
    summary_activity.save(update_fields=["payload"])
    return summary_activity.payload["summary"]
