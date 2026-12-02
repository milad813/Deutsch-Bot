"""Deep, book-faithful teaching data for the Starten wir A2 self-study path.

Each per-lesson module exposes ``LESSON`` with four goal cards, a night-5
summary, extra reading/listening stimuli and Arbeitsbuch homework tasks.
Persian explanations and German examples here are original; book-derived
material stays in the private ``content_packs`` folder.
"""
from . import l01, l02, l03, l04, l05, l06, l07, l08, l09, l10, l11, l12

_MODULES = {
    1: l01, 2: l02, 3: l03, 4: l04, 5: l05, 6: l06,
    7: l07, 8: l08, 9: l09, 10: l10, 11: l11, 12: l12,
}

# A lesson module being authored mid-rollout must not break the imports of
# everything else; incomplete modules simply expose no content yet.
LESSONS = {number: getattr(module, "LESSON", {}) or {} for number, module in _MODULES.items()}


def lesson(number: int) -> dict:
    return LESSONS.get(number) or {}


def goal(number: int, index: int) -> dict:
    goals = lesson(number).get("goals") or []
    return goals[index - 1] if 0 < index <= len(goals) else {}
