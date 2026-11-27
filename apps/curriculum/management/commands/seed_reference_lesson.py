"""Seed the reference lesson «خودت را معرفی کن» (spec 27).

Thin wrapper over the data-driven builder: the lesson content now lives in
``apps/curriculum/content/a1/l01_stell_dich_vor.py``; the source prefix is
kept as before so existing rows stay stable and the seed stays idempotent.

Usage:
    python manage.py seed_reference_lesson
    python manage.py seed_reference_lesson --with-demo-user   # dev-only demo account
    python manage.py seed_a1_curriculum                       # whole A1 map
"""
import secrets

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from apps.curriculum.content.a1.l01_stell_dich_vor import SPEC
from apps.curriculum.content.builder import build_lesson

#: Lesson 1 is part of the unified A1 seed; this prefix keeps its exercise
#: source keys identical whether built via this command or seed_a1_curriculum.
SOURCE_PREFIX = "seed:a1:v1:stell-dich-vor"


class Command(BaseCommand):
    help = "ساخت درس مرجع «خودت را معرفی کن» با محتوای تألیف‌شده"

    def add_arguments(self, parser):
        parser.add_argument("--with-demo-user", action="store_true", help="ساخت حساب دمو فقط برای محیط توسعه")

    def handle(self, *args, **options):
        result = build_lesson(SPEC, source_prefix=SOURCE_PREFIX)
        report = {
            "vocabulary": len(SPEC["vocab"]),
            "lesson_created": result.created,
            "exercises_created": result.created_exercises,
        }
        self.stdout.write(self.style.SUCCESS(f"seed تمام شد: {report}"))
        if options["with_demo_user"]:
            User = get_user_model()
            password = secrets.token_urlsafe(12)
            user, created = User.objects.get_or_create(
                username="demo",
                defaults={"display_name": "کاربر دمو", "role": "learner"},
            )
            user.set_password(password)
            user.save(update_fields=["password"])
            if created:
                self.stdout.write(self.style.SUCCESS(f"حساب دمو ساخته شد — username: demo, password: {password}"))
            else:
                self.stdout.write(self.style.SUCCESS(f"گذرواژهٔ حساب دمو بازنشانی شد — username: demo, password: {password}"))
            self.stdout.write("⚠ این حساب فقط برای محیط توسعه است؛ روی هر محیط مشترک/تولیدی استفاده نشود.")
