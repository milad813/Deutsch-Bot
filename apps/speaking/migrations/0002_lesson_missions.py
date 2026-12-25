from typing import ClassVar

from django.db import migrations

from apps.speaking.missions import MISSIONS, mission_slug


def add_missions(apps, schema_editor):
    alias = schema_editor.connection.alias
    lessons = apps.get_model("curriculum", "Lesson").objects.using(alias)
    tasks = apps.get_model("speaking", "SpeakingTask").objects.using(alias)
    for lesson in lessons.filter(slug__in=MISSIONS).only("slug"):
        tasks.get_or_create(
            slug=mission_slug(lesson.slug), defaults={"lesson": lesson, **MISSIONS[lesson.slug]},
        )


class Migration(migrations.Migration):
    dependencies: ClassVar = [("speaking", "0001_initial")]
    operations: ClassVar = [migrations.RunPython(add_missions, migrations.RunPython.noop)]
