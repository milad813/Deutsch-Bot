"""Seed a Starten-Wir TutorPack into the database (idempotent)."""
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.files.storage import default_storage
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import Max

from apps.content.models import MediaAsset
from apps.curriculum.content.a1_self_study import build_self_study_pack, self_study_gaps
from apps.curriculum.content.builder import build_lesson
from apps.curriculum.content.tutorpack import (
    COURSE_SLUG,
    SOURCE_PREFIX,
    PackError,
    load_pack,
    spec_from_pack,
    validate_pack,
)
from apps.curriculum.models import LearningObjective, Lesson, LessonBeat, LessonNight, LessonObjective
from apps.exercises.models import Exercise, LessonExercise
from apps.speaking.models import SpeakingTask

ORDER_OFFSET = 1000


class Command(BaseCommand):
    help = "ساخت/به‌روزرسانی Lektion از TutorPack — idempotent"

    def add_arguments(self, parser):
        source = parser.add_mutually_exclusive_group(required=True)
        source.add_argument("--path", help="مسیر pack.json")
        source.add_argument("--self-study-root", help="مسیر ۱۲ بسته و رونوشت‌های خصوصی")
        parser.add_argument("--dry-run", action="store_true", help="فقط اعتبارسنجی و گزارش")
        parser.add_argument("--owner", help="نام کاربری مالک رسانه‌ها (اختیاری)")
        parser.add_argument("--strict-media", action="store_true", help="خطا اگر فایل رسانه موجود نباشد")

    def handle(self, *args, **options):
        root = options["self_study_root"]
        try:
            if not root:
                self._seed_pack(load_pack(options["path"]), options)
                return
            root = Path(root)
            transcripts = json.loads((root / "self_study_transcripts.json").read_text(encoding="utf-8"))
            vocabulary = defaultdict(list)
            with Path("data/startenA1Final.csv").open(encoding="utf-8-sig", newline="") as handle:
                for row in csv.DictReader(handle):
                    vocabulary[int(row["lesson_number"])].append(row)
            packs = [
                build_self_study_pack(load_pack(root / f"lek{number:02d}" / "pack.json"), transcripts, vocabulary[number])
                for number in range(1, 13)
            ]
        except (OSError, PackError, ValueError, KeyError) as exc:
            raise CommandError(str(exc)) from None
        if [pack["lektion"]["number"] for pack in packs] != list(range(1, 13)):
            raise CommandError("ترتیب ۱۲ درس در بسته‌ها درست نیست.")
        with transaction.atomic():
            for pack in packs:
                self._seed_pack(pack, options)
            if not options["dry_run"]:
                call_command("assign_night_vocabulary", stdout=self.stdout)

    @transaction.atomic
    def _seed_pack(self, pack, options):
        errors = validate_pack(pack)
        if not errors and pack.get("self_study_goal"):
            errors = self_study_gaps(pack)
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

        spec = spec_from_pack(pack)
        spec["exercises"] = self._reserve_exercise_orders(spec["slug"], spec["exercises"])
        result = build_lesson(spec, course_slug=COURSE_SLUG, source_prefix=SOURCE_PREFIX)
        lesson = result.lesson
        if goal := pack.get("self_study_goal"):
            objective, _ = LearningObjective.objects.update_or_create(
                code=f"a1-study-{pack['lektion']['number']:02d}", defaults={"description_fa": goal}
            )
            last_order = lesson.lesson_objectives.aggregate(last=Max("order"))["last"] or 0
            LessonObjective.objects.get_or_create(lesson=lesson, objective=objective, defaults={"order": last_order + 1})
        media_report = self._seed_media(pack, owner)
        beat_report = self._seed_nights(lesson, pack)
        self._verify_exercise_sources(pack)
        speaking_tasks = []
        for night in pack["nights"]:
            for beat in night["beats"]:
                payload = beat.get("payload", {})
                if goal_code := payload.get("study_goal"):
                    LearningObjective.objects.update_or_create(
                        code=goal_code, defaults={"description_fa": f"{night['focus_fa']} · {payload['situation_fa']}"},
                    )
                if payload.get("speaking"):
                    speaking_tasks.append(payload)
        if pack.get("final_speaking"):
            speaking_tasks.append(pack["final_speaking"])
        for payload in speaking_tasks:
            SpeakingTask.objects.update_or_create(slug=payload["task_slug"], defaults={
                "lesson": lesson, "title_fa": payload["title_fa"], "prompt_fa": payload["task_fa"],
                "prompt_de": payload["model_de"], "checklist": payload["checklist_fa"],
            })
        self.stdout.write(self.style.SUCCESS(
            f"Lektion {pack['lektion']['number']} seed شد: "
            f"درس {'جدید' if result.created else 'موجود'}، {result.created_exercises} تمرین جدید، "
            f"{beat_report['nights']} شب، {beat_report['beats']} بیت، "
            f"{media_report['created']} رسانهٔ جدید، {media_report['updated']} به‌روزرسانی."
        ))
        if missing:
            self.stdout.write(self.style.WARNING("⚠ فایل غایب (status=processing): " + "، ".join(missing)))

    def _reserve_exercise_orders(self, slug, exercises):
        # Keep bank links for old revisions and sessions. A newly authored
        # exercise may ask for an order already taken by an archived item.
        existing = {
            (source, kind, skill): order
            for source, kind, skill, order in LessonExercise.objects.filter(lesson__slug=slug)
            .values_list("exercise__source", "exercise__kind", "exercise__skill", "order")
        }
        if not existing:
            return exercises
        taken = set(existing.values())
        overflow = max(max(taken), max((item.get("order", 0) for item in exercises), default=0)) + 1
        planned = []
        for item in exercises:
            identifier = (f"{SOURCE_PREFIX}:{item['key']}", item["kind"], item["skill"])
            order = item.get("order", 0)
            if identifier in existing:
                order = existing[identifier]
            elif order in taken:
                order = overflow
                overflow += 1
            planned.append({**item, "order": order})
            taken.add(order)
        return planned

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
                    if field in {"transcript_de", "transcript_source"} and not value:
                        continue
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
                    "homework": night_pack.get("homework") or [],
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
