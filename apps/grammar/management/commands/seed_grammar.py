"""Seed the authored A1 grammar notes (idempotent)."""
from django.core.management.base import BaseCommand

from apps.curriculum.models import ContentStatus, Lesson
from apps.grammar.content import NOTES
from apps.grammar.models import GrammarNote

LEGACY_TOPIC_KEYS = {
    "verb-position": "sentences",
    "haben-sein": "food-verbs",
    "akkusativ-artikel": "accusative",
}


class Command(BaseCommand):
    help = "Create or update the authored grammar notes."

    def handle(self, *args, **options):
        created = updated = 0
        for note in NOTES:
            lesson = Lesson.objects.filter(slug=note["lesson"]).first() if note.get("lesson") else None
            _, was_created = GrammarNote.objects.update_or_create(
                slug=note["slug"],
                defaults={
                    "topic_key": LEGACY_TOPIC_KEYS.get(note["slug"]),
                    "title_fa": note["title_fa"],
                    "summary_fa": note.get("summary_fa", ""),
                    "body_fa": note["body_fa"],
                    "examples": note.get("examples", []),
                    "lesson": lesson,
                    "order": note.get("order", 0),
                    "status": ContentStatus.PUBLISHED,
                },
            )
            created += 1 if was_created else 0
            updated += 0 if was_created else 1
        self.stdout.write(self.style.SUCCESS(f"grammar notes: created={created} updated={updated}"))
