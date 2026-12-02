"""Original situation cards for the Starten Wir B1 self-study path.

Every lesson row is filled by its ``b1_lessons/lNN.py`` DATA module; until a
lesson is authored the row stays empty so lookups remain safe.
"""

LESSONS = tuple(None for _ in range(12))
SPOKEN_MODELS = tuple(() for _ in range(12))
TRANSLATIONS = tuple(() for _ in range(12))


from .b1_lessons import collected as _collected_lessons

_lessons, _models, _translations = list(LESSONS), list(SPOKEN_MODELS), list(TRANSLATIONS)
for _number, _data in _collected_lessons().items():
    _index = _number - 1
    if _data.get("lesson"):
        _lessons[_index] = tuple(_data["lesson"])
    if _data.get("spoken_models"):
        _models[_index] = _data["spoken_models"]
    if _data.get("translation"):
        _translations[_index] = tuple(_data["translation"])
LESSONS, SPOKEN_MODELS, TRANSLATIONS = tuple(_lessons), tuple(_models), tuple(_translations)
