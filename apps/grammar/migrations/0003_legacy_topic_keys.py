"""Map the three authored legacy notes onto the canonical course topic keys."""
from django.db import migrations

LEGACY_TO_TOPIC = {
    "verb-position": "sentences",
    "haben-sein": "food-verbs",
    "akkusativ-artikel": "accusative",
}


def forwards(apps, schema_editor):
    GrammarNote = apps.get_model("grammar", "GrammarNote")
    for slug, topic_key in LEGACY_TO_TOPIC.items():
        GrammarNote.objects.filter(slug=slug).update(topic_key=topic_key)


def backwards(apps, schema_editor):
    GrammarNote = apps.get_model("grammar", "GrammarNote")
    GrammarNote.objects.filter(topic_key__in=list(LEGACY_TO_TOPIC.values())).update(topic_key=None)


class Migration(migrations.Migration):
    dependencies = [("grammar", "0002_grammarnote_topic_key")]
    operations = [migrations.RunPython(forwards, backwards)]
