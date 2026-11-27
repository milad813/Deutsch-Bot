"""Validate authored A1 lesson specs without touching the database."""
from django.core.management.base import BaseCommand, CommandError

from apps.curriculum.content.a1 import LESSONS
from apps.curriculum.content.validator import validate_specs


class Command(BaseCommand):
    help = "Check authored lesson specs (answer patterns, hints, answer keys)."

    def handle(self, *args, **options):
        errors = validate_specs(LESSONS)
        if errors:
            for error in errors:
                self.stderr.write(f"  · {error}")
            raise CommandError(f"{len(errors)} curriculum problem(s) found.")
        self.stdout.write(self.style.SUCCESS(f"Curriculum OK — {len(LESSONS)} lessons validated."))
