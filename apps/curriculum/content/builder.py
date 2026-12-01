"""Data-driven lesson builder (spec 7/8/9).

A lesson is authored as a versioned dict (see ``content/a1/*`` for the A1
map). ``build_lesson`` writes the whole chain — course/unit/lesson →
objectives → vocabulary (lexeme+sense+wordforms+example or phrase) → dialog
passage → exercises with policies/options/hints — idempotently: a second run
creates nothing new. Content is published only when the author says so; the
exercise/source keys are stable across runs so sessions snapshot at start
time remain valid (spec 9.2).
"""
from dataclasses import dataclass

from django.db import transaction

from apps.content.models import (
    Article,
    Example,
    Lexeme,
    PartOfSpeech,
    Phrase,
    ReadingPassage,
    Sense,
    WordForm,
)
from apps.curriculum.models import (
    ContentStatus,
    Course,
    LearningObjective,
    Lesson,
    LessonObjective,
    Prerequisite,
    Unit,
)
from apps.exercises.models import (
    AnswerPolicy,
    Exercise,
    ExerciseKind,
    ExerciseRevision,
    Hint,
    LessonExercise,
    RevisionOption,
    Skill,
)


@dataclass
class BuildResult:
    lesson: Lesson
    created: bool
    created_exercises: int
    revisions_created: int = 0


def _revision_matches(revision: ExerciseRevision, ex: dict) -> bool:
    """True when the published revision already equals the authored spec."""
    if revision.prompt != ex["prompt"]:
        return False
    if revision.instructions_fa != ex.get("instructions_fa", ""):
        return False
    if revision.answer_policy.payload != ex["policy"]:
        return False
    options = [(option.content, option.is_correct) for option in revision.options.order_by("order")]
    if options != [(content, is_correct) for content, is_correct in (ex.get("options") or [])]:
        return False
    return [hint.text_fa for hint in revision.hints.order_by("order")] == list(ex.get("hints") or [])


def _published(**kwargs):
    kwargs.setdefault("status", ContentStatus.PUBLISHED)
    return kwargs


@transaction.atomic
def build_lesson(spec: dict, *, course_slug="a1-foundation", source_prefix="seed:a1:v1", level="A1") -> BuildResult:
    report_created = False

    # --- curriculum container -------------------------------------------
    course, _ = Course.objects.update_or_create(
        slug=course_slug,
        defaults=_published(
            title_fa=spec.get("course_title_fa", "آلمانی A1 — مسیر پایه"),
            title_de=spec.get("course_title_de", "Deutsch A1 – Grundkurs"),
            level=level,
            description_fa=spec.get(
                "course_description_fa",
                "مسیر پایهٔ سطح A1: معرفی، اعداد، خانواده، زمان و قرار و موضوعات روزمره.",
            ),
        ),
    )
    unit, _ = Unit.objects.get_or_create(
        course=course,
        order=spec.get("unit_order", 1),
        defaults={"title_fa": spec["unit_title_fa"], "title_de": spec.get("unit_title_de", "")},
    )
    lesson, lesson_created = Lesson.objects.update_or_create(
        slug=spec["slug"],
        defaults=_published(
            unit=unit,
            title_fa=spec["title_fa"],
            title_de=spec.get("title_de", ""),
            level=level,
            topic=spec["topic"],
            estimated_minutes=spec.get("minutes", 15),
            source=f"{source_prefix}:{spec['slug']}",
            summary_fa=spec["summary_fa"],
        ),
    )
    report_created = lesson_created

    used_orders = set(lesson.lesson_objectives.values_list("order", flat=True))
    next_order = (max(used_orders) if used_orders else 0) + 1
    for code, desc in spec["objectives"]:
        objective, _ = LearningObjective.objects.get_or_create(code=code, defaults={"description_fa": desc})
        if lesson.lesson_objectives.filter(objective=objective).exists():
            continue
        while next_order in used_orders:
            next_order += 1
        LessonObjective.objects.create(lesson=lesson, objective=objective, order=next_order)
        used_orders.add(next_order)
        next_order += 1

    for required_slug, kind in spec.get("prerequisites", []):
        required = Lesson.objects.filter(slug=required_slug).first()
        if required is not None:
            Prerequisite.objects.get_or_create(lesson=lesson, required=required, defaults={"kind": kind})

    # --- vocabulary -------------------------------------------------------
    vocab_rows = []
    for order, entry in enumerate(spec["vocab"], start=1):
        if entry["kind"] == "phrase":
            phrase, _ = Phrase.objects.update_or_create(
                surface=entry["surface"],
                defaults=_published(
                    meaning_fa=entry["meaning_fa"], level=level, source=source_prefix,
                    note_fa=entry.get("note_fa", ""),
                ),
            )
            vocab_rows.append(("phrase", phrase, entry))
            continue
        pos = {
            "noun": PartOfSpeech.NOUN,
            "verb": PartOfSpeech.VERB,
            "verb_phrase": PartOfSpeech.VERB_PHRASE,
        }[entry["pos"]]
        lexeme, _ = Lexeme.objects.update_or_create(
            base_form=entry["base_form"], part_of_speech=pos,
            defaults=_published(
                article=entry.get("article") or "",
                plural_form=entry.get("plural", ""),
                level=level,
                source=source_prefix,
            ),
        )
        if entry["pos"] == "noun" and not lexeme.article:
            raise ValueError(f"noun without article: {entry['base_form']}")
        for form in entry.get("forms", []):
            # tuple (surface, features) or dict {"surface", ...gram features}
            if isinstance(form, dict):
                surface = form["surface"]
                features = {k: v for k, v in form.items() if k != "surface"}
            else:
                surface, features = form
            WordForm.objects.get_or_create(
                lexeme=lexeme, surface=surface,
                defaults={"features": {"schema_version": 1, "gram": features}},
            )
        senses = Sense.objects.filter(lexeme=lexeme, meaning_fa=entry["meaning_fa"])
        # The bank and a course may carry separate cards for the same translation.
        sense = senses.order_by("created_at", "pk").first()
        if sense is None:
            sense = senses.create(
                lexeme=lexeme, meaning_fa=entry["meaning_fa"], status=ContentStatus.PUBLISHED,
                register=entry.get("register", "neutral"), topic=entry.get("topic", spec["topic"]),
                contextual_note_fa=entry.get("note_fa", ""),
            )
        if entry.get("example_de"):
            # Example carries no content status — publication lives on sense/lexeme
            examples = Example.objects.filter(sense=sense, text_de=entry["example_de"])
            if not examples.exists():
                Example.objects.create(
                    sense=sense, text_de=entry["example_de"], text_fa=entry.get("example_fa", ""),
                    is_canonical=True, source=source_prefix,
                )
        vocab_rows.append(("lexeme", lexeme, entry))

    from apps.content.models import LessonVocabulary

    for order, (kind, item, entry) in enumerate(vocab_rows, start=1):
        role = entry.get("role") or LessonVocabulary.ROLE_TARGET
        night_number = entry.get("night_number") or entry.get("night")
        defaults = {"role": role, "night_number": night_number}
        if kind == "phrase":
            defaults.update({"phrase": item, "lexeme": None})
        else:
            defaults.update({"lexeme": item, "phrase": None})
        link, created = LessonVocabulary.objects.get_or_create(
            lesson=lesson, order=order, defaults=defaults
        )
        link.role = role
        link.night_number = night_number
        if kind == "phrase":
            link.phrase, link.lexeme = item, None
        else:
            link.lexeme, link.phrase = item, None
        link.save(update_fields=["role", "night_number", "lexeme", "phrase"])

    # --- dialog -------------------------------------------------------------
    dialog = spec.get("dialog")
    if dialog:
        ReadingPassage.objects.update_or_create(
            lesson=lesson, title_fa=dialog["title_fa"],
            defaults=_published(lines=dialog["lines"], source=source_prefix, translation_fa=dialog.get("translation_fa", "")),
        )

    # --- exercises ----------------------------------------------------------
    created_exercises = 0
    revisions_created = 0
    for ex in spec["exercises"]:
        exercise, ex_created = Exercise.objects.get_or_create(
            kind=ex["kind"], skill=ex["skill"], source=f"{source_prefix}:{ex['key']}",
            defaults=_published(),
        )
        published = exercise.published_revision
        if published is not None and _revision_matches(published, ex):
            LessonExercise.objects.get_or_create(
                lesson=lesson, exercise=exercise,
                defaults={"order": ex.get("order", 0), "stage": ex.get("stage", LessonExercise.Stage.LEARN)},
            )
            continue
        revision_number = exercise.revisions.count() + 1
        policy = AnswerPolicy.objects.create(schema_version=1, version=1, payload=ex["policy"])
        revision = ExerciseRevision.objects.create(
            exercise=exercise, revision_number=revision_number, prompt=ex["prompt"],
            instructions_fa=ex.get("instructions_fa", ""), answer_policy=policy, is_published=True,
        )
        for idx, (content, is_correct) in enumerate(ex.get("options") or []):
            RevisionOption.objects.create(revision=revision, order=idx, content=content, is_correct=is_correct)
        for idx, text in enumerate(ex.get("hints") or []):
            Hint.objects.create(revision=revision, order=idx, text_fa=text)
        LessonExercise.objects.get_or_create(
            lesson=lesson, exercise=exercise,
            defaults={"order": ex.get("order", 0), "stage": ex.get("stage", LessonExercise.Stage.LEARN)},
        )
        if ex_created:
            created_exercises += 1
        else:
            revisions_created += 1

    return BuildResult(
        lesson=lesson,
        created=report_created,
        created_exercises=created_exercises,
        revisions_created=revisions_created,
    )


def build_curriculum(specs: list[dict], *, course_slug="a1-foundation", source_prefix="seed:a1:v1", level="A1") -> dict:
    """Build lessons in order; each lesson softly requires the previous one
    unless its spec declares prerequisites."""
    report = []
    previous_slug = None
    for spec in specs:
        if not spec.get("prerequisites") and previous_slug:
            spec["prerequisites"] = [(previous_slug, Prerequisite.KIND_SOFT)]
        # exercise source keys are per lesson — shared keys (e1, e2, …) must
        # never collide across lessons
        result = build_lesson(spec, course_slug=course_slug, source_prefix=f"{source_prefix}:{spec['slug']}", level=level)
        report.append(
            {
                "slug": spec["slug"],
                "created": result.created,
                "exercises_created": result.created_exercises,
                "revisions_created": result.revisions_created,
            }
        )
        previous_slug = spec["slug"]
    return {"lessons": report}
