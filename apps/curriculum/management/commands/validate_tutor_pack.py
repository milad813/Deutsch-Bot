"""Validate a Starten-Wir TutorPack without writing to the database."""
import json

from django.core.management.base import BaseCommand, CommandError

from apps.curriculum.content.tutorpack import PackError, load_pack, validate_pack


class Command(BaseCommand):
    help = "اعتبارسنجی TutorPack (طرح درس شبانهٔ Starten Wir)"

    def add_arguments(self, parser):
        parser.add_argument("--path", required=True, help="مسیر فایل pack.json")
        parser.add_argument("--json", action="store_true", help="خروجی ماشین‌خوان")

    def handle(self, *args, **options):
        try:
            pack = load_pack(options["path"])
        except PackError as exc:
            raise CommandError(str(exc)) from None
        errors = validate_pack(pack)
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
