"""Turn compact authored specs into validated TutorPack exercises.

Specs are tuples so the per-lesson content modules stay readable. Every
exercise carries ``requires`` (teach-before-practice) and ``practice_format``
for the mobile sequence checks.
"""
from copy import deepcopy

_KIND_TITLES = {
    "meaning": "معنی جمله",
    "word": "واژه در جمله",
    "choice": "جای خالی",
    "blank2": "جای خالی",
    "build": "مرتب کردن جمله",
    "build2": "مرتب کردن جمله",
    "fix2": "اصلاح خطا",
    "swap2": "تبدیل جمله",
    "word2": "انتخاب واژه",
    "recall": "نوشتن از حفظ",
    "extra-build": "مرتب کردن جمله",
    "recall-30d": "مرتب کردن جمله",
    "listen": "شنیدن",
}


def _base(key, kind, skill, goal_code, prompt, note, *, practice_format, requires, order,
          stage="learn", grammar_tags=(), display_answer="", accepted=None):
    policy = {
        "answer_kind": "option",
        "display_answer": display_answer,
        "correct_note_fa": note,
        "wrong_note_fa": note,
    }
    item = {
        "key": key,
        "kind": kind,
        "skill": skill,
        "order": order,
        "prompt": {"title_fa": _KIND_TITLES.get(key.rsplit("-", 1)[-1], "تمرین"), **prompt},
        "instructions_fa": "",
        "policy": policy,
        "hints": [],
        "stage": stage,
        "requires": requires,
        "grammar_tags": list(grammar_tags),
    }
    if accepted is not None:
        policy["answer_kind"] = "text"
        policy["accepted"] = list(accepted)
    return item


def _options_item(key, kind, skill, goal_code, question_fa, options, note, *, practice_format,
                  requires, order, prompt_extra=None, stage="learn", grammar_tags=()):
    correct = options[0]
    display = correct.get("fa") or correct.get("de") or ""
    prompt = {"question_fa": question_fa, "study_goal": goal_code, "practice_format": practice_format}
    prompt.update(prompt_extra or {})
    item = _base(key, kind, skill, goal_code, prompt, note, practice_format=practice_format,
                 requires=requires, order=order, stage=stage, grammar_tags=grammar_tags,
                 display_answer=display)
    item["options"] = [(content, index == 0) for index, content in enumerate(options)]
    return item


def _reorder(key, goal_code, de, fa, note, *, practice_format, requires, order, stage="learn",
             grammar_tags=()):
    tokens = de.split()
    item = _base(key, "reorder", "grammar", goal_code,
                 {"question_fa": fa, "tokens": tokens, "study_goal": goal_code,
                  "practice_format": practice_format},
                 note, practice_format=practice_format, requires=requires, order=order,
                 stage=stage, grammar_tags=grammar_tags, display_answer=de)
    item["policy"].update(answer_kind="token_order", correct_order=list(range(len(tokens))))
    return item


def _typed(key, goal_code, task_fa, template_de, accepted, note, *, order, stage="learn"):
    prompt = {"question_fa": task_fa, "study_goal": goal_code, "practice_format": "recall"}
    if template_de:
        prompt["template_de"] = template_de
    item = _base(key, "cloze_typed", "grammar", goal_code, prompt, note,
                 practice_format="recall", requires={"goals": [goal_code]}, order=order,
                 stage=stage, display_answer=accepted[0], accepted=accepted)
    item["policy"]["correct_note_fa"] = note
    item["policy"]["wrong_note_fa"] = note
    return item


def _fa(text):
    return {"fa": text}


def _de(text):
    return {"de": text}


def build_goal_items(lesson_number: int, goal_index: int, goal_code: str, spec: dict,
                     words: list[str]) -> dict:
    """Return ``{"items": {...}, "active": [...], "extras": [...]}`` for one goal."""
    grammar = {"goals": [goal_code], "words": []}
    items = {}
    active = []
    order = 1000 + goal_index * 100

    def add(item):
        items[item["key"]] = item
        return item["key"]

    if match := spec.get("match"):
        de, correct_fa, wrong_fa, note = match
        active.append(add(_options_item(
            f"{goal_code}-meaning", "recognition_meaning", "grammar", goal_code,
            "این جمله در این موقعیت چه می‌گوید؟",
            [_fa(correct_fa), *(_fa(text) for text in wrong_fa)], note,
            practice_format="recognition", requires=grammar, order=order + 1,
            prompt_extra={"source_de": de}, grammar_tags=[goal_code],
        )))

    if word := spec.get("word"):
        label, correct_fa, wrong_fa, note = word
        active.append(add(_options_item(
            f"{goal_code}-word", "recognition_meaning", "vocabulary", goal_code,
            "معنی این واژه یا عبارت چیست؟",
            [_fa(correct_fa), *(_fa(text) for text in wrong_fa)], note,
            practice_format="recognition", requires={"goals": [goal_code], "words": [label]},
            order=order + 2, prompt_extra={"source_de": label},
        )))

    if choice := spec.get("choice"):
        template, answer, distractors, note, *rest = choice
        question = rest[0] if rest else "جای خالی را با گزینهٔ درست پر کن."
        active.append(add(_options_item(
            f"{goal_code}-choice", "cloze_choice", "grammar", goal_code, question,
            [_de(answer), *(_de(text) for text in distractors)], note,
            practice_format="cloze", requires=grammar, order=order + 3,
            prompt_extra={"template_de": template}, grammar_tags=[goal_code],
        )))

    if build := spec.get("build"):
        de, fa, note = build
        active.append(add(_reorder(
            f"{goal_code}-build", goal_code, de, fa, note,
            practice_format="construction", requires=grammar, order=order + 4,
            grammar_tags=[goal_code],
        )))

    if blank2 := spec.get("blank2"):
        template, answer, distractors, note, *rest = blank2
        question = rest[0] if rest else "جای خالی را با گزینهٔ درست پر کن."
        active.append(add(_options_item(
            f"{goal_code}-blank2", "cloze_choice", "grammar", goal_code, question,
            [_de(answer), *(_de(text) for text in distractors)], note,
            practice_format="cloze", requires=grammar, order=order + 5,
            prompt_extra={"template_de": template}, grammar_tags=[goal_code],
        )))

    if build2 := spec.get("build2"):
        de, fa, note = build2
        active.append(add(_reorder(
            f"{goal_code}-build2", goal_code, de, fa, note,
            practice_format="construction", requires=grammar, order=order + 6,
            grammar_tags=[goal_code],
        )))

    if fix := spec.get("fix"):
        wrong, correct, wrong_options, note = fix
        active.append(add(_options_item(
            f"{goal_code}-fix2", "cloze_choice", "grammar", goal_code,
            "این جمله غلط است. کدام تصحیح درست است؟",
            [_de(correct), *(_de(text) for text in wrong_options)], note,
            practice_format="cloze", requires=grammar, order=order + 7,
            prompt_extra={"source_de": wrong}, grammar_tags=[goal_code],
        )))

    if swap := spec.get("swap"):
        instruction, source, correct, wrong_options, note = swap
        active.append(add(_options_item(
            f"{goal_code}-swap2", "cloze_choice", "grammar", goal_code, instruction,
            [_de(correct), *(_de(text) for text in wrong_options)], note,
            practice_format="cloze", requires=grammar, order=order + 8,
            prompt_extra={"source_de": source}, grammar_tags=[goal_code],
        )))

    if word2 := spec.get("word2"):
        meaning, label, other_labels, note = word2
        active.append(add(_options_item(
            f"{goal_code}-word2", "cloze_choice", "vocabulary", goal_code,
            f"کدام واژه یا عبارت برای «{meaning}» درست است؟",
            [_de(label), *(_de(text) for text in other_labels)], note,
            practice_format="recognition", requires={"goals": [goal_code], "words": [label]},
            order=order + 9,
        )))

    if recall := spec.get("recall"):
        task, template, accepted, note = recall
        active.append(add(_typed(
            f"{goal_code}-extra-recall", goal_code, task, template, accepted, note, order=order + 10,
        )))
        copy = deepcopy(items[f"{goal_code}-extra-recall"])
        copy["key"] = f"{goal_code}-recall-7d"
        copy["order"] = order + 11
        add(copy)

    extras = [f"{goal_code}-meaning"]
    if extra_build := spec.get("extra_build"):
        de, fa, note = extra_build
        extras.append(add(_reorder(
            f"{goal_code}-extra-build", goal_code, de, fa, note,
            practice_format="construction", requires=grammar, order=order + 12,
            grammar_tags=[goal_code],
        )))
    extras.append(f"{goal_code}-extra-recall")

    if transfer := spec.get("transfer"):
        de, fa, note = transfer
        add(_reorder(
            f"{goal_code}-recall-30d", goal_code, de, fa, note,
            practice_format="construction", requires=grammar, order=order + 13,
            grammar_tags=[goal_code],
        ))

    return {"items": items, "active": [key for key in active if key in items], "extras": extras}


def build_tts_listening(goal_code: str, spec: dict, order: int) -> dict:
    audio_de, question_fa, correct, wrongs, note = spec
    return _options_item(
        f"{goal_code}-listen", "listening_choice", "listening", goal_code, question_fa,
        [_fa(correct), *(_fa(text) for text in wrongs)], note,
        practice_format="comprehension", requires={"goals": [goal_code], "words": []},
        order=order,
        prompt_extra={"audio_de": audio_de, "listen_note_fa": "صدای رایانه‌ای (Web Speech)؛ می‌توانی چند بار گوش کنی."},
    )


def build_review_item(lesson_number: int, index: int, goals: list[str], spec: dict) -> dict:
    """One night-5 mixed assessment item (no new grammar, no hints)."""
    key = f"a1-mobile-{lesson_number:02d}-review-{index}"
    requires = {"goals": list(goals), "words": []}
    kind = spec.get("kind")
    if kind == "order":
        de, fa, note = spec["de"], spec["fa"], spec["note"]
        item = _reorder(key, goals[-1], de, fa, note, practice_format="construction",
                        requires=requires, order=3000 + index, stage="assessment")
        item["prompt"]["practice_format"] = "construction"
        return item
    if kind == "typed":
        task, template, accepted, note = spec["task"], spec.get("template", ""), spec["accepted"], spec["note"]
        item = _typed(key, goals[-1], task, template, accepted, note, order=3000 + index, stage="assessment")
        item["requires"] = requires
        return item
    question = spec["question"]
    options = [spec["answer"], *spec["wrong"]]
    lang = spec.get("lang", "fa")
    content = [_fa(text) if lang == "fa" else _de(text) for text in options]
    item = _options_item(
        key, spec.get("exercise_kind", "cloze_choice"), spec.get("skill", "grammar"), goals[-1],
        question, content, spec["note"], practice_format=spec.get("format", "cloze"),
        requires=requires, order=3000 + index, stage="assessment",
        prompt_extra={k: v for k, v in (("template_de", spec.get("template")), ("source_de", spec.get("source"))) if v},
    )
    return item


def build_reading_pair(lesson_number: int, spec: dict, goals: list[str]) -> list[dict]:
    """Original extra reading: gist + detail question on one text."""
    prefix = f"a1-mobile-{lesson_number:02d}-xtra"
    requires = {"goals": list(goals), "words": []}
    items = []
    for suffix, question, correct, wrongs, note, index in (
        ("gist", spec["gist_question"], spec["gist_answer"], spec["gist_wrong"], spec["gist_note"], 1),
        ("detail", spec["detail_question"], spec["detail_answer"], spec["detail_wrong"], spec["detail_note"], 2),
    ):
        item = _options_item(
            f"{prefix}-{suffix}", "reading_question", "reading", goals[-1], question,
            [_fa(correct), *(_fa(text) for text in wrongs)], note,
            practice_format="comprehension", requires=requires, order=3100 + index,
            prompt_extra={"text_de": spec["text_de"], "text_fa": spec.get("text_fa", ""),
                          "genre": "story", "title_fa": spec["title_fa"]},
        )
        items.append(item)
    return items
