"""Assign the full Starten Wir A1 CSV word list to the 60 nights.

The vocabulary bank is imported by ``import_vocabulary_csv``; this command
links every CSV word to its Lektion and distributes it over five nights.
The first eight words of a night that appear in that night's teach card are
core (recognition + production cards); the rest are recognition-only.
"""
import csv
import json
import re
import unicodedata
from pathlib import Path

from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.content.management.commands.import_vocabulary_csv import DEFAULT_CSV, POS_MAP
from apps.content.models import LessonVocabulary, Lexeme, PartOfSpeech, Phrase, VocabularyBook
from apps.content.parsing import parse_article
from apps.curriculum.levels import get_profile
from apps.curriculum.models import Lesson, LessonBeat
from apps.reviews.models import ReviewCard, ReviewDirection, ReviewTargetType

NIGHTS = 5


class Command(BaseCommand):
    help = "توزیع واژه‌های CSV روی پنج شب هر Lektion (هسته + تشخیصی)"

    def add_arguments(self, parser):
        parser.add_argument("csv_path", nargs="?", default=str(DEFAULT_CSV))
        parser.add_argument("--level", default="A1")
        parser.add_argument("--course-slug")
        parser.add_argument("--dry-run", action="store_true")
        parser.add_argument("--clear-cards", action="store_true", help="حذف کارت‌های تولیدی واژه‌های تشخیصی")

    def handle(self, *args, **options):
        try:
            profile = get_profile(options.get("level") or "A1")
        except ValueError as exc:
            raise CommandError(str(exc)) from None
        self.course_slug = options.get("course_slug") or profile.course_slug
        path = Path(options["csv_path"])
        if not path.exists():
            raise CommandError(f"فایل CSV پیدا نشد: {path}")
        rows = self._read_rows(path)
        lessons = {
            lesson.unit.order: lesson
            for lesson in Lesson.objects.filter(unit__course__slug=self.course_slug)
            .select_related("unit")
            .order_by("unit__order")
        }
        if not lessons:
            raise CommandError("Lektionهای دوره پیدا نشد؛ اول پک‌ها را seed کن.")
        if not options["dry_run"] and not VocabularyBook.objects.filter(slug=self.course_slug).exists():
            call_command("import_vocabulary_csv", str(path), level=profile.level, stdout=self.stdout)
        grouped: dict[int, list[dict]] = {}
        for row in rows:
            grouped.setdefault(row["lesson_number"], []).append(row)

        report = []
        for lesson_number, lesson_rows in sorted(grouped.items()):
            lesson = lessons.get(lesson_number)
            if lesson is None:
                report.append((lesson_number, 0, 0, "Lektion پیدا نشد"))
                continue
            assignments = self._assign_rows(lesson, lesson_rows)
            links = []
            for night in range(1, NIGHTS + 1):
                for row, role in assignments[night]:
                    lexeme, phrase = self._target(row)
                    if lexeme is None and phrase is None:
                        continue
                    links.append(
                        LessonVocabulary(
                            lesson=lesson,
                            lexeme=lexeme,
                            phrase=phrase,
                            role=role,
                            night_number=night,
                            order=len(links) + 1,
                        )
                    )
            core_count = sum(1 for link in links if link.role == LessonVocabulary.ROLE_TARGET)
            report.append((lesson_number, len(links), core_count, ""))
            if not options["dry_run"]:
                with transaction.atomic():
                    LessonVocabulary.objects.filter(lesson=lesson).delete()
                    LessonVocabulary.objects.bulk_create(links)
                    if options["clear_cards"]:
                        self._clear_recognition_production(links)

        for lesson_number, total, core, note in report:
            suffix = f" — {note}" if note else ""
            self.stdout.write(
                f"Lektion {lesson_number}: {total} واژه، {core} هسته، "
                f"{total - core} تشخیصی{suffix}"
            )
        if options["dry_run"]:
            self.stdout.write(self.style.WARNING("DRY RUN — هیچ تغییری ذخیره نشد."))

    def _read_rows(self, path: Path) -> list[dict]:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            required = {"lesson_number", "german", "word_type", "persian"}
            missing = required - set(reader.fieldnames or [])
            if missing:
                raise CommandError(f"ستون‌های لازم در CSV نیست: {', '.join(sorted(missing))}")
            rows = []
            for row in reader:
                if not (row.get("german") or "").strip():
                    continue
                row = {key: (value or "").strip() for key, value in row.items()}
                row["lesson_number"] = int(row["lesson_number"])
                rows.append(row)
            return rows

    @staticmethod
    def _key(value) -> str:
        text = unicodedata.normalize("NFC", str(value or "")).casefold().replace("ß", "ss")
        text = re.sub(r"^(der|die|das)\s+", "", text.strip())
        text = re.sub(r"[^a-zäöü0-9 ]", " ", text)
        return re.sub(r"\s+", " ", text).strip()

    @classmethod
    def _contains(cls, key: str, corpus: str) -> bool:
        if not key or not corpus:
            return False
        return bool(re.search(rf"(?<!\w){re.escape(key)}(?!\w)", corpus))

    def _teach_words(self, lesson) -> dict[int, list[dict]]:
        result: dict[int, list[dict]] = {number: [] for number in range(1, NIGHTS + 1)}
        beats = LessonBeat.objects.filter(
            night__lesson=lesson,
            beat_type="teach",
        ).select_related("night")
        for beat in beats:
            for word in (beat.payload or {}).get("words") or []:
                if isinstance(word, dict) and str(word.get("de") or "").strip():
                    result.setdefault(beat.night.number, []).append(word)
        return result

    def _night_corpora(self, lesson) -> dict[int, str]:
        result: dict[int, str] = {number: "" for number in range(1, NIGHTS + 1)}
        beats = LessonBeat.objects.filter(night__lesson=lesson).select_related("night")
        for beat in beats:
            result[beat.night.number] += " " + json.dumps(beat.payload or {}, ensure_ascii=False)
        return {number: self._key(text) for number, text in result.items()}

    def _assign_rows(self, lesson, rows: list[dict]) -> dict[int, list[tuple[dict, str]]]:
        """Map CSV rows to the night whose teach card/text actually uses them.

        Teach-card words are authoritative. Remaining words go to the first
        night whose content mentions them; words not mentioned anywhere are
        balanced across nights as recognition-only instead of being dumped
        into an arbitrary CSV-order bucket.
        """
        for index, row in enumerate(rows):
            row["_row_index"] = index
        key_to_rows: dict[str, list[dict]] = {}
        for row in rows:
            key = self._key(row["german"])
            if key:
                key_to_rows.setdefault(key, []).append(row)

        by_night: dict[int, list[tuple[dict, str]]] = {
            number: [] for number in range(1, NIGHTS + 1)
        }
        consumed: set[int] = set()
        for night, words in self._teach_words(lesson).items():
            for word in words:
                key = self._key(word.get("de"))
                candidate = next(
                    (row for row in key_to_rows.get(key, []) if row["_row_index"] not in consumed),
                    None,
                )
                if candidate is None:
                    continue
                role = (
                    LessonVocabulary.ROLE_RECOGNITION
                    if word.get("role") == "recognition"
                    else LessonVocabulary.ROLE_TARGET
                )
                by_night[night].append((candidate, role))
                consumed.add(candidate["_row_index"])

        corpora = self._night_corpora(lesson)
        for row in rows:
            if row["_row_index"] in consumed:
                continue
            key = self._key(row["german"])
            target_night = next(
                (number for number in range(1, NIGHTS + 1) if self._contains(key, corpora[number])),
                None,
            )
            if target_night is None:
                target_night = min(
                    range(1, NIGHTS + 1), key=lambda number: len(by_night[number])
                )
            by_night[target_night].append((row, LessonVocabulary.ROLE_RECOGNITION))
            consumed.add(row["_row_index"])
        return by_night


    def _target(self, row):
        pos = POS_MAP.get(row["word_type"], PartOfSpeech.OTHER)
        if pos == PartOfSpeech.PHRASE:
            phrase = Phrase.objects.filter(surface=row["german"]).first()
            return None, phrase
        lexemes = Lexeme.objects.filter(base_form=row["german"], part_of_speech=pos)
        article = parse_article(row.get("article") or "", word_type=row["word_type"], plural=row.get("plural") or "")
        if article:
            lexeme = lexemes.filter(article=article).first()
        else:
            lexeme = lexemes.first()
        return lexeme, None

    def _clear_recognition_production(self, links):
        sense_ids = [
            link.lexeme.senses.first().id
            for link in links
            if link.role == LessonVocabulary.ROLE_RECOGNITION
            and link.lexeme_id
            and link.lexeme.senses.exists()
        ]
        phrase_ids = [
            link.phrase_id
            for link in links
            if link.role == LessonVocabulary.ROLE_RECOGNITION and link.phrase_id
        ]
        ReviewCard.objects.filter(
            target_type=ReviewTargetType.SENSE,
            target_id__in=sense_ids,
            direction=ReviewDirection.PRODUCTION,
        ).delete()
