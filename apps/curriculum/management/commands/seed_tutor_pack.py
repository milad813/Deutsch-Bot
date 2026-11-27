"""Seed a Starten-Wir TutorPack into the database (idempotent)."""
import hashlib

from django.contrib.auth import get_user_model
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand, CommandError

from apps.content.models import MediaAsset
from apps.curriculum.content.builder import build_lesson
from apps.curriculum.content.tutorpack import (
    COURSE_SLUG,
    SOURCE_PREFIX,
    PackError,
    load_pack,
    spec_from_pack,
    validate_pack,
)
from apps.curriculum.models import Lesson, LessonBeat, LessonNight
from apps.exercises.models import Exercise

ORDER_OFFSET = 1000


class Command(BaseCommand):
    help = "ساخت/به‌روزرسانی Lektion از TutorPack — idempotent"

    def add_arguments(self, parser):
        parser.add_argument("--path", required=True, help="مسیر pack.json")
        parser.add_argument("--dry-run", action="store_true", help="فقط اعتبارسنجی و گزارش")
        parser.add_argument("--owner", help="نام کاربری مالک رسانه‌ها (اختیاری)")
        parser.add_argument("--strict-media", action="store_true", help="خطا اگر فایل رسانه موجود نباشد")

    def handle(self, *args, **options):
        try:
            pack = load_pack(options["path"])
        except PackError as exc:
            raise CommandError(str(exc)) from None
        errors = validate_pack(pack)
        if errors:
            for error in errors:
                self.stderr.write(self.style.ERROR(f"✗ {error}"))
            raise CommandError(f"پک معتبر نیست ({len(errors)} خطا).")

        owner = None
        if options.get("owner"):
            owner = get_user_model().objects.filter(username=options["owner"]).first()
            if owner is None:
                raise CommandError(f"کاربر «{options['owner']}» پیدا نشد.")

        missing = [
            item["file"]
            for item in pack.get("media") or []
            if not default_storage.exists(item["file"])
        ]
        if missing and options["strict_media"]:
            raise CommandError("فایل رسانه موجود نیست: " + "، ".join(missing))

        if options["dry_run"]:
            self.stdout.write(self.style.SUCCESS(
                f"dry-run: Lektion {pack['lektion']['number']} · {len(pack['nights'])} شب · "
                f"{sum(len(n['beats']) for n in pack['nights'])} بیت · {len(pack['exercises'])} تمرین · "
                f"{len(pack.get('media') or [])} رسانه · {len(missing)} فایل غایب."
            ))
            return

        result = build_lesson(spec_from_pack(pack), course_slug=COURSE_SLUG, source_prefix=SOURCE_PREFIX)
        lesson = result.lesson
        media_report = self._seed_media(pack, owner)
        beat_report = self._seed_nights(lesson, pack)
        self._verify_exercise_sources(pack)
        self.stdout.write(self.style.SUCCESS(
            f"Lektion {pack['lektion']['number']} seed شد: "
            f"درس {'جدید' if result.created else 'موجود'}، {result.created_exercises} تمرین جدید، "
            f"{beat_report['nights']} شب، {beat_report['beats']} بیت، "
            f"{media_report['created']} رسانهٔ جدید، {media_report['updated']} به‌روزرسانی."
        ))
        if missing:
            self.stdout.write(self.style.WARNING("⚠ فایل غایب (status=processing): " + "، ".join(missing)))

    def _seed_media(self, pack: dict, owner) -> dict:
        report = {"created": 0, "updated": 0}
        for item in pack.get("media") or []:
            ref = item["source_ref"]
            exists = default_storage.exists(item["file"])
            defaults = {
                "kind": item["kind"],
                "visibility": MediaAsset.Visibility.PRIVATE,
                "source": "starten-wir-a1",
                "license": "personal-use",
                "source_ref": ref,
                "book_ref": item.get("book_ref", ""),
                "transcript_de": item.get("transcript_de", ""),
                "transcript_source": item.get("transcript_source", ""),
                "status": MediaAsset.AssetStatus.READY if exists else MediaAsset.AssetStatus.PROCESSING,
                "checksum_sha256": "",
                "size_bytes": None,
            }
            if owner is not None:
                defaults["owner"] = owner
            if exists:
                digest = hashlib.sha256()
                size = 0
                with default_storage.open(item["file"], "rb") as handle:
                    for chunk in iter(lambda: handle.read(256 * 1024), b""):
                        digest.update(chunk)
                        size += len(chunk)
                defaults["checksum_sha256"] = digest.hexdigest()
                defaults["size_bytes"] = size
            asset = MediaAsset.objects.filter(source_ref=ref).order_by("created_at").first()
            if asset is None:
                asset = MediaAsset(file=item["file"], **defaults)
                asset.save()
                report["created"] += 1
            else:
                for field, value in defaults.items():
                    setattr(asset, field, value)
                asset.file = item["file"]
                asset.save()
                report["updated"] += 1
        return report

    def _seed_nights(self, lesson: Lesson, pack: dict) -> dict:
        numbers = {night["number"] for night in pack["nights"]}
        lesson.nights.exclude(number__in=numbers).delete()
        nights = 0
        beats = 0
        for night_pack in pack["nights"]:
            night, _ = LessonNight.objects.update_or_create(
                lesson=lesson,
                number=night_pack["number"],
                defaults={
                    "title_fa": night_pack["title_fa"],
                    "title_de": night_pack.get("title_de", ""),
                    "focus_fa": night_pack.get("focus_fa", ""),
                    "summary_fa": night_pack.get("summary_fa", ""),
                    "estimated_minutes": night_pack.get("estimated_minutes", 60),
                    "source_refs": night_pack.get("source_refs") or [],
                },
            )
            nights += 1
            existing = {beat.stable_key: beat for beat in night.beats.all()}
            # Two-phase order update avoids unique(night, order) collisions.
            for beat in existing.values():
                if beat.order < ORDER_OFFSET:
                    beat.order += ORDER_OFFSET
                    beat.save(update_fields=["order"])
            keys = []
            for order, beat_pack in enumerate(night_pack["beats"], start=1):
                key = beat_pack["stable_key"]
                keys.append(key)
                exercise_key = beat_pack.get("exercise_key")
                beat = existing.get(key) or LessonBeat(night=night, stable_key=key)
                beat.order = order
                beat.beat_type = beat_pack["type"]
                beat.payload = beat_pack.get("payload") or {}
                beat.exercise_keys = [f"{SOURCE_PREFIX}:{exercise_key}"] if exercise_key else []
                beat.media_refs = beat_pack.get("media_refs") or []
                beat.source_refs = beat_pack.get("source_refs") or []
                beat.estimated_minutes = beat_pack.get("minutes") or 0
                beat.save()
                beats += 1
            night.beats.exclude(stable_key__in=keys).delete()
        return {"nights": nights, "beats": beats}

    def _verify_exercise_sources(self, pack: dict) -> None:
        for item in pack["exercises"]:
            source = f"{SOURCE_PREFIX}:{item['key']}"
            if not Exercise.objects.filter(source=source).exists():
                raise CommandError(f"تمرین «{item['key']}» پس از seed پیدا نشد.")
