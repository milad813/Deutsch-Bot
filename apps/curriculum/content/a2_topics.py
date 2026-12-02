"""Topic-by-topic Starten wir A2 grammar content.

Populated lesson-by-lesson during the A2 rollout; the grammar hub reads it
through ``apps.curriculum.content.level_topics.topics_for("A2")``.
"""

LESSON_TITLES = {
    1: "Deutsch global", 2: "Gut aussehen", 3: "Familie und Freunde",
    4: "Die Ferienwohnung", 5: "Guten Appetit", 6: "Trends & mehr",
    7: "Schule und Beruf", 8: "Glück und Gesundheit", 9: "Freie Zeit",
    10: "So macht es Spaß!", 11: "Welt im Wandel", 12: "Ab in den Urlaub",
}

TOPICS = {number: () for number in range(1, 13)}


import importlib as _importlib
from pathlib import Path as _Path

from . import a2_topic_spec as _topic_spec

for _path in sorted(_Path(__file__).parent.glob("a2_topics_l*.py")):
    _module = _importlib.import_module(f"{__name__.rsplit('.', 1)[0]}.{_path.stem}")
    for _number, _entries in (getattr(_module, "TOPICS", {}) or {}).items():
        TOPICS[_number] = tuple(_entries)
    _topic_spec.REFERENCE_TABLES.update(getattr(_module, "REFERENCE_TABLES", {}) or {})
