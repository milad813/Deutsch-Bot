"""Starten wir A1 session composition and progress on the shared learning ledger."""

import hashlib
import json
import re
import uuid
from collections import defaultdict
from dataclasses import asdict
from datetime import timedelta
from itertools import islice, zip_longest
from typing import NamedTuple

from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Count, Q
from django.utils import timezone

from apps.content.models import VocabularyEntry
from apps.curriculum.content.level_topics import (
    scene_for,
    topics_for,
    word_examples_for,
)
from apps.curriculum.levels import get_profile
from apps.curriculum.models import ContentStatus, LearningObjective
from apps.exercises.models import (
    AnswerPolicy,
    Exercise,
    ExerciseKind,
    ExerciseRevision,
    RevisionOption,
)
from apps.learning.models import (
    ActivityKind,
    ActivityState,
    LearningSession,
    ResultCategory,
    SessionActivity,
    SessionMode,
    SessionState,
)
from apps.reviews import fsrs_adapter
from apps.reviews.models import (
    ReviewCard,
    ReviewDirection,
    ReviewTargetType,
    grammar_skill,
)
from apps.reviews.services import apply_result

from . import course_progress, sequencing
from .a1_questions import (
    grammar_questions,
    normalize,
    vocabulary_question,
    vocabulary_recap_questions,
    word_picture,
)
from .session_state import NotFoundError

COURSE_SLUG = "starten-wir-a1"
PACK_SIZE = 8
PATH_WORDS = 8
SHORT_PATH_WORDS = 4
QUIZ_SIZE = 12
DAILY_PRIMARY = 10
DAILY_REPAIRS = 2
PRACTICE_REPAIRS = 6
OPEN = (SessionState.ACTIVE, SessionState.PAUSED)
GRADED = (ResultCategory.CORRECT_INDEPENDENT, ResultCategory.INCORRECT)
ANSWERED = (*GRADED, ResultCategory.CORRECT_ASSISTED)


def _level(lesson):
    return (lesson.level if lesson is not None else "") or "A1"


def _scope(level, number):
    return str(number) if level == "A1" else f"{level}:{number}"


def _course_prefix(context):
    level = context.split(":", 1)[0] if ":" in context else "A1"
    return f"{level.lower()}-course"


def _level_from_code(code):
    return (code or "").split("-", 1)[0].upper() or "A1"


class RecallHistory(NamedTuple):
    seen: int = 0
    position: int = 0
    result: str = ""
    recent_misses: int = 0


def entries_for(lesson):
    return list(VocabularyEntry.objects.filter(
        chapter__order=lesson.unit.order, chapter__book__slug=lesson.unit.course.slug, is_active=True,
    ).select_related("chapter", "chapter__book").order_by("order"))


def entry_packs(entries):
    return [entries[start:start + PACK_SIZE] for start in range(0, len(entries), PACK_SIZE)]


def vocabulary_path(lesson, word_count):
    completed = lesson.study["completed"]
    running = lesson.study["running"]
    count = (word_count + PATH_WORDS - 1) // PATH_WORDS
    keys = [f"{lesson.slug}:vocab-path:{index}" for index in range(1, count + 1)]
    covered = 0
    current = count + 1
    for index, key in enumerate(keys, 1):
        size = min(PATH_WORDS, word_count - (index - 1) * PATH_WORDS)
        first = min(SHORT_PATH_WORDS, size)
        first_done = f"{key}a" in completed
        second_done = size == first or f"{key}b" in completed
        done = key in completed or (first_done and second_done)
        covered += size if done else (first if first_done else 0)
        if current > count and not done:
            current = index

    key = keys[current - 1] if current <= count else f"{lesson.slug}:vocab-path:recap"
    part = str(current) if current <= count else "recap"
    short_part = ""
    if current <= count and key not in running:
        short_part = part + ("b" if f"{key}a" in completed else "a")
        if f"{key}a" in running or f"{key}b" in running or f"{key}a" in completed:
            part = short_part
    selected_key = f"{lesson.slug}:vocab-path:{part}"
    max_words = min(PATH_WORDS, max(0, word_count - (current - 1) * PATH_WORDS))
    if part.endswith("b"):
        max_words -= SHORT_PATH_WORDS
    elif part.endswith("a"):
        max_words = min(max_words, SHORT_PATH_WORDS)
    return {
        "covered": covered,
        "total": word_count, "current": current, "steps": count, "running": selected_key in running,
        "part": part, "short_available": bool(short_part and part != short_part and max_words > SHORT_PATH_WORDS),
        "questions": max_words * 6 if current <= count else 0,
        "recapped": current > count and key in completed,
    }


def objective_code(number, topic, level="A1"):
    return f"{level.lower()}-course-{number}-{topic.key}"


def _practice_attempts(user, **filters):
    return SessionActivity.objects.filter(
        session__user=user, session__mode=SessionMode.A1_COURSE, kind=ActivityKind.EXERCISE,
        result__in=ANSWERED, **filters,
    )


def quiz_history(user, lesson):
    rows = _practice_attempts(user, session__lesson=lesson, payload__a1_quiz=True).order_by(
        "presented_at", "pk",
    ).values_list("payload__a1_word", "result")
    history = {}
    for entry_id, result in rows:
        times, _ = history.pop(entry_id, (0, ""))
        history[entry_id] = (times + 1, result)
    return {entry_id: (index, times, result) for index, (entry_id, (times, result)) in enumerate(history.items())}


def progress(user, lessons, *, entries=None):
    lesson_ids = [lesson.pk for lesson in lessons]
    tested = defaultdict(dict)
    for lesson_id, word, result in _practice_attempts(
        user, session__lesson_id__in=lesson_ids, payload__a1_quiz=True,
    ).order_by("presented_at", "pk").values_list("session__lesson_id", "payload__a1_word", "result"):
        tested[lesson_id][word] = result

    completed = defaultdict(set)
    completed_runs = LearningSession.objects.filter(
        user=user, mode=SessionMode.A1_COURSE, state=SessionState.COMPLETED, lesson_id__in=lesson_ids,
    ).annotate(
        questions=Count("activities", filter=Q(activities__kind=ActivityKind.EXERCISE)),
        graded=Count("activities", filter=Q(activities__kind=ActivityKind.EXERCISE, activities__result__in=ANSWERED)),
    ).values_list("lesson_id", "study_key", "questions", "graded")
    for lesson_id, key, questions, graded in completed_runs:
        if questions and questions == graded:
            completed[lesson_id].add(key)

    open_sessions = defaultdict(dict)
    for session in LearningSession.objects.filter(
        user=user, mode=SessionMode.A1_COURSE, state__in=OPEN, lesson_id__in=lesson_ids,
    ):
        open_sessions[session.lesson_id][session.study_key] = session.pk

    word_ids = defaultdict(set)
    book_slugs = {get_profile(_level(lesson)).course_slug for lesson in lessons}
    words = (
        VocabularyEntry.objects.filter(
            chapter__book__slug__in=book_slugs, chapter__order__in=[lesson.unit.order for lesson in lessons], is_active=True,
        ).order_by().values_list("chapter__book__slug", "chapter__order", "pk")
        if entries is None else ((entry.chapter.book.slug, entry.chapter.order, entry.pk) for entry in entries)
    )
    for book_slug, number, entry_id in words:
        word_ids[book_slug, number].add(str(entry_id))

    for lesson in lessons:
        number = lesson.unit.order
        level = _level(lesson)
        topics = topics_for(level).get(number, ())
        lesson_words = word_ids[get_profile(level).course_slug, number]
        tally = {key: result for key, result in tested[lesson.pk].items() if key in lesson_words}
        prefix = f"{lesson.slug}:grammar:"
        lesson.study = {
            "words": len(lesson_words), "tested": len(tally),
            "wrong": sum(result == ResultCategory.INCORRECT for result in tally.values()),
            "independent": sum(result == ResultCategory.CORRECT_INDEPENDENT for result in tally.values()),
            "needs_review": sum(result != ResultCategory.CORRECT_INDEPENDENT for result in tally.values()),
            "topics": len(topics), "grammar_done": sum(prefix + topic.key in completed[lesson.pk] for topic in topics),
            "completed": completed[lesson.pk], "running": open_sessions[lesson.pk],
        }
        # Coverage (what was practised) is no longer achievement. Achievement
        # comes only from the checkpoint evidence resolved by course_progress.
        legacy_coverage_complete = bool(lesson.study["words"] and topics) and (
            lesson.study["tested"] == lesson.study["words"]
            and lesson.study["grammar_done"] == len(topics)
        )
        lesson.study["coverage_complete"] = legacy_coverage_complete
        lesson.study["legacy_coverage_only"] = True
        lesson.study["checkpoint_achieved"] = False
        lesson.study["needs_support"] = bool(lesson.study["tested"] and lesson.study["needs_review"])
        lesson.study["objective_progress"] = None
        lesson.study["policy_version"] = course_progress.POLICY_VERSION
        # Completion requires an authored, demonstrated checkpoint. There is
        # none for legacy content yet, so visiting every screen never claims
        # completion; practice coverage and review needs stay visible.
        lesson.study["done"] = False
    return lessons


def _exercise_id(question, scope):
    content = asdict(question)
    if not question.audio:
        del content["audio"]
    if not question.wrong_option_notes:
        del content["wrong_option_notes"]
    encoded = json.dumps(content, sort_keys=True, ensure_ascii=False).encode()
    digest = hashlib.sha256(encoded).hexdigest()
    return uuid.uuid5(uuid.NAMESPACE_URL, f"{scope}:{question.key}:{digest}")


def _published_revisions(exercise_ids):
    rows = ExerciseRevision.objects.filter(
        exercise_id__in=exercise_ids, is_published=True,
    ).order_by("exercise_id", "-revision_number").distinct("exercise_id")
    return {row.exercise_id: row for row in rows}


def _publish_missing(questions, missing):
    """Serialize first publication and insert each table's rows together."""
    Exercise.objects.bulk_create([
        Exercise(
            pk=pk, kind=ExerciseKind.CLOZE_CHOICE, skill=questions[pk][1].skill,
            source=f"{_course_prefix(questions[pk][0])}:{questions[pk][0]}:{questions[pk][1].key}",
            status=ContentStatus.PUBLISHED,
        )
        for pk in sorted(missing)
    ], ignore_conflicts=True)
    list(Exercise.objects.filter(pk__in=missing).order_by("pk").select_for_update(no_key=True).values_list("pk", flat=True))
    published = _published_revisions(missing)
    latest = dict(ExerciseRevision.objects.filter(exercise_id__in=missing - published.keys()).order_by(
        "exercise_id", "-revision_number",
    ).distinct("exercise_id").values_list("exercise_id", "revision_number"))
    policies, revisions, options = [], [], []
    for pk in sorted(missing - published.keys()):
        _, question = questions[pk]
        policy = AnswerPolicy(payload={
            "answer_kind": "option", "display_answer": question.options[0],
            "wrong_note_fa": question.explanation, "correct_note_fa": question.explanation,
        })
        if question.wrong_option_notes:
            policy.payload["wrong_option_notes_fa"] = dict(question.wrong_option_notes)
        revision = ExerciseRevision(
            exercise_id=pk, revision_number=latest.get(pk, 0) + 1, is_published=True, answer_policy=policy,
            prompt={
                "title_fa": "گرامر" if question.skill == "grammar" else "واژگان",
                "question_fa": question.title, "source_de": question.source, "a1_picture": question.picture,
                "a1_picture_alt": question.picture_alt, "a1_audio": question.audio,
            },
        )
        language = "de" if question.answer_de else "fa"
        policies.append(policy)
        revisions.append(revision)
        options.extend(
            RevisionOption(revision=revision, order=index, content={language: label}, is_correct=index == 0)
            for index, label in enumerate(question.options)
        )
        published[pk] = revision
    AnswerPolicy.objects.bulk_create(policies)
    ExerciseRevision.objects.bulk_create(revisions)
    RevisionOption.objects.bulk_create(options)
    return published


def _revisions(questions):
    # Keep the content-derived IDs so saved sessions and previously published
    # questions retain their original revisions.
    ids = {key: _exercise_id(question, key[0]) for key, question in questions.items()}
    by_id = {ids[key]: (key[0], question) for key, question in questions.items()}
    published = _published_revisions(by_id)
    missing = by_id.keys() - published.keys()
    if missing:
        published.update(_publish_missing(by_id, missing))
    return {key: published[pk] for key, pk in ids.items()}


def _word_target(entry, variant):
    if entry.sense_id:
        target_type, target_id = ReviewTargetType.SENSE, entry.sense_id
    elif entry.phrase_id:
        target_type, target_id = ReviewTargetType.PHRASE, entry.phrase_id
    else:
        return {}
    return {
        "type": target_type, "id": str(target_id), "skill": "vocabulary",
        "direction": (
            ReviewDirection.RECOGNITION if variant in {0, 3} or (
                variant == 5 and entry.collocation_de and entry.collocation_fa
            ) else ReviewDirection.PRODUCTION
        ),
    }


def _word_payload(entry, variant, *, quiz=False):
    return {
        "a1_word": str(entry.pk), "a1_quiz": quiz, "a1_target": _word_target(entry, variant),
    }


def _word_row(entry, entries, variant, *, quiz=False):
    return vocabulary_question(entry, entries, variant), _word_payload(entry, variant, quiz=quiz)


def _vocab_plan(entries, candidates):
    rng = sequencing.new_rng()
    by_key = {entry.pk: entry for entry in entries}
    practices = {entry.pk: [rng.randrange(3)] for entry in entries}
    for kind, key, variant in sequencing.order_practice(
        list(by_key), practices, rng=rng, min_gap=2, lead=3,
    ):
        entry = by_key[key]
        if kind == "card":
            yield None, _word_card(entry, candidates)
        else:
            yield _word_row(entry, candidates, variant)


def _word_card(entry, candidates):
    level = entry.chapter.book.level or "A1"
    examples = word_examples_for(level)(entry.chapter.order, entry.german)
    if not examples:
        # Reuse an independent bilingual example only when it contains both
        # the German headword and the same Persian gloss. This excludes
        # homographs with a different meaning (e.g. Bank as a bench).
        gloss = re.split(r"[/؛،]", normalize(entry.meaning_fa), maxsplit=1)[0].strip()
        if len(gloss) >= 3:
            word_pattern = re.compile(rf"(?<!\w){re.escape(entry.german.casefold())}(?!\w)")
            gloss_pattern = re.compile(rf"(?<!\w){re.escape(gloss)}(?!\w)")
            contexts = [(row.example_de, row.example_fa) for row in candidates if row.pk != entry.pk]
            contexts.extend(pair for topic in topics_for(level)[entry.chapter.order] for pair in topic.examples)
            examples = list(islice((
                (de, fa) for de, fa in contexts
                if normalize(de) != normalize(entry.example_de)
                and word_pattern.search(de.casefold()) and gloss_pattern.search(normalize(fa))
            ), 1))
    return {
        "a1_vocab_card": True, "title_fa": entry.meaning_fa, "title_en": entry.meaning_en,
        "title_de": entry.spoken_german,
        "picture": word_picture(entry),
        "lexeme_id": entry.lexeme_id, "phrase_id": entry.phrase_id if not entry.lexeme_id else None,
        "example_de": entry.example_de, "example_fa": entry.example_fa, "example_en": entry.example_en,
        "more_examples": [
            {"de": de, "fa": fa} for de, fa in examples if normalize(de) != normalize(entry.example_de)
        ],
        "plural": entry.plural, "verb_forms": entry.verb_forms,
        "collocation_de": entry.collocation_de, "collocation_fa": entry.collocation_fa,
        "collocation_en": entry.collocation_en,
    }


def _vocab_practice(entry, candidates, variant, *, origin=None, bank=None):
    payload = _word_payload(entry, variant)
    if origin:
        payload.update(a1_origin=origin, a1_review=True)
    repair_variant = (3, 2, 4, 0, 5, 1)[variant]
    if bank is None:
        bank = tuple(vocabulary_question(entry, candidates, index) for index in range(6))
    question, repair = bank[variant], bank[repair_variant]

    def same(left, right):
        return (left.title, left.source, left.options) == (right.title, right.source, right.options)

    if same(question, repair):
        repair = None
    # Keep alternates so a deferred retry never repeats the revision that just
    # closed the plan (the reported back-to-back duplicate).
    payload["_a1_repair_alternatives"] = [
        item for index, item in enumerate(bank)
        if index not in {variant, repair_variant} and not same(question, item)
        and (repair is None or not same(repair, item))
    ][:3]
    return question, payload, None, repair, str(entry.chapter.order)


def _vocabulary_path_plan(user, lesson, entries, part):
    number = lesson.unit.order
    level = _level(lesson)
    if part == "recap":
        history = _recent_answers(user)
        yield from _carryover(user, number, seed=len(entries), words=5, grammar=3, history=history, level=level)
        for index, entry in enumerate(sorted(entries, key=lambda word: _recall_rank(history, str(word.pk)))[:16]):
            yield _vocab_practice(entry, entries, (index + 2) % 6)
        yield from ((question, {}) for question in vocabulary_recap_questions(number, level))
        return

    half = part[-1] if part[-1] in "ab" else ""
    step = int(part[:-1] if half else part)
    offset = (step - 1) * PATH_WORDS + (SHORT_PATH_WORDS if half == "b" else 0)
    words = entries[offset:offset + (SHORT_PATH_WORDS if half else PATH_WORDS)]
    earlier = entries[:offset]
    # First recover older material without clues. New words are then
    # introduced in a constrained random order so repeats stay spaced and the
    # next target is not predictable.
    history = _recent_answers(user) if earlier or number > 1 else {}
    yield from _carryover(user, number, seed=step, words=4, grammar=2, history=history, level=level)
    if earlier:
        for index, entry in enumerate(sorted(earlier, key=lambda word: _recall_rank(history, str(word.pk)))[:3]):
            yield _vocab_practice(entry, entries, (step + index) % 6, origin=number)
    if step == 1 and not offset:
        title, lines = scene_for(level)(number)
        yield None, {
            "title_fa": title,
            "body_fa": "جمله‌ها را بخوان یا گوش کن. کلمه‌های این موقعیت را در گام‌های بعد تمرین می‌کنی.",
            "examples": [{"de": de, "fa": fa} for _, de, fa in lines[:4]],
        }

    banks = {entry.pk: tuple(vocabulary_question(entry, entries, v) for v in range(6)) for entry in words}

    def practice(entry, variant):
        if entry.pk in banks:
            return _vocab_practice(entry, entries, variant, bank=banks[entry.pk])
        return _vocab_practice(entry, entries, variant, origin=entry.chapter.order)

    rng = sequencing.new_rng()
    variant_orders = {}
    for entry in words:
        rest = list(range(1, 6))
        rng.shuffle(rest)
        variant_orders[entry.pk] = [0, *rest]
    by_key = {entry.pk: entry for entry in words}
    filler_items = []
    if len(words) < 3 and earlier:
        fillers = sorted(earlier, key=lambda word: _recall_rank(history, str(word.pk)))[:4]
        for index, entry in enumerate(fillers):
            by_key[entry.pk] = entry
            filler_items.append((entry.pk, (step + index) % 6))
    for kind, key, variant in sequencing.order_practice(
        [entry.pk for entry in words], variant_orders, rng=rng, min_gap=2,
        fillers=filler_items, lead=len(words) if len(words) <= 3 else 2,
    ):
        entry = by_key[key]
        if kind == "card":
            yield None, _word_card(entry, entries)
        else:
            yield practice(entry, variant)


def _quiz_plan(user, lesson, entries):
    history = quiz_history(user, lesson)

    def rank(entry):
        if str(entry.pk) not in history:
            return 0, entry.order
        recency, _, result = history[str(entry.pk)]
        return (1 if result == ResultCategory.INCORRECT else 2), recency

    rng = sequencing.new_rng()
    tiers = defaultdict(list)
    for entry in sorted(entries, key=rank):
        tiers[rank(entry)[0]].append(entry)
    ordered = []
    for tier in sorted(tiers):
        rows = tiers[tier]
        ordered.extend(rng.sample(rows, len(rows)))

    for entry in ordered[:QUIZ_SIZE]:
        yield _word_row(entry, entries, rng.randrange(6), quiz=True)


def _grammar_target(number, topic, level="A1"):
    objective, _ = LearningObjective.objects.get_or_create(
        code=objective_code(number, topic, level), defaults={"description_fa": topic.title},
    )
    return {
        "type": ReviewTargetType.OBJECTIVE, "id": str(objective.id),
        "skill": grammar_skill(level), "direction": ReviewDirection.PRODUCTION,
    }


def _grammar_practice(question, repair, number, target, *, carryover=False):
    payload = {"a1_target": target}
    if carryover:
        payload.update(a1_origin=number, a1_review=True)
    return question, payload, None, repair, str(number)


def _grammar_plan(user, lesson, topic, extra):
    number = lesson.unit.order
    level = _level(lesson)
    target = _grammar_target(number, topic, level)
    questions = grammar_questions(topic, extra=extra)
    repairs = grammar_questions(topic, extra=not extra)

    def practice(index, question):
        repair = repairs[(index + 5) % len(repairs)]
        if question.wrong_option_notes and not extra and len(topic.drills) > 1:
            next_drill = (int(question.key.rsplit("-", 1)[-1]) + 1) % len(topic.drills)
            repair = repairs[len(topic.examples) + next_drill]
        return _grammar_practice(question, repair, number, target)

    if extra:
        yield from _carryover(user, number, seed=sum(map(ord, topic.key)) + 1, words=2, grammar=3, level=level)
        shuffled = sequencing.new_rng().sample(questions, len(questions))
        yield from (practice(index, question) for index, question in enumerate(shuffled))
        return
    cards = list(topic.cards())
    rng = sequencing.new_rng()
    for index, card in enumerate(cards):
        yield None, card
        left = len(questions) * index // len(cards)
        right = len(questions) * (index + 1) // len(cards)
        group = questions[left:right]
        # Separate a sentence's interpretation, fill and correction tasks.
        shuffled = rng.sample(group, len(group))
        shuffled = sequencing.dedupe_adjacent(shuffled, lambda item: item.key.rsplit("-", 1)[-1])
        yield from (practice(left + i, question) for i, question in enumerate(shuffled))
    yield from _carryover(user, number, seed=sum(map(ord, topic.key)), words=2, grammar=3, level=level)


def _recent_answers(user):
    history = {}
    cutoff = timezone.now() - timedelta(days=14)
    rows = _practice_attempts(user, presented_at__isnull=False).order_by("presented_at", "pk").values_list(
        "payload__a1_word", "payload__a1_target__id", "result", "presented_at",
    )
    for position, (word, objective, result, presented) in enumerate(rows.iterator(), start=1):
        if word or objective:
            key = word or objective
            previous = history.get(key, RecallHistory())
            miss = result == ResultCategory.INCORRECT and presented >= cutoff
            history[key] = RecallHistory(previous.seen + 1, position, result, previous.recent_misses + miss)
    return history


def _recall_rank(history, key):
    evidence = history.get(key, RecallHistory())
    return (-evidence.recent_misses, evidence.result != ResultCategory.INCORRECT,
            not evidence.seen, evidence.position)


def _carryover(user, number, *, seed, words, grammar, history=None, level="A1"):
    if number == 1:
        return
    if history is None:
        history = _recent_answers(user)
    chapters = list(range(1, number - 1))
    offset = seed % len(chapters) if chapters else 0
    # Start with the immediately preceding lesson, then rotate across older
    # chapters. Within a chapter, the learner's latest misses come first.
    order = [number - 1, *chapters[offset:], *chapters[:offset]]
    pools = defaultdict(list)
    for word in VocabularyEntry.objects.filter(
        chapter__book__slug=get_profile(level).course_slug, chapter__order__in=order, is_active=True,
    ).select_related("chapter", "chapter__book"):
        pools[word.chapter.order].append(word)
    codes = {objective_code(chapter, topic, level) for chapter in order for topic in topics_for(level)[chapter]}
    objectives = dict(LearningObjective.objects.filter(code__in=codes).values_list("code", "pk"))
    word_groups = []
    grammar_groups = []
    for chapter in order:
        pool = pools[chapter]
        rotated = pool[seed % len(pool):] + pool[:seed % len(pool)] if pool else []
        word_groups.append(sorted(rotated, key=lambda word: _recall_rank(history, str(word.pk))))
        topics = topics_for(level)[chapter]
        rotated_topics = topics[seed % len(topics):] + topics[:seed % len(topics)]
        grammar_groups.append(sorted(
            ((chapter, topic) for topic in rotated_topics),
            key=lambda row: _recall_rank(history, str(objectives.get(objective_code(*row)))),
        ))

    word_items = (word for group in zip_longest(*word_groups) for word in group if word is not None)
    grammar_items = (topic for group in zip_longest(*grammar_groups) for topic in group if topic is not None)
    for index, (word, former) in enumerate(zip_longest(islice(word_items, words), islice(grammar_items, grammar))):
        if word is not None:
            chapter = word.chapter.order
            seen = history.get(str(word.pk), RecallHistory()).seen
            yield _vocab_practice(word, pools[chapter], (seed + index + seen) % 6, origin=chapter)
        if former is not None:
            chapter, topic = former
            target = _grammar_target(chapter, topic, level)
            seen = history.get(target["id"], RecallHistory()).seen
            bank = grammar_questions(topic, extra=True)
            index_in_bank = (seed + index + seen) % len(bank)
            yield _grammar_practice(
                bank[index_in_bank], bank[(index_in_bank + 5) % len(bank)], chapter, target, carryover=True,
            )


def _target_key(target):
    return (target.get("type"), str(target.get("id")), target.get("direction"), target.get("skill"))


def _card_key(card):
    return card.target_type, str(card.target_id), card.direction, card.skill


def _review_inputs(user):
    known = {}
    for data in _practice_attempts(user, session__lesson__isnull=False).order_by("presented_at").values_list(
        "session__lesson__unit__order", "payload__a1_target", "payload__a1_word", "payload__a1_origin",
        "session__lesson__level",
    ):
        number, target, entry_id, origin, level = data
        if target:
            known[_target_key(target)] = (origin or number, entry_id, level or "A1")
    cards = list(ReviewCard.objects.filter(
        user=user, state__in=["new", "learning", "review"],
        target_id__in={key[1] for key in known},
    ).annotate(
        recent_misses=Count("events", filter=Q(
            events__result=ResultCategory.INCORRECT, events__reviewed_at__gte=timezone.now() - timedelta(days=30),
        )),
        plays=Count("events"),
    ).order_by("due_at"))
    return [(card, known[_card_key(card)]) for card in cards if _card_key(card) in known]


def review_status(user):
    now = timezone.now()
    rows = _review_inputs(user)
    due = len({(card.target_type, card.target_id) for card, _ in rows if card.due_at <= now})
    return {
        "due": due,
        # One capped session per day; the rest rolls forward silently.
        "session_size": min(due, DAILY_PRIMARY),
        "session_minutes": max(3, min(due, DAILY_PRIMARY)),
        "next_due": min((card.due_at for card, _ in rows if card.due_at > now), default=None),
        "running": LearningSession.objects.filter(user=user, study_key="review", mode=SessionMode.A1_COURSE,
                                                  state__in=OPEN).values_list("pk", flat=True).first(),
    }


def _review_plan(user):
    now = timezone.now()
    due = [(card, source) for card, source in _review_inputs(user) if card.due_at <= now]
    due.sort(key=lambda row: (
        row[0].last_result != ResultCategory.INCORRECT, -row[0].recent_misses, row[0].due_at, str(row[0].id),
    ))
    grammar = [row for row in due if row[0].target_type == ReviewTargetType.OBJECTIVE]
    words = [row for row in due if row[0].target_type != ReviewTargetType.OBJECTIVE]
    order = (pair for round_rows in zip_longest(grammar, words) for pair in round_rows if pair)
    pools = {}
    objectives = LearningObjective.objects.in_bulk([card.target_id for card, _ in grammar])
    seen_targets = set()
    for card, (number, entry_id, level) in order:
        target = (card.target_type, card.target_id)
        if target in seen_targets:
            continue
        if entry_id:
            if (level, number) not in pools:
                pools[(level, number)] = list(VocabularyEntry.objects.filter(
                    chapter__order=number, chapter__book__slug=get_profile(level).course_slug, is_active=True,
                ).select_related("chapter", "chapter__book"))
            entries = pools[(level, number)]
            entry = next((row for row in entries if str(row.pk) == entry_id), None)
            if entry is None:
                continue
            first = (0, 3, 5) if card.direction == ReviewDirection.RECOGNITION else (1, 2, 4)
            variant = card.plays % len(first)
            question = vocabulary_question(entry, entries, first[variant])
            repair = vocabulary_question(entry, entries, first[(variant + 1) % len(first)])
        else:
            objective = objectives.get(card.target_id)
            level = _level_from_code(objective.code) if objective else "A1"
            topic = next((item for item in topics_for(level)[number] if objective and objective_code(number, item, level) == objective.code), None)
            if topic is None:
                continue
            bank = grammar_questions(topic, extra=True)
            index = card.plays % len(bank)
            question = bank[index]
            repair = bank[(index + 4) % len(bank)]
        if (question.title, question.source, question.options) == (repair.title, repair.source, repair.options):
            repair = None
        seen_targets.add(target)
        yield question, {"a1_review": True}, card, repair, _scope(level, number)


@transaction.atomic
def start(user, *, lesson=None, action, part=""):
    from .services import prepare_activity

    # Start and resume serialize per learner, including a double tap on a new key.
    get_user_model().objects.select_for_update(no_key=True).get(pk=user.pk)
    entries = None
    route = None
    if lesson and action == "vocab-path":
        if part not in {"continue", "short"}:
            raise NotFoundError("مسیر واژگان پیدا نشد.")
        entries = entries_for(lesson)
        if not entries:
            return None
        progress(user, [lesson], entries=entries)
        route = vocabulary_path(lesson, len(entries))
        part = route["part"] + "a" if part == "short" and route["short_available"] else route["part"]
    key = f"{lesson.slug}:{action}:{part}" if lesson else "review"
    existing = LearningSession.objects.filter(
        user=user, mode=SessionMode.A1_COURSE, study_key=key, state__in=OPEN,
    ).select_for_update().first()
    if existing:
        if existing.state == SessionState.PAUSED:
            from .services import resume

            resume(user=user, session_id=existing.id)
        return existing

    topic = None
    if lesson and action in {"grammar", "grammar-extra"}:
        level = _level(lesson)
        topic = next((item for item in topics_for(level).get(lesson.unit.order, ()) if item.key == part), None)
        if topic is None:
            raise NotFoundError("موضوع گرامر پیدا نشد.")
        items = _grammar_plan(user, lesson, topic, extra=action == "grammar-extra")
        title = topic.title
    elif lesson and action == "vocab-quiz" and not part:
        items = _quiz_plan(user, lesson, entries_for(lesson))
        title = "آزمون واژگان"
    elif lesson and action == "vocab-repair" and part == "review":
        entries = entries_for(lesson)
        history = quiz_history(user, lesson)
        needs_review = (
            entry for entry in entries
            if str(entry.pk) in history and history[str(entry.pk)][-1] != ResultCategory.CORRECT_INDEPENDENT
        )
        rng = sequencing.new_rng()
        items = (_word_row(entry, entries, rng.randrange(6), quiz=True) for entry in islice(needs_review, QUIZ_SIZE))
        title = "تمرین واژه‌های نیازمند مرور"
    elif route:
        items = _vocabulary_path_plan(user, lesson, entries, part)
        title = "جمع‌بندی واژگان" if part == "recap" else "مسیر یادگیری واژگان"
    elif lesson and action == "vocab" and part.isascii() and part.isdecimal() and len(part) <= 3:
        entries = entries_for(lesson)
        packs = entry_packs(entries)
        index = int(part)
        if str(index) != part or not 1 <= index <= len(packs):
            raise NotFoundError("بستهٔ واژگان پیدا نشد.")
        items = _vocab_plan(packs[index - 1], entries)
        title = "یادگیری واژگان"
    elif lesson is None and action == "review":
        items = list(islice(_review_plan(user), DAILY_PRIMARY))
        title = "مرور امروز"
    else:
        raise NotFoundError("بخش آموزشی پیدا نشد.")

    scope = _scope(_level(lesson), lesson.unit.order) if lesson else ""
    plan = [(*item, None, None, scope) if len(item) == 2 else item for item in items]
    if not plan:
        return None

    questions = {
        (context, item.key): item
        for question, payload, _, repair, context in plan
        for item in (question, repair, *payload.get("_a1_repair_alternatives", ()))
        if item is not None
    }
    revisions = _revisions(questions)
    now = timezone.now()
    session = LearningSession.objects.create(
        user=user, lesson=lesson, mode=SessionMode.A1_COURSE, study_key=key, study_title=title,
        state=SessionState.ACTIVE, started_at=now, last_active_at=now, time_budget_minutes=len(plan),
    )
    activities = []
    for order, (question, payload, card, repair, context) in enumerate(plan, start=1):
        revision = revisions[(context, question.key)] if question else None
        payload = {**payload, "minutes": payload.get("minutes", 1), "a1_choice": bool(question)}
        alternatives = payload.pop("_a1_repair_alternatives", ())
        if alternatives:
            payload["a1_repair_alternatives"] = [
                str(revisions[(context, item.key)].pk) for item in alternatives
            ]
        if repair:
            payload["a1_repair_revision"] = str(revisions[(context, repair.key)].pk)
        kind = ActivityKind.EXERCISE if revision else (
            ActivityKind.VOCAB_INTRO if payload.get("a1_vocab_card") else ActivityKind.TEACH_CARD
        )
        activities.append(SessionActivity(
            session=session, order=order, card=card, revision=revision,
            exercise_id=revision.exercise_id if revision else None,
            lexeme_id=payload.pop("lexeme_id", None), phrase_id=payload.pop("phrase_id", None),
            kind=kind, payload=payload,
        ))
    activities.append(SessionActivity(session=session, order=len(activities) + 1, kind=ActivityKind.SUMMARY))
    SessionActivity.objects.bulk_create(activities)
    session.current_activity = activities[0]
    session.save(update_fields=["current_activity"])
    prepare_activity(user=user, session_id=session.pk, activity=activities[0])
    return session


def record_practice_result(session, activity, result, *, attempt, now):
    target = activity.payload.get("a1_target")
    if not target or result not in GRADED:
        return
    previous = session.activities.filter(
        order__lt=activity.order, payload__a1_target=target, result__in=GRADED,
    )
    if previous.exists() and (result != ResultCategory.INCORRECT or previous.filter(result=result).exists()):
        return
    card, _ = ReviewCard.objects.select_for_update().get_or_create(
        user_id=session.user_id, target_type=target["type"], target_id=target["id"],
        direction=target["direction"], skill=target["skill"],
        defaults={"due_at": fsrs_adapter.new_card_due(now=now)},
    )
    if card.state != "suspended":
        apply_result(card, result, attempt=attempt, now=now)


def repair_details(activity):
    revision_id = activity.payload.get("a1_repair_revision")
    if not revision_id:
        return None
    candidates = [str(revision_id), *[
        str(item) for item in activity.payload.get("a1_repair_alternatives", ())
    ]]
    return {
        "target": activity.payload.get("a1_word") or str(activity.exercise_id),
        "candidates": list(dict.fromkeys(candidates)),
    }


def append_review_repair(session, activity):
    repair = repair_details(activity)
    limit = DAILY_REPAIRS if session.study_key == "review" else PRACTICE_REPAIRS
    if not repair or session.activities.filter(payload__a1_retry=True).count() >= limit:
        return
    target = repair["target"]
    if session.activities.filter(payload__a1_retry_target=target).exists():
        return
    summary = session.activities.get(kind=ActivityKind.SUMMARY)
    recent_ids = {
        str(row.revision_id) for row in session.activities.filter(
            kind=ActivityKind.EXERCISE, order__lt=summary.order,
        ).order_by("-order")[:2] if row.revision_id
    }
    chosen = next((item for item in repair["candidates"] if item not in recent_ids), None)
    if chosen is None:
        return
    revision = ExerciseRevision.objects.get(pk=chosen)
    order = summary.order
    summary.order += 1
    summary.save(update_fields=["order"])
    SessionActivity.objects.create(
        session=session, order=order, kind=ActivityKind.EXERCISE,
        exercise_id=revision.exercise_id, revision=revision, payload={
            "a1_choice": True, "a1_retry": True, "a1_retry_target": target,
            "a1_origin": activity.payload.get("a1_origin"),
        },
    )
