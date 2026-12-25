"""Build the four-option questions shared by the A1 study and review flows."""

import re
import unicodedata
from dataclasses import dataclass
from itertools import islice

from apps.curriculum.content.level_topics import recaps_for, word_examples_for
from apps.exercises.models import Skill

_PERSIAN_LETTERS = str.maketrans("يك", "یک")


@dataclass(frozen=True)
class Question:
    key: str
    skill: str
    title: str
    options: tuple[str, ...]
    explanation: str
    source: str = ""
    answer_de: bool = True
    picture: str = ""
    picture_alt: str = ""
    audio: str = ""
    wrong_option_notes: tuple[tuple[str, str], ...] = ()


def _article_feedback(topic, row):
    if topic.key != "mit-dative":
        return ()
    notes = {
        "den": "برای اسم مفرد بعد از mit به den نیاز نداری. آرتیکل مذکر و خنثی در Dativ می‌شود dem.",
        "die": "die در اینجا صورت Nominativ یا Akkusativ است. mit حرف اضافهٔ Dativ است.",
        "das": "das صورت مستقیم اسم خنثی است. بعد از mit شکل Dativ آن، dem، را به کار ببر.",
        "der": "der بعد از mit برای اسم مؤنث درست است. برای اسم مذکر یا خنثی dem بگذار.",
        "dem": "dem بعد از mit برای اسم مذکر یا خنثی است. برای اسم مؤنث der بگذار.",
    }
    return tuple((form, notes[form]) for form in row.forms[1:] if form in notes)


def _grammar_alternatives(examples, *, answer, language, index):
    seen = {normalize(answer)}
    for delta in range(1, len(examples) + 1):
        text = examples[(index + delta) % len(examples)][language]
        key = normalize(text)
        if key not in seen:
            yield text
            seen.add(key)


def grammar_questions(topic, *, extra=False):
    examples = topic.examples
    drills = topic.drills
    questions = []
    if extra:
        for index, (de, fa) in enumerate(examples):
            near = tuple(islice(_grammar_alternatives(examples, answer=de, language=0, index=index), 3))
            questions.append(Question(
                f"{topic.key}-use-{index}", Skill.GRAMMAR, f"کدام جمله این معنی را می‌رساند؟ {fa}",
                (de, *near), f"ترجمهٔ «{de}» می‌شود «{fa}».",
            ))
        for index, row in enumerate(drills):
            options = tuple(row.frame.replace("_", form) for form in row.forms)
            questions.append(Question(
                f"{topic.key}-transfer-{index}", Skill.GRAMMAR, f"جملهٔ مناسب این موقعیت را انتخاب کن. {row.fa}",
                options, f"شکل درست در این جمله «{row.forms[0]}» است. {row.why or topic.steps[index % len(topic.steps)]}",
            ))
        return questions

    for index, row in enumerate(drills):
        de, fa = row.de, row.fa
        near = tuple(islice(_grammar_alternatives(examples, answer=fa, language=1, index=index), 3))
        questions.extend((
            Question(f"{topic.key}-meaning-{index}", Skill.GRAMMAR, "این جمله چه معنایی دارد؟",
                     (fa, *near), f"«{de}» یعنی «{fa}».",
                     source=de, answer_de=False),
            Question(f"{topic.key}-blank-{index}", Skill.GRAMMAR, f"جای خالی را پر کن. {row.fa}",
                     row.forms, f"جملهٔ کامل «{row.de}» است. {row.why or topic.steps[index % len(topic.steps)]}",
                     source=row.frame.replace("_", "___"), wrong_option_notes=_article_feedback(topic, row)),
            Question(f"{topic.key}-fix-{index}", Skill.GRAMMAR, f"جمله را با حفظ معنی اصلاح کن. {row.fa}",
                     tuple(row.frame.replace("_", form) for form in row.forms),
                     f"در این جمله «{row.forms[0]}» درست است. {row.why or topic.steps[index % len(topic.steps)]}",
                     source=row.frame.replace("_", row.forms[1])),
        ))
    return questions


def grammar_question_counts(topic):
    return 3 * len(topic.drills), len(topic.examples) + len(topic.drills)


def normalize(value):
    value = unicodedata.normalize("NFKC", value).translate(_PERSIAN_LETTERS)
    return " ".join(value.replace("\u200c", " ").casefold().split())


def _meanings(value):
    return {normalize(part) for part in re.split(r"[/؛،]", value) if part.strip()}


def _alternatives(entry, entries, *, german):
    field = (lambda row: row.spoken_german) if german else (lambda row: row.meaning_fa)
    seen = {normalize(field(entry))}
    candidates = []
    meanings = _meanings(entry.meaning_fa)
    for row in sorted(entries, key=lambda row: (
        row.word_type != entry.word_type, abs(row.order - entry.order), row.order
    )):
        label = field(row)
        key = normalize(label)
        if not key or key in seen:
            continue
        # Two entries with the same answer meaning would make a bare
        # Persian→German question ambiguous, even when the articles differ.
        if german and _meanings(row.meaning_fa) & meanings:
            continue
        candidates.append(label)
        seen.add(key)
        if len(candidates) == 3:
            return tuple(candidates)
    raise ValueError(f"Not enough unique vocabulary options for {entry.id}")


def _other_contexts(entry, entries):
    seen_de = {normalize(entry.example_de)}
    seen_fa = {normalize(entry.example_fa)}
    for row in sorted(entries, key=lambda row: (abs(row.order - entry.order), row.order)):
        de, fa = normalize(row.example_de), normalize(row.example_fa)
        if row.pk != entry.pk and de and fa and de not in seen_de and fa not in seen_fa:
            yield row
            seen_de.add(de)
            seen_fa.add(fa)


def vocabulary_recap_questions(number, level="A1"):
    source, prompts = recaps_for(level)[number]
    for index, (prompt, options, note) in enumerate(prompts):
        yield Question(
            f"vocab-recap-{number}-{index}", Skill.VOCABULARY, prompt, tuple(options.split("/")),
            note, source=source, answer_de=False,
        )


SCENE_WORDS = {
    1: ("Hallo",), 2: ("Familie",), 3: ("Apfel", "Brot"), 4: ("Büro", "Telefon"),
    5: ("Rad", "Rad fahren"), 6: ("Wohnzimmer", "Couch", "Lampe"),
    7: ("Sonne", "Regen", "Schnee", "Wolke"), 8: ("Straßenbahn",),
    9: ("Espresso", "Nachspeise"), 10: ("Strand", "Meer"), 11: ("Ärztin", "Doktor"),
    12: ("Arbeitsplatz",),
}
WEATHER_FOCUS = {
    "Sonne": ("سمت چپ آسمان را نگاه کن.", "خورشید زرد در سمت چپ"),
    "Wolke": ("بالای مرکز تصویر را نگاه کن.", "ابر تیره بالای مرکز آسمان"),
    "Regen": ("به قطره‌های وسط تصویر نگاه کن.", "قطره‌های باران در وسط تصویر"),
    "Schnee": ("سمت راست و روی پشت‌بام را نگاه کن.", "برف روی پشت‌بام سمت راست"),
}


def word_picture(entry):
    number = entry.chapter.order
    if entry.german not in SCENE_WORDS.get(number, ()):
        return ""
    return "weather" if number == 7 else f"scene-{number:02d}"


def vocabulary_question(entry, entries, variant):
    de, fa = entry.spoken_german, entry.meaning_fa
    key = f"word-{entry.id}-{variant}"
    note = f"«{de}» در این کاربرد یعنی «{fa}». {entry.example_de} — {entry.example_fa}"
    if variant == 0:
        return Question(key, Skill.VOCABULARY, "معنی واژه در این جمله چیست؟",
                        (fa, *_alternatives(entry, entries, german=False)), note,
                        source=f"{de} · {entry.example_de}", answer_de=False)

    picture = word_picture(entry)
    if variant == 2 and picture:
        focus, alt = WEATHER_FOCUS.get(entry.german, (
            f"در تصویر «{fa}» را پیدا کن.", entry.meaning_fa,
        ))
        return Question(key, Skill.VOCABULARY, f"{focus} واژهٔ آلمانی را انتخاب کن.",
                        (de, *_alternatives(entry, entries, german=True)), note,
                        picture=picture, picture_alt=alt)

    if variant == 3 and entry.example_de and entry.example_fa:
        level = entry.chapter.book.level or "A1"
        audio, meaning = next(iter(word_examples_for(level)(entry.chapter.order, entry.german)),
                              (entry.example_de, entry.example_fa))
        near = tuple(islice((row.example_fa for row in _other_contexts(entry, entries)
                             if normalize(row.example_fa) != normalize(meaning)), 3))
        return Question(key, Skill.VOCABULARY, "به جمله گوش کن و معنی کاملش را انتخاب کن.",
                        (meaning, *near), f"«{audio}» یعنی «{meaning}». {note}", audio=audio, answer_de=False)
    if variant == 4:
        if entry.article in {"der", "die", "das"}:
            forms = (entry.article, *(form for form in ("der", "die", "das", "بدون آرتیکل") if form != entry.article))
            return Question(key, Skill.VOCABULARY, "آرتیکل شکل مفرد این اسم در واژه‌نامه چیست؟",
                            forms, f"این اسم را با آرتیکلش بخوان. {note}", source=entry.german)
        if entry.example_de and entry.example_fa:
            near = tuple(row.example_de for row in islice(_other_contexts(entry, entries), 3))
            return Question(key, Skill.VOCABULARY, f"جملهٔ مناسب را انتخاب کن. {entry.example_fa}",
                            (entry.example_de, *near), note)
    if variant == 5 and entry.collocation_de and entry.collocation_fa:
        choices = [entry.collocation_fa]
        for row in entries:
            if row.collocation_fa and normalize(row.collocation_fa) not in {normalize(choice) for choice in choices}:
                choices.append(row.collocation_fa)
                if len(choices) == 4:
                    return Question(key, Skill.VOCABULARY, "معنی این ترکیب رایج را انتخاب کن.", tuple(choices),
                                    f"«{entry.collocation_de}» یعنی «{entry.collocation_fa}». {note}",
                                    source=entry.collocation_de, answer_de=False)
    if variant == 5 and entry.plural and normalize(entry.plural) != normalize(de):
        choices = [entry.plural, de]
        for row in entries:
            if row.plural and normalize(row.plural) not in {normalize(choice) for choice in choices}:
                choices.append(row.plural)
                if len(choices) == 4:
                    return Question(key, Skill.VOCABULARY, "شکل جمع این اسم را انتخاب کن.",
                                    tuple(choices), f"جمع «{de}» می‌شود «{entry.plural}».", source=de)

    cloze = re.sub(rf"(?<!\w){re.escape(de)}(?!\w)", "___", entry.example_de, count=1, flags=re.I)
    if variant == 2 and "___" in cloze:
        return Question(key, Skill.VOCABULARY, f"جای خالی را پر کن. {entry.example_fa}",
                        (de, *_alternatives(entry, entries, german=True)), note, source=cloze)
    if variant == 2:
        return Question(key, Skill.VOCABULARY, f"صورت واژه‌نامه‌ایِ واژه‌ای را پیدا کن که در این جمله یعنی «{fa}».",
                        (de, *_alternatives(entry, entries, german=True)), note, source=entry.example_de)
    if variant == 5:
        return Question(key, Skill.VOCABULARY, "به تلفظ گوش کن و واژهٔ آلمانی را انتخاب کن.",
                        (de, *_alternatives(entry, entries, german=True)), note, audio=de)
    return Question(key, Skill.VOCABULARY, f"معادل آلمانی «{fa}» را انتخاب کن. ({entry.word_type_fa})",
                    (de, *_alternatives(entry, entries, german=True)), note)
