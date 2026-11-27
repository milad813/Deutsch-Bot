"""Import reviewed German transcripts for audio MediaAssets (idempotent)."""
import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from apps.content.models import MediaAsset

ALLOWED_SOURCES = {"book", "manual", "ocr_reviewed"}
MAX_TRANSCRIPT = 8000


class Command(BaseCommand):
    help = "ثبت رونوشت بازبینی‌شده برای ترک‌های صوتی از یک فایل JSON"

    def add_arguments(self, parser):
        parser.add_argument("--path", required=True, help="مسیر JSON رونوشت‌ها")
        parser.add_argument("--dry-run", action="store_true", help="فقط اعتبارسنجی و گزارش")

    def handle(self, *args, **options):
        path = Path(options["path"])
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except OSError as exc:
            raise CommandError(f"خواندن فایل ممکن نشد: {exc}") from None
        except json.JSONDecodeError as exc:
            raise CommandError(f"JSON معتبر نیست: {exc}") from None

        entries = raw.get("transcripts") if isinstance(raw, dict) else raw
        if not isinstance(entries, list) or not entries:
            raise CommandError("فایل باید فهرست غیرخالی transcripts داشته باشد.")

        errors: list[str] = []
        valid: list[tuple[MediaAsset, str, str]] = []
        seen: set[str] = set()
        for index, item in enumerate(entries):
            where = f"ترکیب {index + 1}"
            if not isinstance(item, dict):
                errors.append(f"{where}: باید شیء باشد.")
                continue
            ref = str(item.get("source_ref") or "").strip()
            text = str(item.get("transcript_de") or "").strip()
            source = str(item.get("transcript_source") or "").strip()
            if not ref:
                errors.append(f"{where}: source_ref لازم است.")
                continue
            if ref in seen:
                errors.append(f"{where}: source_ref تکراری «{ref}».")
                continue
            seen.add(ref)
            if source not in ALLOWED_SOURCES:
                errors.append(f"{where}: transcript_source باید یکی از {sorted(ALLOWED_SOURCES)} باشد.")
                continue
            if not text:
                errors.append(f"{where}: رونوشت خالی است.")
                continue
            if len(text) > MAX_TRANSCRIPT:
                errors.append(f"{where}: رونوشت بیش از {MAX_TRANSCRIPT} نویسه است.")
                continue
            asset = MediaAsset.objects.filter(source_ref=ref).order_by("created_at").first()
            if asset is None:
                errors.append(f"{where}: رسانه «{ref}» پیدا نشد.")
                continue
            if asset.kind != MediaAsset.Kind.AUDIO:
                errors.append(f"{where}: «{ref}» صوتی نیست.")
                continue
            valid.append((asset, text, source))

        if errors:
            for error in errors:
                self.stderr.write(self.style.ERROR(f"✗ {error}"))
            raise CommandError(f"{len(errors)} خطا؛ هیچ تغییری اعمال نشد.")

        if options["dry_run"]:
            self.stdout.write(self.style.SUCCESS(
                f"dry-run: {len(valid)} رونوشت آمادهٔ ثبت است."
            ))
            return

        for asset, text, source in valid:
            asset.transcript_de = text
            asset.transcript_source = source
            asset.save(update_fields=["transcript_de", "transcript_source"])
        self.stdout.write(self.style.SUCCESS(f"{len(valid)} رونوشت ثبت شد."))
