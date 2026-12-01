"""Read-only selectors for the grammar hub (topics live in code)."""
from apps.curriculum.content.level_topics import references_for, topics_for
from apps.grammar.models import GrammarNote
from apps.exercises.normalization import normalize

LESSON_TITLES = {
    1: "Super!", 2: "Menschen", 3: "Essen und Trinken", 4: "Mein Leben",
    5: "Freizeit", 6: "Meine Stadt, meine Wohnung", 7: "Wie, wo und wann?",
    8: "Unterwegs", 9: "Unter Freunden", 10: "Ich war noch nie …",
    11: "Bist du fit?", 12: "Beruf und Leben",
}


def topic_index(level="A1"):
    index = {}
    for number, topics in topics_for(level).items():
        for topic in topics:
            index[topic.key] = (number, topic)
    return index


def get_topic(key, level="A1"):
    return topic_index(level).get(key)


def groups(*, lesson=None, query="", level="A1"):
    needle = normalize(query)
    rows = []
    topics_by_number = topics_for(level)
    titles = LESSON_TITLES if level == "A1" else _titles(level)
    for number in sorted(topics_by_number):
        if lesson and number != lesson:
            continue
        topics = []
        for topic in topics_by_number[number]:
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
            rows.append({"number": number, "title": titles.get(number, f"Lektion {number}"), "topics": topics})
    return rows


def _titles(level):
    from apps.curriculum.content.level_topics import lesson_titles_for

    return lesson_titles_for(level)


def supplements():
    return {
        note.topic_key: note
        for note in GrammarNote.objects.filter(status="published", topic_key__isnull=False)
    }


def lesson_slug(number, level="A1"):
    from apps.curriculum.levels import get_profile
    from apps.curriculum.models import Lesson

    return (
        Lesson.objects.filter(unit__order=number, unit__course__slug=get_profile(level).course_slug, status="published")
        .values_list("slug", flat=True)
        .first()
    )


def reference_table(key, level="A1"):
    return references_for(level).get(key)


def topic_context(key, level="A1"):
    found = get_topic(key, level)
    if found is None:
        return None
    number, topic = found
    titles = LESSON_TITLES if level == "A1" else _titles(level)
    return {
        "topic": topic,
        "number": number,
        "lesson_title": titles.get(number, f"Lektion {number}"),
        "lesson_slug": lesson_slug(number, level),
        "table": reference_table(key, level),
        "supplement": supplements().get(key),
    }
