"""Book track references and original comprehension questions for B1.

The transcript selector identifies the exercise heading and zero-based
occurrence in the publisher's transcript. The audio itself stays private.
Every lesson row is filled by its ``b1_lessons/lNN.py`` DATA module.
"""

TRACKS = tuple(() for _ in range(12))
WORKBOOK_TRACKS = {}


from .b1_lessons import collected as _collected_lessons

_tracks = list(TRACKS)
for _number, _data in _collected_lessons().items():
    if _data.get("audio"):
        _tracks[_number - 1] = tuple(_data["audio"])
    for _key, _value in (_data.get("workbook_tracks") or {}).items():
        WORKBOOK_TRACKS[_key] = _value
TRACKS = tuple(_tracks)
