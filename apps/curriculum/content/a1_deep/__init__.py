"""Deep, book-faithful teaching data for the Starten wir A1 self-study path.

Each per-lesson module exposes ``LESSON`` with four goal cards, a night-5
summary, extra reading/listening stimuli and Arbeitsbuch homework tasks.
Persian explanations and German examples here are original; book-derived
material stays in the private ``content_packs`` folder.
"""
from . import l01, l02, l03, l04, l05, l06, l07, l08, l09, l10, l11, l12

LESSONS = {
    1: l01.LESSON,
    2: l02.LESSON,
    3: l03.LESSON,
    4: l04.LESSON,
    5: l05.LESSON,
    6: l06.LESSON,
    7: l07.LESSON,
    8: l08.LESSON,
    9: l09.LESSON,
    10: l10.LESSON,
    11: l11.LESSON,
    12: l12.LESSON,
}


def lesson(number: int) -> dict:
    return LESSONS.get(number) or {}


def goal(number: int, index: int) -> dict:
    goals = lesson(number).get("goals") or []
    return goals[index - 1] if 0 < index <= len(goals) else {}
