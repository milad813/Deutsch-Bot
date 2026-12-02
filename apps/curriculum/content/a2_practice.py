"""Original exercises for the grammar contrasts in the four teaching nights.

Only Lektion 1 is authored for the A2 path; later rows stay neutral until
their packs exist. The reference numbers are chapters in the Grammatik A2
companion.
"""

GRAMMAR_REFERENCES = (
    (3, 5, 10, 12),
    (None, None, None, None),
    (None, None, None, None),
    (None, None, None, None),
    (None, None, None, None),
    (None, None, None, None),
    (None, None, None, None),
    (None, None, None, None),
    (None, None, None, None),
    (None, None, None, None),
    (None, None, None, None),
    (None, None, None, None),
)

# Small pronunciation tasks are anchored to words or chunks from the lesson.
SOUNDS = (
    ("صدای s و پایان -er", "نمونه‌ها را بلند بخوان؛ در «seit» و «Süden» به s آغاز واژه و در mir/dir به صدای -ia گوش بده.", ("seit", "Süden", "Haus", "Wie geht's dir?")),
    ("", "", ()),
    ("", "", ()),
    ("", "", ()),
    ("", "", ()),
    ("", "", ()),
    ("", "", ()),
    ("", "", ()),
    ("", "", ()),
    ("", "", ()),
    ("", "", ()),
    ("", "", ()),
)


from .a2_lessons import collected as _collected_lessons

_sounds, _references = list(SOUNDS), list(GRAMMAR_REFERENCES)
for _number, _data in _collected_lessons().items():
    if _data.get("sounds"):
        _sounds[_number - 1] = _data["sounds"]
    if _data.get("grammar_refs"):
        _references[_number - 1] = tuple(_data["grammar_refs"])
SOUNDS, GRAMMAR_REFERENCES = tuple(_sounds), tuple(_references)
