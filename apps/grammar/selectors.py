"""Read-only selectors for the A1 grammar hub (topics live in code)."""
from apps.curriculum.content.a1_topic_spec import REFERENCE_TABLES
from apps.curriculum.content.a1_topics import TOPICS
from apps.grammar.models import GrammarNote
from apps.exercises.normalization import normalize

LESSON_TITLES = {
    1: "Super!", 2: "Menschen", 3: "Essen und Trinken", 4: "Mein Leben",
    5: "Freizeit", 6: "Meine Stadt, meine Wohnung", 7: "Wie, wo und wann?",
    8: "Unterwegs", 9: "Unter Freunden", 10: "Ich war noch nie …",
    11: "Bist du fit?", 12: "Beruf und Leben",
}


def topic_index():
    index = {}
    for number, topics in TOPICS.items():
        for topic in topics:
            index[topic.key] = (number, topic)
    return index


def get_topic(key):
    return topic_index().get(key)


def groups(*, lesson=None, query=""):
    needle = normalize(query)
    rows = []
    for number in sorted(TOPICS):
        if lesson and number != lesson:
            continue
        topics = []
        for topic in TOPICS[number]:
            haystack = normalize(
                " ".join(
                    [
                        topic.key, topic.title, topic.situation, *topic.steps,
                        *(f"{de} {fa}" for de, fa in topic.examples),
                    ]
                )
            )
            example_hits = [example for example in topic.examples if needle and needle in normalize(" ".join(example))]
            if needle and needle not in haystack:
                continue
            topics.append({"topic": topic, "examples": example_hits[:2]})
        if topics:
            rows.append({"number": number, "title": LESSON_TITLES.get(number, f"Lektion {number}"), "topics": topics})
    return rows


def supplements():
    return {
        note.topic_key: note
        for note in GrammarNote.objects.filter(status="published", topic_key__isnull=False)
    }


def lesson_slug(number):
    from apps.curriculum.models import Lesson

    return (
        Lesson.objects.filter(unit__order=number, unit__course__slug="starten-wir-a1", status="published")
        .values_list("slug", flat=True)
        .first()
    )


def reference_table(key):
    return REFERENCE_TABLES.get(key)


def topic_context(key):
    found = get_topic(key)
    if found is None:
        return None
    number, topic = found
    return {
        "topic": topic,
        "number": number,
        "lesson_title": LESSON_TITLES.get(number, f"Lektion {number}"),
        "lesson_slug": lesson_slug(number),
        "table": reference_table(key),
        "supplement": supplements().get(key),
    }
