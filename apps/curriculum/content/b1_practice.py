"""Original exercises for the B1 grammar contrasts in the teaching nights.

There is no Grammatik-B1 companion PDF on disk, so ``GRAMMAR_REFERENCES``
stays empty; each lesson row is filled by its ``b1_lessons/lNN.py`` module.
"""

GRAMMAR_REFERENCES = tuple((None, None, None, None) for _ in range(12))

# Small pronunciation tasks are anchored to words or chunks from the lesson.
SOUNDS = tuple(("", "", ()) for _ in range(12))


from .b1_lessons import collected as _collected_lessons

_sounds, _references = list(SOUNDS), list(GRAMMAR_REFERENCES)
for _number, _data in _collected_lessons().items():
    if _data.get("sounds"):
        _sounds[_number - 1] = _data["sounds"]
    if _data.get("grammar_refs"):
        _references[_number - 1] = tuple(_data["grammar_refs"])
SOUNDS, GRAMMAR_REFERENCES = tuple(_sounds), tuple(_references)
