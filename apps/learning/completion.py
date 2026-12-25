"""Finalize sessions and persist their study results and review schedule."""
from django.db import transaction
from django.utils import timezone

from apps.learning.models import (
    ActivityEvent,
    ActivityKind,
    ActivityState,
    Attempt,
    LearningSession,
    ResultCategory,
    SessionActivity,
    SessionMode,
    SessionState,
)
from apps.learning.session_state import ConflictError, activity_title, locked_session
from apps.learning.study_goals import ensure_study_cards
from apps.reviews import services as review_services


@transaction.atomic
def finish(*, user, session_id, force: bool = False) -> dict:
    """Complete the session once; repeated calls return the same summary.

    Unanswered items become ``skipped`` (never ``incorrect``). Lesson
    vocabulary gets directional review cards due the next day; finalization
    is idempotent so a retry never duplicates cards or counts (AC09/AC14).
    """
    session = locked_session(user, session_id)
    now = timezone.now()
    if session.state == SessionState.COMPLETED:
        summary_activity = session.activities.filter(kind=ActivityKind.SUMMARY).first()
        return (summary_activity.payload or {}).get("summary", {}) if summary_activity else {}
    if session.state not in {SessionState.ACTIVE, SessionState.PAUSED}:
        raise ConflictError("این جلسه قابل پایان‌دادن نیست.")

    activities = list(session.activities.select_related("exercise", "revision__exercise").order_by("order"))
    # An evaluated/feedback-shown activity already has a real result; force
    # finishing must never turn it into "skipped" (spec 11.1 / AC14).
    answered_states = {
        ActivityState.COMPLETED,
        ActivityState.EVALUATED,
        ActivityState.FEEDBACK_SHOWN,
        ActivityState.SKIPPED,
        ActivityState.UNAVAILABLE,
    }
    pending = [
        activity
        for activity in activities
        if activity.kind != ActivityKind.SUMMARY and activity.state not in answered_states
    ]
    if pending and not force:
        raise ConflictError(
            f"{len(pending)} فعالیت بی‌پاسخ مانده است؛ برای پایان دادن، پایان را دوباره با تأیید «ثبت بدون پاسخ» بفرست."
        )
    skipped_titles: list[str] = []
    skipped_rows: list[SessionActivity] = []
    for activity in pending:
        title = activity_title(activity)
        skipped_titles.append(title)
        activity.state = ActivityState.SKIPPED
        activity.result = ResultCategory.SKIPPED
        activity.completed_at = now
        skipped_rows.append(activity)
    if skipped_rows:
        SessionActivity.objects.bulk_update(skipped_rows, ["state", "result", "completed_at"])

    # real counts from recorded results — no invented numbers (spec 16.2)
    results = [a.result for a in activities if a.kind in {ActivityKind.EXERCISE, ActivityKind.REVIEW_WARMUP_ITEM} and a.result]
    skills_tested = {}
    for activity in activities:
        if activity.kind == ActivityKind.EXERCISE and activity.result not in {
            "", None, ResultCategory.UNAVAILABLE, ResultCategory.PENDING_EVALUATION, ResultCategory.SKIPPED,
        }:
            skill = activity.exercise.skill
            skills_tested.setdefault(skill, {"tested": 0, "correct_independent": 0})
            skills_tested[skill]["tested"] += 1
            if activity.result == ResultCategory.CORRECT_INDEPENDENT:
                skills_tested[skill]["correct_independent"] += 1

    summary = {
        "schema_version": 1,
        "mode": session.mode,
        "counts": {
            "correct_independent": results.count(ResultCategory.CORRECT_INDEPENDENT),
            "correct_assisted": results.count(ResultCategory.CORRECT_ASSISTED),
            "partially_correct": results.count(ResultCategory.PARTIALLY_CORRECT),
            "incorrect": results.count(ResultCategory.INCORRECT),
            "revealed": results.count(ResultCategory.REVEALED),
            "pending_evaluation": results.count(ResultCategory.PENDING_EVALUATION),
            "skipped": results.count(ResultCategory.SKIPPED),
            "unavailable": results.count(ResultCategory.UNAVAILABLE),
        },
        "observations_count": session.events.filter(kind=ActivityEvent.KIND_OBSERVATION).count(),
        "skills_tested": skills_tested,
        "skipped_titles": [t for t in skipped_titles if t],
        "finished_at": now.isoformat(),
    }
    answered_total = sum(
        summary["counts"][key]
        for key in ("correct_independent", "correct_assisted", "partially_correct", "incorrect", "revealed")
    )
    summary["answered_total"] = answered_total
    summary["accuracy_percent"] = (
        round(100 * summary["counts"]["correct_independent"] / answered_total) if answered_total else 0
    )

    cards_created = 0
    answered = [r for r in results if r and r not in {ResultCategory.SKIPPED, ResultCategory.UNAVAILABLE}]
    mobile_teaching = [activity for activity in activities if activity.kind == ActivityKind.TEACH_CARD
                       and activity.payload.get("study_goal")]
    if session.mode == SessionMode.LESSON and session.lesson_id and answered and mobile_teaching:
        cards_created = ensure_study_cards(user, session.lesson, [
            activity for activity in mobile_teaching if activity.state == ActivityState.COMPLETED
        ], now=now)
    elif session.mode == SessionMode.LESSON and session.lesson_id and answered and not any(
        activity.payload.get("mobile_version") for activity in activities
    ):
        if session.night_number:
            cards_created = review_services.ensure_cards_for_night(
                user,
                session.lesson,
                session.night_number,
                now=now,
                limit=review_services.NEW_CARDS_PER_NIGHT,
            )
            if session.night_number == session.lesson.nights.count():
                # Final night: sweep every remaining word so the whole
                # Lektion ends with at least one card per CSV word.
                cards_created += review_services.ensure_cards_for_lesson(
                    user, session.lesson, now=now, limit=None
                )
        else:
            cards_created = review_services.ensure_cards_for_lesson(
                user, session.lesson, now=now, limit=getattr(user, "daily_goal_new_words", None)
            )

    # End-of-lesson assessment (spec 15): per-skill score from fresh items,
    # kept separate from practice counts — a repeated in-session question is
    # never presented as an assessment result.
    assessment = {}
    for activity in activities:
        if activity.kind == ActivityKind.ASSESSMENT_ITEM and activity.result:
            skill = activity.exercise.skill
            entry = assessment.setdefault(skill, {"tested": 0, "correct_independent": 0, "results": {}})
            entry["results"][activity.result] = entry["results"].get(activity.result, 0) + 1
            if activity.result in {ResultCategory.UNAVAILABLE, ResultCategory.PENDING_EVALUATION, ResultCategory.SKIPPED}:
                continue
            entry["tested"] += 1
            if activity.result == ResultCategory.CORRECT_INDEPENDENT:
                entry["correct_independent"] += 1

    summary["assessment"] = assessment
    assessments = {activity.pk: activity for activity in activities if activity.kind == ActivityKind.ASSESSMENT_ITEM}
    assessment_attempts = Attempt.objects.filter(
        activity_id__in=assessments, evaluation__isnull=False,
    ).select_related("evaluation").order_by("activity__order")
    summary["assessment_answers"] = [
        {"title_fa": activity_title(assessments[attempt.activity_id]), "result": attempt.evaluation.result,
         "body_fa": attempt.evaluation.feedback.get("body_fa", ""),
         "solution": attempt.evaluation.feedback.get("correct_form_de") or attempt.evaluation.feedback.get("model_de", "")}
        for attempt in assessment_attempts
    ]
    summary["has_extra_practice"] = any(
        activity.state == ActivityState.COMPLETED and activity.payload.get("extra_practice")
        for activity in mobile_teaching
    )
    summary["practice_evidence"] = {"recognition": 0, "construction": 0, "recall": 0}
    for activity in activities:
        if activity.result != ResultCategory.CORRECT_INDEPENDENT or activity.kind not in {
            ActivityKind.EXERCISE, ActivityKind.REVIEW_WARMUP_ITEM,
        }:
            continue
        if activity.revision_id:
            form = activity.revision.prompt.get("practice_format")
        else:
            form = "recognition" if activity.payload.get("direction") == "recognition" else "recall"
        if form in summary["practice_evidence"]:
            summary["practice_evidence"][form] += 1
    spoken_tasks = [
        activity.payload["task_slug"] for activity in activities
        if activity.kind == ActivityKind.DIALOG_READING and activity.payload.get("task_slug")
    ]
    if spoken_tasks:
        from apps.speaking.models import SpeakingAttempt

        summary["spoken_recordings"] = SpeakingAttempt.objects.filter(
            user=user, task__slug__in=spoken_tasks, asset__isnull=False, created_at__gte=session.started_at,
        ).values("task_id").distinct().count()
    final_speaking = next((activity for activity in activities if activity.payload.get("exam_speaking")), None)
    if final_speaking:
        summary["exam_speaking"] = final_speaking.state == ActivityState.COMPLETED
    # Versioned threshold (policy, not science): a tested skill under 50%
    # independent success gets a *recommendation*, never a failure label.
    summary["assessment_recommendations"] = [
        skill
        for skill, entry in assessment.items()
        if entry["tested"] and entry["correct_independent"] / entry["tested"] < 0.5
    ]
    if session.mode == SessionMode.LESSON and session.lesson_id and session.night_number:
        done_nights = set(
            LearningSession.objects.filter(
                user=user,
                lesson=session.lesson,
                mode=SessionMode.LESSON,
                state=SessionState.COMPLETED,
                night_number__isnull=False,
            ).values_list("night_number", flat=True)
        )
        done_nights.add(session.night_number)
        next_night = session.lesson.nights.exclude(number__in=done_nights).order_by("number").first()
        summary["lesson_number"] = session.lesson.unit.order if session.lesson.unit_id else None
        summary["lesson_slug"] = session.lesson.slug
        summary["night_number"] = session.night_number
        summary["night_total"] = session.lesson.nights.count()
        summary["lesson_complete"] = next_night is None
        summary["next_night"] = (
            {
                "number": next_night.number,
                "title_fa": next_night.title_fa,
                "title_de": next_night.title_de,
                "focus_fa": next_night.focus_fa,
                "minutes": next_night.estimated_minutes,
                "lesson_slug": session.lesson.slug,
                "lesson_number": session.lesson.unit.order if session.lesson.unit_id else None,
            }
            if next_night is not None
            else None
        )

        current_night = session.lesson.nights.filter(number=session.night_number).first()
        summary["has_homework"] = bool(current_night and current_night.homework)
        if current_night is not None:
            teach = current_night.beats.filter(beat_type="teach").first()
            words = []
            if teach is not None:
                words = [
                    {"de": word.get("de", ""), "fa": word.get("fa", ""), "en": word.get("en", "")}
                    for word in (teach.payload or {}).get("words") or []
                    if isinstance(word, dict)
                    and word.get("role") != "recognition"
                    and word.get("de")
                ][:6]
            summary["recap"] = {
                "grammar_fa": (teach.payload or {}).get("title_fa", "") if teach is not None else "",
                "words": words,
            }

    if session.mode == SessionMode.A1_COURSE:
        summary["a1_title"] = session.study_title
        summary["a1_wrong_answers"] = [
            {"question": row.revision.prompt["question_fa"], "source": row.revision.prompt.get("source_de", "")}
            for row in activities if row.revision_id and row.result == ResultCategory.INCORRECT
        ]
        if session.lesson_id:
            summary["a1_lesson_slug"] = session.lesson.slug
            summary["a1_vocab_next"] = ":vocab-path:" in session.study_key and not session.study_key.endswith(":recap")
            if any(row.payload.get("a1_quiz") for row in activities):
                from apps.learning.a1_course import progress

                study = progress(user, [session.lesson])[0].study
                summary["a1_quiz"] = {key: study[key] for key in ("words", "tested", "wrong")}
    summary["review_cards_new"] = cards_created
    from apps.learning.exam import finalize_exam

    exam_summary = finalize_exam(session, activities, now)
    if exam_summary:
        summary["exam"] = exam_summary
    summary_activity = next((a for a in activities if a.kind == ActivityKind.SUMMARY), None)
    if summary_activity is None:  # defensive: complete without a summary card
        session.state = SessionState.COMPLETED
        session.completed_at = now
        session.current_activity = None
        session.state_version += 1
        session.save(update_fields=["state", "completed_at", "current_activity", "state_version", "updated_at"])
        return summary
    if session.mode == SessionMode.A1_COURSE and ":pilot" in (session.study_key or ""):
        from apps.learning import pilot_flow

        pilot_data = pilot_flow.summary(user, session)
        summary = {**summary, **pilot_data}
        summary["pilot"] = True
    summary_activity.payload = {**summary_activity.payload, "summary": summary}
    summary_activity.state = ActivityState.COMPLETED
    summary_activity.completed_at = now
    summary_activity.save(update_fields=["payload", "state", "completed_at"])

    session.state = SessionState.COMPLETED
    session.completed_at = now
    session.current_activity = summary_activity
    session.state_version += 1
    session.save(update_fields=["state", "completed_at", "current_activity", "state_version", "updated_at"])
    return summary
