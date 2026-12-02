"""Deep, book-faithful teaching data for the Starten wir B1 self-study path.

Each per-lesson module exposes ``LESSON`` with four goal cards, a night-5
summary, extra reading/listening stimuli and Arbeitsbuch homework tasks.
Persian explanations and German examples here are original; book-derived
material stays in the private ``content_packs`` folder.
"""
import importlib
from pathlib import Path


def _load() -> dict:
    lessons = {}
    for path in sorted(Path(__file__).parent.glob("l*.py")):
        number = int(path.stem[1:])
        module = importlib.import_module(f"{__name__}.{path.stem}")
        data = getattr(module, "LESSON", None)
        if isinstance(data, dict) and data:
            lessons[number] = data
    return lessons


LESSONS = _load()


def lesson(number: int) -> dict:
    return LESSONS.get(number) or {}


def goal(number: int, index: int) -> dict:
    goals = lesson(number).get("goals") or []
    return goals[index - 1] if 0 < index <= len(goals) else {}
