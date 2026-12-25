from typing import ClassVar

from django.db import migrations

from apps.content.a2_collocations import A2_COLLOCATIONS


def add_collocations(apps, schema_editor):
    entries = apps.get_model("content", "VocabularyEntry").objects.using(schema_editor.connection.alias)
    entries = entries.filter(
        chapter__book__slug="starten-wir-a2", word_type="Verb",
        collocation_de="", collocation_fa="", collocation_en="",
    )
    for (chapter, word), (german, persian, english) in A2_COLLOCATIONS.items():
        entries.filter(chapter__order=chapter, german=word).update(
            collocation_de=german, collocation_fa=persian, collocation_en=english,
        )


class Migration(migrations.Migration):
    dependencies: ClassVar = [("content", "0007_add_english_translations")]
    operations: ClassVar = [migrations.RunPython(add_collocations, migrations.RunPython.noop)]
