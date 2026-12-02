"""Short original B1 scenes and bilingual examples for the vocabulary route.

Every lesson row is filled by its ``b1_lessons/lNN.py`` DATA module; until a
lesson is authored the lookups return empty data.
"""

SCENES = {}

RECAPS = {number: ("", ()) for number in range(1, 13)}

MORE_EXAMPLES = {number: "" for number in range(1, 13)}


def scene(number):
    title, lines = SCENES.get(number, ("", ""))
    return title, [line.split("|", 2) for line in lines.strip().splitlines()]


def word_examples(number, german):
    _, lines = scene(number)
    lines.extend(line.split("|", 2) for line in MORE_EXAMPLES.get(number, "").strip().splitlines())
    key = german.casefold().replace(",", "")
    return [(de, fa) for words, de, fa in lines if key in words.casefold().split(",")]


from .b1_lessons import collected as _collected_lessons

for _number, _data in _collected_lessons().items():
    if _data.get("scene"):
        SCENES[_number] = tuple(_data["scene"])
    if _data.get("recap"):
        RECAPS[_number] = _data["recap"]
    if _data.get("more_examples"):
        MORE_EXAMPLES[_number] = _data["more_examples"]
