"""Level dispatch for grammar topics and vocabulary-scene content.

A2/B1 modules may not exist yet during a rollout; lookups degrade to empty
data so every level route stays importable.
"""
from importlib import import_module


_LEVELS = {"A1": "a1", "A2": "a2", "B1": "b1"}


def _prefix(level: str) -> str:
    return _LEVELS.get(level, "a1")


def _module(level: str, suffix: str, *, required: bool):
    name = f"apps.curriculum.content.{_prefix(level)}_{suffix}"
    try:
        return import_module(name)
    except ImportError:
        if required:
            raise
        return None


def topics_for(level="A1"):
    module = _module(level, "topics", required=level == "A1")
    return getattr(module, "TOPICS", {}) if module else {}


def scene_for(level="A1"):
    module = _module(level, "vocab_scenes", required=True)
    return module.scene


def word_examples_for(level="A1"):
    module = _module(level, "vocab_scenes", required=True)
    return module.word_examples


def recaps_for(level="A1"):
    module = _module(level, "vocab_scenes", required=True)
    return module.RECAPS


def lesson_titles_for(level="A1"):
    if _prefix(level) == "a1":
        from apps.grammar.selectors import LESSON_TITLES

        return LESSON_TITLES
    module = _module(level, "topics", required=False)
    return getattr(module, "LESSON_TITLES", {}) if module else {}


def references_for(level="A1"):
    module = _module(level, "topic_spec", required=level == "A1")
    return getattr(module, "REFERENCE_TABLES", {}) if module else {}


def final_speaking_for(level="A1"):
    module = _module(level, "mobile", required=level == "A1")
    return getattr(module, "FINAL_SPEAKING", {}) if module else {}


def final_items_for(level="A1"):
    module = _module(level, "mobile", required=level == "A1")
    return getattr(module, "final_assessment_items", lambda: [])
