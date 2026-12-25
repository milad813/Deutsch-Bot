"""Single next-action resolver shared by Today, lesson detail, summary and API.

Returns: action, target, reason, user_label, fallback. Pure decision function +
thin adapter over the immutable ledger; no text entry anywhere in the labels.

Priority (roadmap Phase 3):
  unresolved sync or resumable current work -> short targeted recovery ->
  due review or delayed probe -> unfinished core objective ->
  fresh checkpoint -> next recommended lesson.

A learner can always override with «ادامه به درس بعد» without recording a pass.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from django.urls import reverse

from . import a1_course, course_progress, pilot, pilot_flow

# Actions
RESUME = "resume"
RECOVERY = "recovery"
REVIEW = "review"
PROBE = "probe"
PRACTICE = "practice"
CHECKPOINT = "checkpoint"
NEXT_LESSON = "next_lesson"
PRACTICE_EXAM = "practice_exam"
DONE = "done"

OPEN_STATES = {"active", "paused"}


@dataclass(frozen=True)
class NextAction:
    action: str
    target: str = ""
    reason: str = ""
    user_label: str = ""
    fallback: str = ""
    url: str = ""
    method: str = "get"
    lesson_slug: str = ""
    extra: dict = field(default_factory=dict)

    def as_dict(self):
        return {
            "action": self.action, "target": self.target, "reason": self.reason,
            "user_label": self.user_label, "fallback": self.fallback,
            "url": self.url, "method": self.method, "lesson_slug": self.lesson_slug,
            **self.extra,
        }


def _open_session(sessions, *, lesson_id=None, level_slug=None):
    for session in sessions:
        if lesson_id is not None and session.lesson_id != lesson_id:
            continue
        if level_slug and (session.lesson is None or session.lesson.unit.course.slug != level_slug):
            continue
        return session
    return None


def resolve(*, user, level, lessons, selected_lesson=None, sessions=None,
            due_count=0, accepted_unit=None, next_lesson=None):
    """Resolve the one recommended action for the current course state.

    ``lessons`` must be the selected level's published lessons ordered by unit.
    ``sessions`` are open (active/paused) course-mode sessions for this user.
    """
    sessions = list(sessions or [])
    profile_slug = None
    for lesson in lessons:
        profile_slug = lesson.unit.course.slug
        break

    if selected_lesson is None and lessons:
        # Default target: first lesson whose checkpoint is not achieved, but an
        # accepted placement may start later (never sent back silently).
        start_order = accepted_unit or 1
        for lesson in lessons:
            if lesson.unit.order < start_order:
                continue
            if not lesson.study.get("done"):
                selected_lesson = lesson
                break
        if selected_lesson is None:
            selected_lesson = lessons[-1] if accepted_unit is None else next(
                (lesson for lesson in lessons if lesson.unit.order >= start_order), lessons[-1]
            )

    # 1) unresolved sync / resumable current work (never override newer placement)
    open_session = _open_session(sessions, level_slug=profile_slug)
    if open_session is not None and open_session.lesson_id:
        if accepted_unit and open_session.lesson and open_session.lesson.unit.order < accepted_unit:
            # Older open session stays visible, but placement is not overridden.
            lesson = selected_lesson or open_session.lesson
            return NextAction(
                CHECKPOINT if pilot.is_enabled(lesson) else PRACTICE,
                target=str(lesson.pk), reason="درس پیشنهادی تعیین سطح از جلسهٔ باز قدیمی‌تر است.",
                user_label="شروع درس پیشنهادی تعیین سطح", fallback="امروز",
                url=_pilot_url(lesson, "pilot") if pilot.is_enabled(lesson) else reverse(
                    "curriculum:a1_section", args=[lesson.slug, "vocabulary"]),
                method="post" if pilot.is_enabled(lesson) else "get",
                lesson_slug=lesson.slug, extra={"open_session_id": str(open_session.pk)},
            )
        return NextAction(
            RESUME, target=str(open_session.pk),
            reason="یک جلسهٔ نیمه‌تمام داری؛ از همان فعالیت ادامه بده.",
            user_label="ادامهٔ جلسهٔ نیمه‌تمام", fallback="امروز",
            url=reverse("learning:runner", args=[open_session.pk]),
            lesson_slug=open_session.lesson.slug,
        )

    if selected_lesson is None:
        return NextAction(
            PRACTICE_EXAM, target="", reason="برای این سطح درس منتشرشده‌ای نیست.",
            user_label="تمرین با نمونه‌آزمون", fallback="امروز",
            url=reverse("learning:goethe_sample"),
        )

    study = selected_lesson.study
    slug = selected_lesson.slug

    # 2) short targeted recovery
    if study.get("legacy_coverage_only") and not study.get("has_authored_checkpoint"):
        # Legacy chapter without an authored checkpoint: coverage/review only.
        if study.get("needs_review") and study.get("tested"):
            return NextAction(
                RECOVERY, target=slug, reason="پاسخ‌های نیازمند مرور داری؛ تمرین هدفمند پیشنهاد می‌شود.",
                user_label="تمرین واژه‌های نیازمند مرور", fallback="امروز",
                url=reverse("curriculum:a1_study_start", args=[slug, "vocab-repair", "review"]),
                method="post", lesson_slug=slug,
            )
        if next_lesson is not None:
            return NextAction(
                NEXT_LESSON, target=next_lesson.slug, reason="درس بعدی پیشنهاد می‌شود.",
                user_label=f"درس بعدی · {next_lesson.title_fa}", fallback="امروز",
                url=reverse("curriculum:lesson_detail", args=[next_lesson.slug]),
                lesson_slug=next_lesson.slug,
            )
    if study.get("needs_support"):
        if pilot.is_enabled(selected_lesson):
            if study.get("recovery_failed"):
                action = PRACTICE
                label = "تمرین دوباره با توضیح‌های تازه"
                url = _pilot_url(selected_lesson, "pilot")
                reason = "سنجش جبرانی هم قبول نشد؛ فعلاً تمرین و توضیح، نه سنجش دوباره."
            else:
                action = RECOVERY
                label = "تمرین جبرانی با سوال‌های تازه"
                url = _pilot_url(selected_lesson, "pilot-recovery")
                reason = "سنجش درس قبول نشد یا یادآوری خطا داشت؛ تمرین تازه پیشنهاد می‌شود."
            return NextAction(
                action, target=slug, reason=reason, user_label=label, fallback="امروز",
                url=url, method="post", lesson_slug=slug,
                extra={"fresh_items": True},
            )
        return NextAction(
            RECOVERY, target=slug, reason="پاسخ‌های نیازمند مرور داری؛ تمرین هدفمند پیشنهاد می‌شود.",
            user_label="تمرین واژه‌های نیازمند مرور", fallback="امروز",
            url=reverse("curriculum:a1_study_start", args=[slug, "vocab-repair", "review"]),
            method="post", lesson_slug=slug,
        )

    # 3) due review or delayed probe
    if due_count:
        return NextAction(
            REVIEW, target="review", reason="کارت‌های مرور موعددار آماده‌اند.",
            user_label="مرور موعددار", fallback="امروز",
            url=reverse("curriculum:a1_review_start"), method="post",
        )
    delayed = study.get("delayed") or {}
    due = next((key for key, window in delayed.items() if window.get("due")), None)
    if due and pilot.is_enabled(selected_lesson):
        return NextAction(
            PROBE, target=f"{slug}:{due}", reason="زمان یادآوری رسیده است؛ سوال تازه و بدون راهنما.",
            user_label=f"یادآوری {due} (سوال تازه)", fallback="امروز",
            url=_pilot_url(selected_lesson, f"pilot-probe-{due}"), method="post",
            lesson_slug=slug,
        )

    # 4) unfinished core objective / fresh checkpoint
    if pilot.is_enabled(selected_lesson) and study.get("has_authored_checkpoint"):
        done_ids = pilot_flow._completed_practice_task_ids(user, selected_lesson)
        required = {row["id"] for row in (pilot.content_for(selected_lesson) or {}).get("practice", [])}
        if required and not required <= done_ids:
            return NextAction(
                PRACTICE, target=slug, reason="درس‌نامه و تمرین‌های چهارگزینه‌ای هنوز کامل نشده‌اند.",
                user_label="شروع درس ۱ — آشنایی با هم‌کلاسی", fallback="امروز",
                url=_pilot_url(selected_lesson, "pilot"), method="post", lesson_slug=slug,
            )
        return NextAction(
            CHECKPOINT, target=slug, reason="تمرین‌ها را کامل کردی؛ با سوال‌های تازه خودت را بسنج.",
            user_label="شروع سنجش درس ۱", fallback="امروز",
            url=_pilot_url(selected_lesson, "pilot-checkpoint"), method="post", lesson_slug=slug,
        )

    # 5) next recommended lesson (older content: coverage only, no mastery claim)
    if next_lesson is not None:
        return NextAction(
            NEXT_LESSON, target=next_lesson.slug, reason="درس بعدی پیشنهاد می‌شود.",
            user_label=f"درس بعدی · {next_lesson.title_fa}", fallback="امروز",
            url=reverse("curriculum:lesson_detail", args=[next_lesson.slug]),
            lesson_slug=next_lesson.slug,
        )
    return NextAction(
        PRACTICE_EXAM, target=slug, reason="این آخرین درس است؛ می‌توانی با نمونه‌آزمون تمرین کنی.",
        user_label="تمرین با نمونه‌آزمون (نه آزمون رسمی)", fallback="امروز",
        url=reverse("learning:goethe_sample"), lesson_slug=slug,
    )


def _pilot_url(lesson, purpose):
    return f"/lessons/{lesson.slug}/pilot/{purpose}/"


def for_lesson(user, lesson, *, due_count=0, sessions=None, lessons=None):
    """Convenience adapter for one lesson detail page."""
    from django.utils import timezone

    if pilot.is_enabled(lesson):
        pilot_flow.progress_snapshot(user, lesson)
    else:
        a1_course.progress(user, [lesson])
    if lessons is None:
        lessons = list(type(lesson).objects.filter(
            status=lesson.status, unit__course_id=lesson.unit.course_id).select_related("unit").order_by("unit__order")
        )
        for row in lessons:
            if pilot.is_enabled(row) and row.pk != lesson.pk:
                pilot_flow.progress_snapshot(user, row)
            elif row.pk != lesson.pk:
                a1_course.progress(user, [row])
    due = due_count or 0
    action = resolve(
        user=user, level=lesson.level or "A1", lessons=lessons,
        selected_lesson=lesson, sessions=sessions, due_count=due,
    )
    return action.as_dict()
