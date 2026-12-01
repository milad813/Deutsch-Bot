"""Audit the seeded Starten-Wir course (content QA, no writes)."""
import json
from pathlib import Path

from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand

from apps.content.models import MediaAsset
from apps.curriculum.levels import get_profile
from apps.curriculum.models import ContentStatus, Lesson
from apps.exercises.models import Exercise
from apps.curriculum.content.tutorpack import SOURCE_PREFIX, FORBIDDEN_PAYLOAD_KEYS


class Command(BaseCommand):
    help = "گزارش پوشش محتوا و سلامت مسیر Starten-Wir"

    def add_arguments(self, parser):
        parser.add_argument("--level", default="A1", help="سطح دوره (A1/A2/B1)")
        parser.add_argument("--course-slug", help="اسلاگ دوره؛ پیش‌فرض از سطح")
        parser.add_argument("--json", action="store_true", help="خروجی JSON")
        parser.add_argument(
            "--strict-transcripts",
            action="store_true",
            help="خطا اگر ترک صوتی رونوشت نداشته باشد",
        )
        parser.add_argument(
            "--transcripts-out",
            help="نوشتن worklist مارک‌داون از ترک‌های بدون رونوشت در این مسیر",
        )
        parser.add_argument(
            "--transcripts-template",
            help="نوشتن قالب JSON خالی برای manage.py import_transcripts",
        )

    def handle(self, *args, **options):
        profile = get_profile(options.get("level") or "A1")
        course_slug = options.get("course_slug") or profile.course_slug
        lessons = (
            Lesson.objects.filter(status=ContentStatus.PUBLISHED, unit__course__slug=course_slug)
            .prefetch_related("nights__beats")
            .order_by("unit__order")
        )
        errors: list[str] = []
        warnings: list[str] = []
        pending_transcripts: list[str] = []
        missing_files: list[str] = []
        report = []
        totals = {"nights": 0, "beats": 0, "exercises": 0, "media": 0, "audio": 0}

        for lesson in lessons:
            nights = list(lesson.nights.all())
            if len(nights) != 5:
                errors.append(f"{lesson.slug}: تعداد شب‌ها {len(nights)} است، نه ۵.")
            exercise_count = lesson.exercises.count()
            refs: set[str] = set()
            beats_total = 0
            for night in nights:
                beats = list(night.beats.all())
                beats_total += len(beats)
                if not beats:
                    errors.append(f"{lesson.slug} شب {night.number}: بیت ندارد.")
                for beat in beats:
                    if beat.beat_type in {"drill", "production", "assessment"} and not beat.exercise_keys:
                        errors.append(
                            f"{lesson.slug} شب {night.number} بیت {beat.stable_key}: exercise_key ندارد."
                        )
                    if beat.beat_type == "teach":
                        payload = beat.payload or {}
                        if not payload.get("title_fa") or not payload.get("body_fa"):
                            errors.append(
                                f"{lesson.slug} شب {night.number} بیت {beat.stable_key}: teach ناقص است."
                            )
                    for key in _forbidden_keys(beat.payload or {}):
                        errors.append(
                            f"{lesson.slug} بیت {beat.stable_key}: کلید کلید-پاسخ «{key}» در payload."
                        )
                    for source in beat.exercise_keys:
                        if not Exercise.objects.filter(source=source).exists():
                            errors.append(f"{lesson.slug} بیت {beat.stable_key}: تمرین {source} غایب است.")
                        else:
                            revision = (
                                Exercise.objects.get(source=source).published_revision
                            )
                            if revision is not None and (revision.prompt or {}).get("media_ref"):
                                refs.add(revision.prompt["media_ref"])
                    refs.update(beat.media_refs or [])
            media = list(MediaAsset.objects.filter(source_ref__in=refs)) if refs else []
            audio = [asset for asset in media if asset.kind == MediaAsset.Kind.AUDIO]
            lesson_pending = [
                asset.source_ref for asset in audio if not (asset.transcript_de or "").strip()
            ]
            lesson_missing = [
                asset.source_ref for asset in media if not default_storage.exists(asset.file.name)
            ]
            pending_transcripts.extend(lesson_pending)
            missing_files.extend(lesson_missing)
            report.append(
                {
                    "lesson": lesson.slug,
                    "number": lesson.unit.order,
                    "nights": len(nights),
                    "beats": beats_total,
                    "exercises": exercise_count,
                    "media": len(media),
                    "audio": len(audio),
                    "pending_transcripts": lesson_pending,
                    "missing_files": lesson_missing,
                }
            )
            totals["nights"] += len(nights)
            totals["beats"] += beats_total
            totals["exercises"] += exercise_count
            totals["media"] += len(media)
            totals["audio"] += len(audio)

        if missing_files:
            errors.append(f"{len(missing_files)} فایل رسانه روی دیسک موجود نیست.")
        if options["strict_transcripts"] and pending_transcripts:
            errors.append(f"{len(pending_transcripts)} ترک صوتی رونوشت ندارد.")
        elif pending_transcripts:
            warnings.append(f"{len(pending_transcripts)} ترک صوتی رونوشت ندارد (pending).")

        payload = {
            "lessons": report,
            "totals": totals,
            "pending_transcripts": pending_transcripts,
            "missing_files": missing_files,
            "errors": errors,
            "warnings": warnings,
        }
        if options["json"]:
            self.stdout.write(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            for row in report:
                self.stdout.write(
                    f"L{row['number']:02d} · {row['nights']} شب · {row['beats']} بیت · "
                    f"{row['exercises']} تمرین · {row['media']} رسانه · "
                    f"{len(row['pending_transcripts'])} رونوشت pending · "
                    f"{len(row['missing_files'])} فایل غایب"
                )
            self.stdout.write(
                self.style.SUCCESS(
                    f"جمع: {totals['nights']} شب · {totals['beats']} بیت · "
                    f"{totals['exercises']} تمرین · {totals['media']} رسانه "
                    f"({totals['audio']} صدا)."
                )
            )
            for warning in warnings:
                self.stdout.write(self.style.WARNING(f"⚠ {warning}"))
            for error in errors:
                self.stderr.write(self.style.ERROR(f"✗ {error}"))
        if options["transcripts_out"]:
            out = Path(options["transcripts_out"])
            assets = MediaAsset.objects.filter(source_ref__in=pending_transcripts).order_by("source_ref")
            lines = [
                f"# Transcript worklist — Starten Wir {profile.level}",
                "",
                "برای هر ترک: گوش بده، رونوشت آلمانی را با کتاب/رونوشت رسمی تطبیق بده و سپس در MediaAsset ثبت کن.",
                "هیچ ترک را بدون گوش‌دادن «book» علامت نزن.",
                "",
            ]
            for asset in assets:
                lines.append(
                    f"- [ ] `{asset.source_ref}` — {asset.book_ref or '—'} — `{asset.file.name}`"
                )
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text("\n".join(lines) + "\n", encoding="utf-8")
            self.stdout.write(self.style.SUCCESS(f"worklist نوشته شد: {out} ({assets.count()} ترک)"))

        if options["transcripts_template"]:
            out = Path(options["transcripts_template"])
            assets = MediaAsset.objects.filter(source_ref__in=pending_transcripts).order_by("source_ref")
            payload = {
                "_note": "transcript_de را پر کن و transcript_source را book/manual/ocr_reviewed بگذار؛ خالی‌ها رد می‌شوند.",
                "transcripts": [
                    {
                        "source_ref": asset.source_ref,
                        "transcript_de": "",
                        "transcript_source": "",
                    }
                    for asset in assets
                ],
            }
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            self.stdout.write(self.style.SUCCESS(f"قالب رونوشت نوشته شد: {out} ({assets.count()} ترک)"))

        if errors:
            raise SystemExit(1)


def _forbidden_keys(value, prefix=""):
    if isinstance(value, dict):
        for key, child in value.items():
            if key in FORBIDDEN_PAYLOAD_KEYS:
                yield f"{prefix}{key}"
            yield from _forbidden_keys(child, f"{prefix}{key}.")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from _forbidden_keys(child, f"{prefix}[{index}].")
