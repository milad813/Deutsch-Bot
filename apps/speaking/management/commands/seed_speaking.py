"""Seed the authored speaking tasks (idempotent)."""
from django.core.management.base import BaseCommand

from apps.curriculum.models import ContentStatus, Lesson
from apps.speaking.content import TASKS
from apps.speaking.models import SpeakingTask


class Command(BaseCommand):
    help = "Create or update the authored speaking tasks."

    def handle(self, *args, **options):
        created = 0
        for task in TASKS:
            lesson = Lesson.objects.filter(slug=task["lesson"]).first() if task.get("lesson") else None
            _, was_created = SpeakingTask.objects.update_or_create(
                slug=task["slug"],
                defaults={
                    "lesson": lesson,
                    "title_fa": task["title_fa"],
                    "prompt_fa": task["prompt_fa"],
                    "prompt_de": task.get("prompt_de", ""),
                    "checklist": task.get("checklist", []),
                    "order": task.get("order", 0),
                    "status": ContentStatus.PUBLISHED,
                },
            )
            created += 1 if was_created else 0
        self.stdout.write(self.style.SUCCESS(f"speaking tasks: created={created} total={len(TASKS)}"))
