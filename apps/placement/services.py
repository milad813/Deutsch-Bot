"""Optional placement test: one published option item per lesson, server-graded.

It recommends where to start within the selected course. It is deliberately not a certificate
and does not touch SRS, streaks or the mistakes notebook.
"""
from collections import Counter
from random import SystemRandom

from apps.curriculum.content.a1 import LESSONS
from apps.curriculum.models import ContentStatus, Lesson
from apps.curriculum.selectors import course_lessons
from apps.exercises.models import LessonExercise

MAX_QUESTIONS = 10


def _ordered_lessons(level="A1") -> list[Lesson]:
    lessons = list(course_lessons(level).select_related("unit").order_by("unit__order"))
    if lessons or level != "A1":
        return lessons
    slugs = [spec["slug"] for spec in LESSONS]
    lessons = Lesson.objects.filter(slug__in=slugs, status=ContentStatus.PUBLISHED)
    by_slug = {lesson.slug: lesson for lesson in lessons}
    return [by_slug[slug] for slug in slugs if slug in by_slug]


def build_questions(level="A1") -> list[dict]:
    lessons = _ordered_lessons(level)
    by_lesson: dict = {}
    links = (
        LessonExercise.objects.filter(
            stage=LessonExercise.Stage.ASSESSMENT,
            lesson__in=lessons,
        )
        .select_related("lesson", "exercise")
        .order_by("lesson_id", "order")
    )
    for link in links:
        by_lesson.setdefault(link.lesson_id, []).append(link)

    questions: list[dict] = []
    for lesson in lessons:
        for link in by_lesson.get(lesson.id, []):
            revision = link.exercise.published_revision
            if (revision is None or revision.answer_policy.payload.get("answer_kind") != "option"
                    or revision.prompt.get("audio_de") or revision.prompt.get("media_ref")):
                continue
            options = list(revision.options.order_by("order"))
            if len(options) < 2 or not any(option.is_correct for option in options):
                continue
            questions.append(
                {"lesson": lesson, "revision": revision, "prompt": revision.prompt, "options": options}
            )
            break
        if len(questions) >= MAX_QUESTIONS:
            break
    return questions


def shuffle_options(questions):
    rng = SystemRandom()
    position_counts = Counter()
    for question in questions:
        options = question["options"]
        rng.shuffle(options)
        correct = next(option for option in options if option.is_correct)
        positions = range(len(options))
        least_used = min(position_counts[position] for position in positions)
        position = rng.choice([pos for pos in positions if position_counts[pos] == least_used])
        options.remove(correct)
        options.insert(position, correct)
        position_counts[position] += 1


def grade_answers(questions: list[dict], post) -> tuple[int, dict]:
    score = 0
    answers: dict = {}
    for index, question in enumerate(questions):
        raw = post.get(f"q{index}", "")
        answers[str(question["revision"].id)] = raw
        if any(raw == str(option.id) and option.is_correct for option in question["options"]):
            score += 1
    return score, answers


def recommend_lesson(score: int, level="A1", total=MAX_QUESTIONS) -> Lesson | None:
    lessons = _ordered_lessons(level)[:12]
    if not lessons:
        return None
    score = score * MAX_QUESTIONS // total if total else 0
    if score <= 3:
        index = 0
    elif score <= 6:
        index = 3
    elif score <= 8:
        index = 6
    else:
        index = 9
    return lessons[min(index, len(lessons) - 1)]
