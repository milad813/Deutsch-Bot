"""Resolve a completed session's next action against the learner's current progress."""

from django.urls import reverse

from apps.curriculum.content.level_topics import topics_for
from apps.curriculum.models import ContentStatus, Lesson
from apps.curriculum.templatetags.fa_dates import fa_number

from . import a1_course
from .models import LearningSession, SessionMode, SessionState


def _link(label, name, *args):
    return {"label": label, "url": reverse(name, args=args)}


def _post(label, name, api_name, *args):
    return {**_link(label, name, *args), "api": reverse(api_name, args=args)}


def _study(label, lesson, action, part):
    return _post(label, "curriculum:a1_study_start", "api:a1_study_start", lesson.slug, action, part)


def _night(lesson, number):
    return _post(f"ادامه به شب {fa_number(number)}", "learning:start_night", "api:archive_night", lesson.slug, number)


def _next_lesson(lesson):
    return Lesson.objects.filter(
        status=ContentStatus.PUBLISHED, unit__course_id=lesson.unit.course_id,
        unit__order__gt=lesson.unit.order,
    ).order_by("unit__order", "pk").first()


def _next_night_number(user, lesson):
    completed = LearningSession.objects.filter(
        user=user, lesson=lesson, mode=SessionMode.LESSON, state=SessionState.COMPLETED, night_number__isnull=False,
    ).values_list("night_number", flat=True)
    return lesson.nights.exclude(number__in=completed).order_by("number").values_list("number", flat=True).first()


def _next_course_action(user, session, map_link):
    lesson = session.lesson
    action, _, part = session.study_key.removeprefix(lesson.slug + ":").partition(":")
    from . import pilot

    if pilot.is_enabled(lesson) and action.startswith("pilot"):
        from . import pilot_flow

        data = pilot_flow.attach_summary(user, session)
        report = _link("دیدن خلاصهٔ سنجش و گام بعدی", "curriculum:pilot_report", lesson.slug)
        next_action = (data or {}).get("next_action")
        if next_action and next_action.get("method") == "post":
            return {"label": next_action["label"], "url": next_action["url"],
                    "api": next_action["url"]}
        return report
    a1_course.progress(user, [lesson])
    study = lesson.study
    path = a1_course.vocabulary_path(lesson, study["words"])
    vocabulary_remaining = study["words"] and not path["recapped"]

    def continue_vocabulary():
        if path["part"] == "recap":
            return _study("تمرین جمع‌بندی واژگان", lesson, "vocab-path", "continue")
        was_short = action == "vocab-path" and part.endswith(("a", "b"))
        next_part = "short" if was_short and path["short_available"] else "continue"
        return _study("ادامهٔ مسیر واژگان", lesson, "vocab-path", next_part)

    if action in {"vocab-path", "vocab"} and vocabulary_remaining:
        return continue_vocabulary()

    def quiz():
        label = "ادامهٔ سنجش واژگان" if study["tested"] else "شروع سنجش واژگان"
        return _post(label, "curriculum:a1_quiz_start", "api:a1_quiz_start", lesson.slug)

    if action in {"vocab-quiz", "vocab-repair"} and study["tested"] < study["words"]:
        return quiz()

    level = lesson.level or "A1"
    for topic in topics_for(level).get(lesson.unit.order, ()):
        if f"{lesson.slug}:grammar:{topic.key}" not in study["completed"]:
            return _study(f"گرامر بعدی · {topic.title}", lesson, "grammar", topic.key)

    if study["tested"] < study["words"]:
        return continue_vocabulary() if vocabulary_remaining else quiz()

    if study["needs_review"] and (
        action in {"vocab-quiz", "vocab-repair"}
        or (study["tested"] >= study["words"] and study["grammar_done"] >= study["topics"])
    ):
        # Wrong coverage is activity, not achievement: recommend targeted
        # recovery before the next lesson (manual navigation stays open).
        return _study("تمرین واژه‌های نیازمند مرور", lesson, "vocab-repair", "review")

    next_lesson = _next_lesson(lesson)
    if next_lesson:
        return _link(f"درس بعدی · {next_lesson.title_fa}", "curriculum:lesson_detail", next_lesson.slug)
    return map_link


def navigation(user, session, summary):
    lesson = session.lesson
    next_action = _link("بازگشت به امروز", "curriculum:today")
    links = {"primary": next_action}
    exam_url = (summary.get("exam") or {}).get("result_url")
    if exam_url:
        links["primary"] = {"label": "دیدن کارنامهٔ آزمون", "url": exam_url}
        return links
    if lesson is None or lesson.status != ContentStatus.PUBLISHED:
        return links

    lesson_link = _link("برگشت به درس", "curriculum:lesson_detail", lesson.slug)
    level = (lesson.level or "A1").lower()
    map_link = _link("نقشهٔ دوره", "curriculum:course_path", level)
    links.update(lesson=lesson_link, course=map_link)
    if session.mode == SessionMode.A1_COURSE:
        links["primary"] = _next_course_action(user, session, map_link)
    elif session.night_number:
        number = _next_night_number(user, lesson)
        if number is not None:
            links["primary"] = _night(lesson, number)
        elif next_lesson := _next_lesson(lesson):
            number = _next_night_number(user, next_lesson)
            label = f"درس بعدی · {next_lesson.title_fa}"
            links["primary"] = (
                _post(label, "learning:start_night", "api:archive_night", next_lesson.slug, number)
                if number is not None else _link(label, "curriculum:lesson_detail", next_lesson.slug)
            )
        else:
            links["primary"] = map_link
    else:
        links["primary"] = lesson_link
    return links
