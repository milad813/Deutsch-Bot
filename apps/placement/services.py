"""Optional placement test: one published option item per lesson, server-graded.

It recommends where to start inside A1. It is deliberately not a certificate
and does not touch SRS, streaks or the mistakes notebook.
"""
from apps.curriculum.content.a1 import LESSONS
from apps.curriculum.models import ContentStatus, Lesson
from apps.exercises.models import LessonExercise

MAX_QUESTIONS = 10


def _ordered_lessons(level="A1") -> list[Lesson]:
    if level != "A1":
        from apps.curriculum.selectors import course_lessons

        return list(course_lessons(level).select_related("unit").order_by("unit__order"))
    slugs = [spec["slug"] for spec in LESSONS]
    lessons = Lesson.objects.filter(slug__in=slugs, status=ContentStatus.PUBLISHED)
    by_slug = {lesson.slug: lesson for lesson in lessons}
    return [by_slug[slug] for slug in slugs if slug in by_slug]


def build_questions(level="A1") -> list[dict]:
    by_lesson: dict = {}
    links = (
        LessonExercise.objects.filter(
            stage=LessonExercise.Stage.ASSESSMENT,
            lesson__status=ContentStatus.PUBLISHED,
        )
        .select_related("lesson", "exercise")
        .order_by("lesson_id", "order")
    )
    for link in links:
        by_lesson.setdefault(link.lesson_id, []).append(link)

    questions: list[dict] = []
    for lesson in _ordered_lessons(level):
        for link in by_lesson.get(lesson.id, []):
            revision = link.exercise.published_revision
            if revision is None or revision.answer_policy.payload.get("answer_kind") != "option":
                continue
            options = list(revision.options.order_by("order"))
            if not options:
                continue
            questions.append(
                {"lesson": lesson, "revision": revision, "prompt": revision.prompt, "options": options}
            )
            break
        if len(questions) >= MAX_QUESTIONS:
            break
    return questions


def grade_answers(questions: list[dict], post) -> tuple[int, dict]:
    score = 0
    answers: dict = {}
    for index, question in enumerate(questions):
        raw = post.get(f"q{index}", "")
        answers[str(question["revision"].id)] = raw
        if any(raw == str(option.id) and option.is_correct for option in question["options"]):
            score += 1
    return score, answers


def recommend_lesson(score: int, level="A1") -> Lesson | None:
    lessons = _ordered_lessons(level)[:12]
    if not lessons:
        return None
    if score <= 3:
        index = 0
    elif score <= 6:
        index = 3
    elif score <= 8:
        index = 6
    else:
        index = 9
    return lessons[min(index, len(lessons) - 1)]
