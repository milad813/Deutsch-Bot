"""Validate a Starten-Wir TutorPack without writing to the database."""
import json

from django.core.management.base import BaseCommand, CommandError

from apps.curriculum.content.tutorpack import PackError, load_pack, validate_pack
from apps.curriculum.levels import get_profile


class Command(BaseCommand):
    help = "اعتبارسنجی TutorPack (طرح درس شبانهٔ Starten Wir)"

    def add_arguments(self, parser):
        parser.add_argument("--path", required=True, help="مسیر فایل pack.json")
        parser.add_argument("--level", default="A1", help="سطح دوره (A1/A2)")
        parser.add_argument("--course-slug", help="اسلاگ دوره؛ پیش‌فرض از سطح")
        parser.add_argument("--json", action="store_true", help="خروجی ماشین‌خوان")

    def handle(self, *args, **options):
        try:
            profile = get_profile(options.get("level") or "A1")
            pack = load_pack(options["path"])
        except (PackError, ValueError) as exc:
            raise CommandError(str(exc)) from None
        course_slug = options.get("course_slug") or profile.course_slug
        errors = validate_pack(pack, course_slug=course_slug)
        if errors:
            if options["json"]:
                self.stdout.write(json.dumps({"ok": False, "errors": errors}, ensure_ascii=False))
            else:
                for error in errors:
                    self.stderr.write(self.style.ERROR(f"✗ {error}"))
            raise CommandError(f"پک معتبر نیست ({len(errors)} خطا).")
        nights = pack["nights"]
        beats = sum(len(night["beats"]) for night in nights)
        summary = {
            "ok": True,
            "lektion": pack["lektion"]["number"],
            "slug": pack["lektion"]["slug"],
            "nights": len(nights),
            "beats": beats,
            "exercises": len(pack["exercises"]),
            "media": len(pack.get("media") or []),
            "vocab": len(pack["vocab"]),
        }
        if options["json"]:
            self.stdout.write(json.dumps(summary, ensure_ascii=False))
            return
        self.stdout.write(self.style.SUCCESS(
            f"پک معتبر است: Lektion {summary['lektion']} · {summary['nights']} شب · "
            f"{summary['beats']} بیت · {summary['exercises']} تمرین · {summary['media']} رسانه."
        ))
