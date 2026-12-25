"""Import the Starten Wir A1 word list from CSV into the vocabulary bank.

The CSV is the authoring source of truth for the learner-facing word list.
Every run rebuilds the ``VocabularyBook`` (chapters + entries) from the file
while reusing structured ``Lexeme``/``Phrase`` rows so future practice and
review can target the same content.

Use ``--clear-curriculum-vocabulary`` once when replacing previously seeded
demo vocabulary: it removes old lesson vocabulary and any review cards whose
target disappears, preserving session history by detaching the protected
activity links first.

Usage:
    python manage.py import_vocabulary_csv
    python manage.py import_vocabulary_csv data/startenA1Final.csv --clear-curriculum-vocabulary
"""
import csv
import re
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import Q

from apps.content.a2_collocations import A2_COLLOCATIONS
from apps.content.importer import chapter_titles_fa
from apps.content.models import (
    Example,
    LessonVocabulary,
    Lexeme,
    PartOfSpeech,
    Phrase,
    Sense,
    VocabularyBook,
    VocabularyChapter,
    VocabularyEntry,
    WordForm,
)
from apps.content.parsing import POS_MAP, parse_article, parse_verb_forms
from apps.content.vocabulary_refresh import VocabularyRefreshError, refresh_a1
from apps.curriculum.models import CEFRLevel, ContentStatus
from apps.learning.models import SessionActivity
from apps.mistakes.models import ErrorInstance
from apps.reviews.models import ReviewCard, ReviewTargetType

DEFAULT_CSV = Path(settings.BASE_DIR) / "data" / "startenA1Final.csv"
DEFAULT_SLUGS = {"A1": "starten-wir-a1", "A2": "starten-wir-a2", "B1": "starten-wir-b1"}
DEFAULT_TITLES = {
    "A1": "Starten Wir A1 — واژه‌نامهٔ من",
    "A2": "Starten Wir A2 — واژه‌نامهٔ من",
    "B1": "Starten Wir B1 — واژه‌نامهٔ من",
}

class Command(BaseCommand):
    help = "ورود کامل لیست واژه‌های Starten Wir A1 از CSV و ساخت واژه‌نامه"

    def add_arguments(self, parser):
        parser.add_argument("csv_path", nargs="?", default=str(DEFAULT_CSV), help="مسیر فایل CSV")
        parser.add_argument(
            "--book-slug",
            default="",
            help="شناسهٔ کتاب واژه‌نامه (پیش‌فرض بر اساس سطح)",
        )
        parser.add_argument(
            "--level",
            default=CEFRLevel.A1,
            choices=CEFRLevel.values,
            help="سطح واژه‌نامه",
        )
        parser.add_argument("--title", default="", help="عنوان نمایشی کتاب")
        parser.add_argument("--source", default="", help="منبع محتوا")
        parser.add_argument(
            "--clear-curriculum-vocabulary",
            action="store_true",
            help="حذف واژه‌های نمایشی قبلی درس‌ها و کارت‌های مرور وابسته پیش از ورود",
        )
        parser.add_argument(
            "--keep-bank",
            action="store_true",
            help="واژه‌نامهٔ فعلی را حذف نکن (فقط به‌روزرسانی)",
        )
        parser.add_argument(
            "--refresh-a1", action="store_true",
            help="اصلاح نسخهٔ موجود واژه‌نامهٔ A1 با حفظ شناسه‌ها و سابقهٔ مرور",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="فقط گزارش بده؛ هیچ واژه/کارت/اتصالی حذف یا ساخته نشود",
        )

    def handle(self, *args, **options):
        path = Path(options["csv_path"])
        if not path.exists():
            raise CommandError(f"فایل CSV پیدا نشد: {path}")

        rows = self._read_rows(path)
        self.stdout.write(f"خوانده شد: {len(rows)} ردیف از {path}")

        level = options["level"]
        slug = options["book_slug"] or DEFAULT_SLUGS.get(level, f"starten-wir-{level.lower()}")
        title = options["title"] or DEFAULT_TITLES.get(level, f"Starten Wir {level} — واژه‌نامهٔ من")
        source = options["source"] or slug

        row_levels = {row.get("level", "") for row in rows}
        if row_levels - {level}:
            raise CommandError(
                f"سطح ردیف‌های CSV ({', '.join(sorted(row_levels))}) با --level {level} نمی‌خواند."
            )
        if slug == DEFAULT_SLUGS["A2"]:
            for row in rows:
                collocation = A2_COLLOCATIONS.get((row["lesson_number"], row["german"]))
                fields = ("collocation_de", "collocation_fa", "collocation_en")
                if collocation and row["word_type"] == "Verb" and not any(row[field] for field in fields):
                    row.update(zip(fields, collocation))
        existing = VocabularyBook.objects.filter(slug=slug).first()
        if existing is not None and existing.level != level:
            raise CommandError(f"کتاب «{slug}» با سطح {existing.level} وجود دارد؛ سطح ناسازگار است.")

        if options["refresh_a1"]:
            if slug != DEFAULT_SLUGS["A1"] or path.resolve() != DEFAULT_CSV.resolve() or options["clear_curriculum_vocabulary"]:
                raise CommandError("--refresh-a1 فقط با فایل رسمی و کتاب پیش‌فرض A1 قابل استفاده است.")
            if existing is not None:
                try:
                    count = refresh_a1(existing, rows, dry_run=options["dry_run"])
                except VocabularyRefreshError as exc:
                    raise CommandError(str(exc)) from exc
                self.stdout.write(f"اصلاح واژه‌نامهٔ A1: {count} ردیف" + (" (dry-run)" if options["dry_run"] else ""))
                return

        if options["dry_run"]:
            self.stdout.write(
                "DRY RUN — بدون تغییر. "
                f"واژه: {Lexeme.objects.count()}، عبارت: {Phrase.objects.count()}، "
                f"اتصال درس: {LessonVocabulary.objects.count()}، کارت مرور: {ReviewCard.objects.count()}"
            )
            return

        with transaction.atomic():
            if options["clear_curriculum_vocabulary"]:
                if VocabularyBook.objects.exclude(slug=slug).exists():
                    raise CommandError(
                        "--clear-curriculum-vocabulary فقط وقتی مجاز است که کتاب دیگری وجود نداشته باشد."
                    )
                report = self._clear_legacy_content(slug)
                self.stdout.write(
                    "پاک‌سازی واژه‌های قبلی: "
                    f"{report['lexemes']} واژه، {report['phrases']} عبارت، "
                    f"{report['links']} اتصال درس، {report['cards']} کارت مرور"
                )
            if not options["keep_bank"]:
                VocabularyBook.objects.filter(slug=slug).delete()

            book, _ = VocabularyBook.objects.update_or_create(
                slug=slug,
                defaults={"title": title, "level": level, "source": source},
            )
            counters = self._import_rows(book, rows, level=level, source=source)

        self.stdout.write(
            self.style.SUCCESS(
                "واژه‌نامه ساخته شد: "
                f"{counters['chapters']} درس، {counters['entries']} واژه، "
                f"{counters['lexemes']} مدخل واژگانی، {counters['phrases']} عبارت، "
                f"{counters['examples']} مثال."
            )
        )

    def _read_rows(self, path: Path) -> list[dict]:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            required = {"level", "lesson_number", "lesson_title", "german", "word_type", "persian"}
            optional = {
                "article", "plural", "verb_forms", "english", "example_de", "example_fa",
                "collocation_de", "collocation_fa", "example_en", "collocation_en",
            }
            missing = required - set(reader.fieldnames or [])
            if missing:
                raise CommandError(f"ستون‌های لازم در CSV نیست: {', '.join(sorted(missing))}")
            rows = []
            chapter_titles = {}
            for raw in reader:
                if None in raw:
                    raise CommandError(f"ردیف {reader.line_num}: تعداد ستون‌های CSV بیشتر از سربرگ است.")
                row = {key: (raw.get(key) or "").strip() for key in required | optional}
                if not row["german"]:
                    continue
                try:
                    number = int(row["lesson_number"])
                    if number < 1:
                        raise ValueError
                except ValueError as exc:
                    raise CommandError(f"ردیف {reader.line_num}: شمارهٔ درس باید عدد مثبت باشد.") from exc
                title = chapter_titles.setdefault(number, row["lesson_title"])
                if title != row["lesson_title"]:
                    raise CommandError(f"ردیف {reader.line_num}: عنوان درس {number} یکسان نیست.")
                row["lesson_number"] = number
                rows.append(row)
            if not rows:
                raise CommandError("فایل CSV هیچ ردیف واژه‌ای ندارد.")
            return rows

    def _clear_legacy_content(self, slug: str) -> dict:
        sense_ids = set(Sense.objects.values_list("id", flat=True))
        phrase_ids = set(Phrase.objects.values_list("id", flat=True))

        # PROTECT links keep old sessions readable after their content is replaced.
        SessionActivity.objects.filter(lexeme__isnull=False).update(lexeme=None)
        SessionActivity.objects.filter(phrase__isnull=False).update(phrase=None)

        cards = ReviewCard.objects.filter(
            Q(target_type=ReviewTargetType.SENSE, target_id__in=sense_ids)
            | Q(target_type=ReviewTargetType.PHRASE, target_id__in=phrase_ids)
        )
        card_count = cards.count()
        cards.delete()

        ErrorInstance.objects.filter(target_type="sense", target_id__in=sense_ids).update(
            target_type="", target_id=None
        )
        ErrorInstance.objects.filter(target_type="phrase", target_id__in=phrase_ids).update(
            target_type="", target_id=None
        )

        link_count = LessonVocabulary.objects.count()
        LessonVocabulary.objects.all().delete()
        lexeme_count = Lexeme.objects.count()
        phrase_count = Phrase.objects.count()
        Lexeme.objects.all().delete()
        Phrase.objects.all().delete()
        VocabularyBook.objects.filter(slug=slug).delete()

        return {
            "lexemes": lexeme_count,
            "phrases": phrase_count,
            "links": link_count,
            "cards": card_count,
        }

    def _import_rows(self, book: VocabularyBook, rows: list[dict], *, level: str, source: str) -> dict:
        chapters: dict[tuple[int, str], VocabularyChapter] = {}
        orders: dict[tuple[int, str], int] = {}
        counters = {"chapters": 0, "entries": 0, "lexemes": 0, "phrases": 0, "examples": 0}

        for row in rows:
            chapter_key = (row["lesson_number"], row["lesson_title"])
            chapter = chapters.get(chapter_key)
            if chapter is None:
                chapter, _ = VocabularyChapter.objects.update_or_create(
                    book=book,
                    order=row["lesson_number"],
                    defaults={
                        "title_de": row["lesson_title"],
                        "title_fa": chapter_titles_fa(level).get(row["lesson_number"], row["lesson_title"]),
                    },
                )
                chapters[chapter_key] = chapter
                orders[chapter_key] = 0
                counters["chapters"] += 1
            orders[chapter_key] += 1

            word_type = row["word_type"]
            pos = POS_MAP.get(word_type, PartOfSpeech.OTHER)
            article = parse_article(row["article"], word_type=word_type, plural=row["plural"])

            lexeme = None
            phrase = None
            sense = None

            if pos == PartOfSpeech.PHRASE:
                phrase, created = Phrase.objects.get_or_create(
                    surface=row["german"],
                    defaults={
                        "meaning_fa": row["persian"],
                        "meaning_en": row["english"],
                        "level": level,
                        "note_fa": "",
                        "source": source,
                        "status": ContentStatus.PUBLISHED,
                    },
                )
                if not created:
                    phrase.meaning_fa = row["persian"]
                    phrase.meaning_en = row["english"]
                    phrase.status = ContentStatus.PUBLISHED
                    phrase.save(update_fields=["meaning_fa", "meaning_en", "status"])
                counters["phrases"] += int(created)
            else:
                lexeme, created = Lexeme.objects.get_or_create(
                    base_form=row["german"],
                    part_of_speech=pos,
                    defaults={
                        "article": article,
                        "plural_form": row["plural"],
                        "level": level,
                        "source": source,
                        "status": ContentStatus.PUBLISHED,
                    },
                )
                if not created:
                    changed = []
                    if article and lexeme.article != article:
                        lexeme.article = article
                        changed.append("article")
                    if row["plural"] and lexeme.plural_form != row["plural"]:
                        lexeme.plural_form = row["plural"]
                        changed.append("plural_form")
                    if changed:
                        lexeme.save(update_fields=changed)
                counters["lexemes"] += int(created)
                for surface, form_label in parse_verb_forms(row["verb_forms"]):
                    WordForm.objects.get_or_create(
                        lexeme=lexeme,
                        surface=surface,
                        defaults={"features": {"schema_version": 1, "gram": {"form": form_label, "raw": surface}}},
                    )
                senses = Sense.objects.filter(lexeme=lexeme, meaning_fa=row["persian"])
                sense = senses.order_by("created_at", "pk").first()
                if sense is None:
                    sense = senses.create(
                        lexeme=lexeme, meaning_fa=row["persian"], meaning_en=row["english"],
                        topic=row["lesson_title"], contextual_note_fa=row["collocation_fa"],
                        status=ContentStatus.PUBLISHED,
                    )
                elif row["english"] and sense.meaning_en != row["english"]:
                    sense.meaning_en = row["english"]
                    sense.save(update_fields=["meaning_en"])
                if row["example_de"]:
                    example = Example.objects.filter(sense=sense, is_canonical=True).first()
                    if example is None:
                        example = Example.objects.filter(sense=sense, text_de=row["example_de"]).first()
                    if example is None:
                        Example.objects.create(
                            sense=sense, text_de=row["example_de"], text_fa=row["example_fa"],
                            text_en=row["example_en"], is_canonical=True, source=source,
                        )
                        counters["examples"] += 1
                    else:
                        changed = []
                        for field, value in (
                            ("text_de", row["example_de"]), ("text_fa", row["example_fa"]),
                            ("text_en", row["example_en"]),
                        ):
                            if getattr(example, field) != value:
                                setattr(example, field, value)
                                changed.append(field)
                        if not example.is_canonical:
                            example.is_canonical = True
                            changed.append("is_canonical")
                        if changed:
                            example.save(update_fields=changed)
                        sense.examples.exclude(pk=example.pk).filter(is_canonical=True).update(is_canonical=False)

            VocabularyEntry.objects.update_or_create(
                chapter=chapter,
                order=orders[chapter_key],
                defaults={
                    "lexeme": lexeme,
                    "phrase": phrase,
                    "sense": sense,
                    "german": row["german"],
                    "word_type": word_type,
                    "article": article,
                    "plural": row["plural"],
                    "verb_forms": row["verb_forms"],
                    "meaning_fa": row["persian"],
                    "meaning_en": row["english"],
                    "example_de": row["example_de"],
                    "example_fa": row["example_fa"],
                    "example_en": row["example_en"],
                    "collocation_de": row["collocation_de"],
                    "collocation_fa": row["collocation_fa"],
                    "collocation_en": row["collocation_en"],
                },
            )
            counters["entries"] += 1

        return counters
