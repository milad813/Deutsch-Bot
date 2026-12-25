"""Timed A1 mini-mock exam: blueprint, deadlines, scoring (Goethe-style)."""
import math
from datetime import timedelta
from decimal import Decimal

from django.urls import reverse
from django.utils import timezone

from apps.content.media import study_assets
from apps.content.models import MediaAsset
from apps.curriculum.content.a1_mobile import FINAL_SPEAKING
from apps.curriculum.content.level_topics import final_items_for
from apps.curriculum.content.tutorpack import SOURCE_PREFIX
from apps.curriculum.levels import get_profile, level_for_blueprint
from apps.exercises.models import Exercise, ExerciseKind, LessonExercise
from apps.learning.models import (
    ActivityKind,
    ActivityState,
    ExamRun,
    ExamSection,
    ResultCategory,
)
from apps.learning.session_start import published_revision_map

MINI_BLUEPRINT = "a1-mini-mock-v1"
RUN_MINUTES = 45
MINI_FULL = 12
MINI_SAFE = 8
SECTION_SPEC = {
    "hoeren": {"label_fa": "شنیدن", "points": Decimal("35.0"), "start": 0, "end": 10},
    "lesen": {"label_fa": "خواندن", "points": Decimal("35.0"), "start": 10, "end": 22},
    "schreiben": {"label_fa": "انتخاب صورت نوشتاری درست (بدون تایپ)", "points": Decimal("30.0"), "start": 22, "end": 37},
    "sprechen": {"label_fa": "انتخاب صورت گفتاری درست (بدون ضبط، بدون نمرهٔ صحبت‌کردن)", "points": Decimal("0.0"), "start": 37, "end": 42},
}
LEGACY_SECTION_FOR_KIND = {
    "listening_choice": "hoeren",
    "reading_question": "lesen",
    "free_writing": "schreiben",
}
AUTHORED_WRITING_SOURCE = f"{SOURCE_PREFIX}:a1-mobile-final-writing"


def _ordered_links(*, lessons, kinds, stage=None):
    qs = LessonExercise.objects.filter(lesson__in=lessons, exercise__kind__in=kinds)
    if stage:
        qs = qs.filter(stage=stage)
    return list(qs.select_related("exercise", "lesson").order_by("lesson__unit__order", "order"))


def _pick_by_lesson(links, revision_map, predicate, lesson_order):
    """First deterministic candidate per lesson (unit order, link order)."""
    picked = {}
    seen_sources = set()
    for link in links:
        revision = revision_map.get(link.exercise_id)
        if revision is None or revision.is_suspended or not predicate(link, revision):
            continue
        source = link.exercise.source or str(link.exercise_id)
        if source in seen_sources:
            continue
        key = lesson_order.get(link.lesson_id)
        if key is None or key in picked:
            continue
        seen_sources.add(source)
        picked[key] = (link.lesson, link.exercise, revision)
    return picked


def _build_listening(user, lessons, lesson_order):
    links = _ordered_links(lessons=lessons, kinds=[ExerciseKind.LISTENING_CHOICE])
    revision_map = published_revision_map([link.exercise for link in links])
    refs = []
    for link in links:
        revision = revision_map.get(link.exercise_id)
        media_ref = str((revision.prompt or {}).get("media_ref") or "").strip() if revision else ""
        if media_ref:
            refs.append(media_ref)
    assets = study_assets(user.pk, list(dict.fromkeys(refs)), kind=MediaAsset.Kind.AUDIO) if refs else {}
    return _pick_by_lesson(
        links,
        revision_map,
        lambda link, revision: bool((revision.prompt or {}).get("media_ref"))
        and (revision.prompt or {}).get("media_ref") in assets,
        lesson_order,
    )


def _build_reading(lessons, lesson_order):
    links = _ordered_links(
        lessons=lessons, kinds=[ExerciseKind.READING_QUESTION], stage=LessonExercise.Stage.ASSESSMENT
    )
    revision_map = published_revision_map([link.exercise for link in links])
    return _pick_by_lesson(
        links, revision_map, lambda link, revision: bool((revision.prompt or {}).get("text_de")), lesson_order
    )


def _writing_pick(links, revision_map, *, exclude_id=None, require_checklist=True):
    for link in links:
        revision = revision_map.get(link.exercise_id)
        if revision is None or revision.is_suspended or link.exercise_id == exclude_id:
            continue
        policy = revision.answer_policy.payload
        if require_checklist and not policy.get("checklist_fa"):
            continue
        return link.lesson, link.exercise, revision
    return None


def _build_writing(lessons):
    authored = list(
        Exercise.objects.filter(source=AUTHORED_WRITING_SOURCE, lesson_links__lesson__in=lessons)
        .distinct()[:1]
    )
    links = _ordered_links(lessons=lessons, kinds=[ExerciseKind.FREE_WRITING])
    revision_map = published_revision_map([*(link.exercise for link in links), *authored])
    items = []
    for exercise in authored:
        revision = revision_map.get(exercise.id)
        if revision is not None and not revision.is_suspended:
            items.append((exercise.lesson_links.first().lesson, exercise, revision))
            break
    exclude = items[0][1].id if items else None
    second = _writing_pick(links, revision_map, exclude_id=exclude)
    if second is None:
        second = _writing_pick(links, revision_map, exclude_id=exclude, require_checklist=False)
    if second is not None:
        items.append(second)
    return items


def _authored_items(lessons, level="A1"):
    """The authored final items (3 Hören + 3 Lesen + 1 Schreiben), or None."""
    final_lesson = lessons[-1]
    prefix = get_profile(level).source_prefix
    authored = {f"{prefix}:{item['key']}": order for order, item in enumerate(final_items_for(level)())}
    bank = list(
        Exercise.objects.filter(lesson_links__lesson=final_lesson, source__in=authored)
    )
    bank.sort(key=lambda exercise: authored[exercise.source])
    revision_map = published_revision_map(bank)
    items = [
        (final_lesson, exercise, revision_map[exercise.id])
        for exercise in bank
        if exercise.id in revision_map and not revision_map[exercise.id].is_suspended
    ]
    if len(items) != len(authored):
        return None
    return items


def build_mini_mock(user, lessons, level="A1"):
    """Blueprint: 12/12/2, else 8/8/2, else the 7 authored items, else legacy (None)."""
    lesson_order = {lesson.id: index for index, lesson in enumerate(lessons)}
    hoeren = _build_listening(user, lessons, lesson_order)
    lesen = _build_reading(lessons, lesson_order)
    writing = _build_writing(lessons)
    count = min(len(hoeren), len(lesen), MINI_FULL)
    if count >= MINI_SAFE and writing:
        keys = sorted(hoeren)[:count], sorted(lesen)[:count]
        return _plan(
            "mini",
            {
                "hoeren": [hoeren[key] for key in keys[0]],
                "lesen": [lesen[key] for key in keys[1]],
                "schreiben": writing,
                "sprechen": None,
            },
            blueprint=get_profile(level).exam_blueprint,
        )
    authored = _authored_items(lessons, level)
    if authored:
        grouped = {"hoeren": [], "lesen": [], "schreiben": [], "sprechen": None}
        for lesson, exercise, revision in authored:
            key = LEGACY_SECTION_FOR_KIND.get(exercise.kind)
            if key:
                grouped[key].append((lesson, exercise, revision))
        if grouped["hoeren"] and grouped["lesen"] and grouped["schreiben"]:
            return _plan("authored", grouped, blueprint=get_profile(level).exam_blueprint)
    return None


def _plan(mode, sections, *, blueprint=None):
    rows = []
    for key in ("hoeren", "lesen", "schreiben", "sprechen"):
        section_items = sections.get(key) or []
        if not section_items:
            continue
        rows.append({"key": key, "items": section_items, **SECTION_SPEC[key]})
    rows.append({"key": "sprechen", "items": [], **SECTION_SPEC["sprechen"]})
    return {
        "mode": mode,
        "sections": rows,
        "blueprint": blueprint or (MINI_BLUEPRINT if mode == "mini" else "a1-authored-v1"),
    }


def now_ms(value):
    return int(value.timestamp() * 1000)


def _round_half(value: float) -> Decimal:
    return Decimal(str(math.floor(value * 2) / 2))


def section_label(key):
    return SECTION_SPEC.get(key, {}).get("label_fa", "")


def create_exam_run(session, plan, now):
    """Persist ExamRun + timed sections for a non-legacy blueprint."""
    if plan["mode"] == "legacy":
        return None
    run = ExamRun.objects.create(
        user_id=session.user_id,
        session=session,
        blueprint_key=plan.get("blueprint") or (MINI_BLUEPRINT if plan["mode"] == "mini" else "a1-authored-v1"),
        started_at=now,
        deadline_at=now + timedelta(minutes=RUN_MINUTES),
    )
    sections = [
        ExamSection(
            run=run,
            key=row["key"],
            order=index,
            points_max=row["points"],
            starts_at=now + timedelta(minutes=row["start"]),
            deadline_at=now + timedelta(minutes=row["end"]),
            item_count=len(row["items"]),
        )
        for index, row in enumerate(plan["sections"])
    ]
    ExamSection.objects.bulk_create(sections)
    return run


def _section_key(activity):
    return (activity.payload or {}).get("exam_section") or ""


def sync_exam(session, now=None):
    """Close expired sections/run; idempotent under the locked session row."""
    run = getattr(session, "exam_run", None)
    if run is None or run.status != ExamRun.Status.ACTIVE:
        return False
    from apps.learning.models import SessionActivity, SessionState

    if session.state != SessionState.ACTIVE:
        return False
    now = now or timezone.now()
    sections = list(run.sections.order_by("order"))
    activities = list(session.activities.order_by("order"))
    changed = False
    for section in sections:
        if section.status != ExamSection.Status.ACTIVE or now < section.deadline_at:
            continue
        stale = [
            activity
            for activity in activities
            if _section_key(activity) == section.key
            and activity.kind in {ActivityKind.EXERCISE, ActivityKind.ASSESSMENT_ITEM}
            and activity.state in {ActivityState.READY, ActivityState.PRESENTED}
        ]
        for activity in stale:
            activity.state = ActivityState.SKIPPED
            activity.result = ResultCategory.SKIPPED
            activity.completed_at = now
        if stale:
            SessionActivity.objects.bulk_update(stale, ["state", "result", "completed_at"])
        section.status = ExamSection.Status.EXPIRED
        section.submitted_at = now
        section.save(update_fields=["status", "submitted_at"])
        changed = True

    if now >= run.deadline_at:
        run.status = ExamRun.Status.EXPIRED
        run.submitted_at = now
        run.save(update_fields=["status", "submitted_at"])
        from apps.learning.completion import finish

        finish(user=session.user, session_id=session.id, force=True)
        return True

    current = next((a for a in activities if a.id == session.current_activity_id), None)
    if current is not None and current.state in {ActivityState.READY, ActivityState.PRESENTED}:
        return changed
    next_open = next(
        (
            activity
            for activity in activities
            if activity.state in {ActivityState.READY, ActivityState.PRESENTED}
            and (current is None or activity.order > current.order)
        ),
        None,
    )
    if next_open is not None and (current is None or next_open.id != current.id):
        session.current_activity = next_open
        session.state_version += 1
        session.last_active_at = now
        session.save(update_fields=["current_activity", "state_version", "last_active_at", "updated_at"])
        changed = True
    return changed


def _writing_tasks(section, items, now):
    tasks = []
    per = float(section.points_max) / len(items) if items else 0
    for activity in items:
        attempt = activity.attempts.select_related("evaluation").order_by("-received_at").first()
        text = str((attempt.answer or {}).get("value", "")) if attempt else ""
        words = len(text.split())
        policy = activity.revision.answer_policy.payload if activity.revision_id else {}
        min_words = int(policy.get("min_words") or 0)
        checklist = [str(row) for row in (policy.get("checklist_fa") or [])]
        gate = bool(attempt) and (words >= min_words if min_words else words > 0)
        title = (activity.revision.prompt or {}).get("title_fa", "") if activity.revision_id else ""
        tasks.append(
            {
                "order": activity.order,
                "title_fa": title,
                "min_words": min_words,
                "words": words,
                "gate": gate,
                "checklist": checklist,
                "checked": [False] * len(checklist),
                "confirmed": not checklist,
                "points": round((per / 2 if gate else 0) + (per / 2 if not checklist else 0), 1),
            }
        )
    return tasks


def finalize_exam(session, activities, now):
    """Score the run when the session finishes; idempotent by session lock."""
    run = getattr(session, "exam_run", None) if session.mode == "review" else None
    if run is None:
        return None
    if run.status == ExamRun.Status.ACTIVE:
        run.status = ExamRun.Status.SUBMITTED
    run.submitted_at = run.submitted_at or now
    sections = list(run.sections.order_by("order"))
    section_items = {}
    for activity in activities:
        key = _section_key(activity)
        if key and activity.kind == ActivityKind.ASSESSMENT_ITEM:
            section_items.setdefault(key, []).append(activity)
    for section in sections:
        items = section_items.get(section.key, [])
        if section.key == "schreiben":
            tasks = _writing_tasks(section, items, now)
            section.detail = {**(section.detail or {}), "tasks": tasks}
            section.item_count = len(tasks)
            section.correct_count = sum(1 for task in tasks if task["gate"])
            section.points_earned = sum((Decimal(str(task["points"])) for task in tasks), Decimal("0"))
        elif section.key == "sprechen":
            spoken = [activity for activity in activities if (activity.payload or {}).get("exam_speaking")]
            section.item_count = len(spoken)
            section.correct_count = sum(1 for activity in spoken if activity.state == ActivityState.COMPLETED)
            section.points_earned = Decimal("0")
        else:
            counted = [
                activity
                for activity in items
                if activity.result not in {ResultCategory.UNAVAILABLE, ResultCategory.PENDING_EVALUATION}
            ]
            correct = sum(1 for activity in counted if activity.result == ResultCategory.CORRECT_INDEPENDENT)
            section.item_count = len(counted)
            section.correct_count = correct
            ratio = correct / len(counted) if counted else 0
            section.points_earned = _round_half(ratio * float(section.points_max))
        section.submitted_at = section.submitted_at or now
        section.status = (
            ExamSection.Status.EXPIRED if now >= section.deadline_at else ExamSection.Status.SUBMITTED
        )
    ExamSection.objects.bulk_update(
        sections, ["status", "submitted_at", "item_count", "correct_count", "points_earned", "detail"]
    )
    run.total_points = sum((section.points_earned for section in sections), Decimal("0"))
    writing = next((section for section in sections if section.key == "schreiben"), None)
    tasks = (writing.detail or {}).get("tasks", []) if writing else []
    confirmed_all = all(task["confirmed"] for task in tasks) if tasks else True
    run.passed = (run.total_points >= run.pass_points) if confirmed_all else None
    run.save(update_fields=["status", "submitted_at", "total_points", "passed"])
    return {
        "run_id": str(run.id),
        "status": run.status,
        "blueprint_key": run.blueprint_key,
        "total_points": float(run.total_points),
        "pass_points": run.pass_points,
        "passed": run.passed,
        "writing_pending": not confirmed_all,
        "result_url": reverse("learning:exam_result", args=[str(run.id)]),
        "sections": [
            {
                "key": section.key,
                "label_fa": section_label(section.key),
                "points": float(section.points_earned),
                "points_max": float(section.points_max),
                "correct_count": section.correct_count,
                "item_count": section.item_count,
            }
            for section in sections
        ],
    }


def _rescore_run(run):
    sections = list(run.sections.all())
    writing = next((section for section in sections if section.key == "schreiben"), None)
    tasks = (writing.detail or {}).get("tasks", []) if writing else []
    confirmed_all = all(task["confirmed"] for task in tasks) if tasks else True
    run.total_points = sum((section.points_earned for section in sections), Decimal("0"))
    run.passed = (run.total_points >= run.pass_points) if confirmed_all else None
    run.save(update_fields=["total_points", "passed"])
    return confirmed_all


def apply_writing_form(run, data):
    """Store post-submission checklist ticks and recompute the writing score."""
    section = run.sections.filter(key="schreiben").first()
    if section is None:
        return None
    tasks = (section.detail or {}).get("tasks", [])
    per = float(section.points_max) / len(tasks) if tasks else 0
    for task_index, task in enumerate(tasks):
        checked = [
            data.get(f"check_{task_index}_{item_index}") == "on"
            for item_index in range(len(task["checklist"]))
        ]
        task["checked"] = checked
        task["confirmed"] = all(checked) if checked else True
        task["points"] = round(
            (per / 2 if task["gate"] else 0) + (per / 2 if task["confirmed"] else 0), 1
        )
    section.detail = {**(section.detail or {}), "tasks": tasks}
    section.points_earned = sum((Decimal(str(task["points"])) for task in tasks), Decimal("0"))
    section.save(update_fields=["detail", "points_earned"])
    _rescore_run(run)
    return section


def exam_snapshot(run, current, *, now=None):
    """Read-only timer block for the runner; never exposes answer keys."""
    now = now or timezone.now()
    sections = list(run.sections.order_by("order"))
    key = _section_key(current)
    section = next((row for row in sections if row.key == key), None)
    deadline = section.deadline_at if section else run.deadline_at
    index = next((position + 1 for position, row in enumerate(sections) if row.key == key), 0)
    return {
        "run_id": str(run.id),
        "section_key": key,
        "section_label": section_label(key) or "آماده‌سازی",
        "section_index": index,
        "section_count": len(sections),
        "deadline_ms": now_ms(deadline),
        "server_now_ms": now_ms(now),
        "remaining_sec": max(0, int((deadline - now).total_seconds())),
        "pass_points": run.pass_points,
        "expire_url": reverse("learning:exam_expire", args=[run.session_id]),
    }


def result_context(run):
    """Server-built result page data: per-section scores, answers, writing checks."""
    from apps.learning.models import Attempt

    session = run.session
    sections = list(run.sections.order_by("order"))
    activities = [
        activity
        for activity in session.activities.select_related("exercise", "revision").order_by("order")
        if activity.kind == ActivityKind.ASSESSMENT_ITEM
    ]
    evaluations = {
        attempt.activity_id: attempt.evaluation
        for attempt in Attempt.objects.filter(
            activity__in=activities, evaluation__isnull=False
        ).select_related("evaluation")
    }
    answers = []
    for activity in activities:
        evaluation = evaluations.get(activity.id)
        if evaluation is None:
            continue
        title = (activity.revision.prompt or {}).get("title_fa", "") if activity.revision_id else ""
        answers.append(
            {
                "title_fa": title,
                "section": _section_key(activity),
                "result": evaluation.result,
                "solution": evaluation.feedback.get("correct_form_de")
                or evaluation.feedback.get("model_de", ""),
                "body_fa": evaluation.feedback.get("body_fa", ""),
            }
        )
    for section in sections:
        section.label_fa = section_label(section.key)
    writing = next((section for section in sections if section.key == "schreiben"), None)
    tasks = (writing.detail or {}).get("tasks", []) if writing else []
    for task in tasks:
        checked = task.get("checked") or []
        task["rows"] = [
            {"label": item, "checked": checked[index] if index < len(checked) else False}
            for index, item in enumerate(task.get("checklist") or [])
        ]
    return {
        "run": run,
        "session": session,
        "sections": sections,
        "answers": answers,
        "writing_tasks": tasks,
        "course_level": level_for_blueprint(run.blueprint_key),
    }
