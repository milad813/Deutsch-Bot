"""Seed the complete A1 curriculum (spec 7.2 topic map — 12 lessons).

Every lesson is authored in ``apps/curriculum/content/a1/*`` as a versioned
dict; this command builds them in order with a soft prerequisite chain
(each lesson requires the previous one). Idempotent: running twice creates
nothing new and reports what already existed.
"""
import secrets

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from apps.curriculum.content.a1.l01_stell_dich_vor import SPEC as L01
from apps.curriculum.content.a1.l02_zahlen_und_buchstabieren import SPEC as L02
from apps.curriculum.content.a1.l03_meine_familie import SPEC as L03
from apps.curriculum.content.a1.l04_zeit_und_termine import SPEC as L04
from apps.curriculum.content.a1.l05_kaufen_und_preise import SPEC as L05
from apps.curriculum.content.a1.l06_essen_und_trinken import SPEC as L06
from apps.curriculum.content.a1.l07_wohnen_und_zimmer import SPEC as L07
from apps.curriculum.content.a1.l08_arbeit_und_alltag import SPEC as L08
from apps.curriculum.content.a1.l09_stadt_und_weg import SPEC as L09
from apps.curriculum.content.a1.l10_verkehr_und_fahrkarten import SPEC as L10
from apps.curriculum.content.a1.l11_gesundheit import SPEC as L11
from apps.curriculum.content.a1.l12_nachricht_und_anfrage import SPEC as L12
from apps.curriculum.content.builder import build_curriculum


class Command(BaseCommand):
    help = "ساخت کل نقشهٔ A1 (۱۲ درس) با محتوای تألیف‌شده — idempotent"

    def add_arguments(self, parser):
        parser.add_argument("--with-demo-user", action="store_true", help="ساخت حساب دمو فقط برای محیط توسعه")

    def handle(self, *args, **options):
        specs = [L01, L02, L03, L04, L05, L06, L07, L08, L09, L10, L11, L12]
        report = build_curriculum(specs, course_slug="a1-foundation", source_prefix="seed:a1:v1")
        created = sum(1 for row in report["lessons"] if row["created"])
        exercises = sum(row["exercises_created"] for row in report["lessons"])
        self.stdout.write(self.style.SUCCESS(
            f"A1 seed تمام شد: {created} درس جدید، {exercises} تمرین جدید، "
            f"{len(report['lessons'])} درس در کل."
        ))
        for row in report["lessons"]:
            self.stdout.write(f"  · {row['slug']}: created={row['created']} exercises={row['exercises_created']}")
        if options.get("with_demo_user"):
            User = get_user_model()
            password = secrets.token_urlsafe(12)
            user, user_created = User.objects.get_or_create(
                username="demo",
                defaults={"display_name": "کاربر دمو", "role": "learner"},
            )
            user.set_password(password)
            user.save(update_fields=["password"])
            self.stdout.write(self.style.SUCCESS(
                (f"حساب دمو ساخته شد — username: demo, password: {password}" if user_created
                 else f"گذرواژهٔ حساب دمو بازنشانی شد — username: demo, password: {password}")
            ))
            self.stdout.write("⚠ این حساب فقط برای محیط توسعه است.")
