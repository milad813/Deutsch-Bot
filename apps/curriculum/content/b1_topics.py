"""Topic-by-topic Starten wir B1 grammar content.

Populated lesson-by-lesson during the B1 rollout; the grammar hub reads it
through ``apps.curriculum.content.level_topics.topics_for("B1")``.
"""

LESSON_TITLES = {
    1: "Fremde Sprachen", 2: "Paare, Serien & mehr", 3: "Auch anders schön",
    4: "Wetter, Sport und Extreme", 5: "Leben und Arbeiten", 6: "Urban und grün",
    7: "Stark im Leben", 8: "Chancen und Gefahren", 9: "Ich bin dann mal weg!",
    10: "Kommunikation und Medien", 11: "Dabei sein", 12: "Beste Freunde",
}

TOPICS = {number: () for number in range(1, 13)}

import importlib as _importlib
from pathlib import Path as _Path

from . import b1_topic_spec as _topic_spec

for _path in sorted(_Path(__file__).parent.glob("b1_topics_l*.py")):
    _module = _importlib.import_module(f"{__name__.rsplit('.', 1)[0]}.{_path.stem}")
    for _number, _entries in (getattr(_module, "TOPICS", {}) or {}).items():
        TOPICS[_number] = tuple(_entries)
    _topic_spec.REFERENCE_TABLES.update(getattr(_module, "REFERENCE_TABLES", {}) or {})
