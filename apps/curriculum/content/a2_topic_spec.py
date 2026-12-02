"""Topic-by-topic Starten wir A2 course content, aligned with Hueber's syllabus."""

from dataclasses import dataclass

from .a2_deep import goal
from .a2_grammar_drills import DRILLS


REFERENCE_TABLES = {
    "indefinite-dative": {
        "headers": ["جنس اسم", "عبارت در Dativ"],
        "rows": [
            ["مذکر · der Zug", "in einem Zug"],
            ["خنثی · das Krankenhaus", "in einem Krankenhaus"],
            ["مؤنث · die Insel", "auf einer Insel"],
        ],
        "note_fa": "این عبارت‌ها به پرسش «کجا؟» جواب می‌دهند.",
    },
    "past-sein": {
        "headers": ["فاعل", "گذشتهٔ sein"],
        "rows": [["ich / er / sie / es", "war"], ["du", "warst"], ["wir / sie / Sie", "waren"], ["ihr", "wart"]],
    },
    "regular-perfect": {
        "headers": ["فاعل", "فعل کمکی", "بخش پایانی"],
        "rows": [["Ich", "habe", "gekocht."], ["Mina", "hat", "eingekauft."], ["Wir", "haben", "gespielt."]],
    },
    "calendar-date": {
        "headers": ["روز ماه", "عبارت تاریخ"],
        "rows": [["۱", "am ersten Mai"], ["۳", "am dritten Mai"], ["۷", "am siebten Mai"], ["۲۰", "am zwanzigsten Mai"]],
    },
}


@dataclass(frozen=True)
class Example:
    frame: str
    forms: tuple[str, ...]
    fa: str
    why: str = ""

    @property
    def de(self):
        return self.frame.replace("_", self.forms[0])


@dataclass(frozen=True)
class Topic:
    key: str
    title: str
    situation: str
    steps: tuple[str, ...]
    drills: tuple[Example, ...]
    examples: tuple[tuple[str, str], ...]
    reference: dict = None

    def cards(self):
        for index, step in enumerate(self.steps):
            samples = self.examples[index::len(self.steps)]
            rows = [[de, fa] for de, fa in samples[:2]]
            reference = self.reference if self.reference is not None else REFERENCE_TABLES
            yield {
                "a1_topic_card": True,
                "reference_table": reference.get(self.key) if index == 0 else None,
                "title_fa": self.title,
                "situation_fa": self.situation if index == 0 else "",
                "body_fa": step,
                "table": {"headers": ["آلمانی", "کاربرد در فارسی"], "rows": rows},
                "examples": [{"de": de, "fa": fa} for de, fa in samples[2:]],
                "pitfalls": [
                    {"wrong_de": row.frame.replace("_", row.forms[1]), "right_de": row.de, "why_fa": row.why or step}
                    for row in self.drills[index::len(self.steps)][:2]
                ],
                "minutes": 3,
            }


def topic(key, title, scene, rules, lines, *, supplement=None, drills=None, tables=None):
    drills_map = DRILLS if drills is None else drills
    tables_map = REFERENCE_TABLES if tables is None else tables
    drills = tuple(
        Example(frame, tuple(forms.split("/")), fa, *note)
        for frame, forms, fa, *note in (line.split("|") for line in lines.strip().splitlines())
    )
    examples = [(row.de, row.fa) for row in drills]
    if supplement:
        for de, fa in goal(*supplement)["examples"]:
            if len(examples) >= 8:
                break
            if de not in {example[0] for example in examples} and fa not in {example[1] for example in examples}:
                examples.append((de, fa))
    additional = tuple(
        Example(frame, tuple(forms.split("/")), fa, *note)
        for frame, forms, fa, *note in (line.split("|") for line in drills_map[key].strip().splitlines())
    )
    drills += additional
    for row in additional:
        if row.de not in {de for de, _ in examples} and row.fa not in {fa for _, fa in examples}:
            examples.append((row.de, row.fa))
    steps = tuple(rules.split("\n"))
    if len(examples) < 8 or any(len(set(row.forms)) != 4 or row.frame.count("_") != 1 for row in drills):
        raise ValueError(f"Invalid grammar examples: {key}")
    return Topic(key, title, scene, steps, drills, tuple(examples), reference=tables_map)


import importlib as _importlib
from pathlib import Path as _Path

for _path in sorted(_Path(__file__).parent.glob("a2_topics_l*.py")):
    _module = _importlib.import_module(f"{__name__.rsplit('.', 1)[0]}.{_path.stem}")
    REFERENCE_TABLES.update(getattr(_module, "REFERENCE_TABLES", {}) or {})
