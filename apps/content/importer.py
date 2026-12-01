"""CSV import for the shared vocabulary bank (web UI and command).

Parsing is side-effect free and reports row numbers, so the upload page can
show a real preview before anything is written. The web import is *merge*
mode: existing rows are updated by ``(chapter, german)``, new rows are
appended, and rows missing from the file are never hidden automatically.
"""
import csv
import io
from dataclasses import dataclass, field

from django.db import transaction

from .models import VocabularyBook, VocabularyChapter, VocabularyEntry
from .services import save_entry

CSV_COLUMNS = [
    "book_name",
    "level",
    "lesson_number",
    "lesson_title",
    "article",
    "german",
    "word_type",
    "persian",
    "english",
    "plural",
    "verb_forms",
    "example_de",
    "example_fa",
    "collocation_de",
    "collocation_fa",
    "example_en",
    "collocation_en",
]

REQUIRED_COLUMNS = {"lesson_number", "lesson_title", "german", "word_type", "persian"}

CHAPTER_TITLES_FA = {
    1: "سلام و احوال‌پرسی",
    2: "آدم‌ها",
    3: "غذا و نوشیدنی",
    4: "زندگی من",
    5: "اوقات فراغت",
    6: "شهر و خانهٔ من",
    7: "چگونه، کجا و کِی؟",
    8: "در راه",
    9: "میان دوستان",
    10: "تجربه‌های تازه",
    11: "سلامتی و آمادگی",
    12: "شغل و زندگی",
}

CHAPTER_TITLES_FA_BY_LEVEL: dict[str, dict[int, str]] = {
    "A1": CHAPTER_TITLES_FA,
    "A2": {
        1: "آلمانی در جهان",
        2: "خوش‌تیپ بودن",
        3: "خانواده و دوستان",
        4: "خانهٔ تعطیلات",
        5: "نوش جان!",
        6: "مد و ترند",
        7: "مدرسه و شغل",
        8: "شادی و سلامت",
        9: "وقت آزاد",
        10: "این‌طوری خوش می‌گذرد!",
        11: "جهان در حال تغییر",
        12: "بریم تعطیلات!",
    },
    "B1": {
        1: "زبان‌های خارجی",
        2: "زوج‌ها، سریال‌ها و بیشتر",
        3: "زیبا به شکلی دیگر",
        4: "هوا، ورزش و هیجان",
        5: "زندگی و کار",
        6: "شهری و سبز",
        7: "قوی در زندگی",
        8: "فرصت‌ها و خطرها",
        9: "من دیگر رفتم!",
        10: "ارتباطات و رسانه",
        11: "همراه بودن",
        12: "بهترین دوستان",
    },
}


def chapter_titles_fa(level: str) -> dict[int, str]:
    return CHAPTER_TITLES_FA_BY_LEVEL.get(level, {})

MAX_ROWS = 2000
MAX_BYTES = 2 * 1024 * 1024
MAX_FIELD = 200


@dataclass
class ParseResult:
    rows: list[dict] = field(default_factory=list)
    errors: list[dict] = field(default_factory=list)
    warnings: list[dict] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


def decode_csv(raw: bytes) -> str:
    if len(raw) > MAX_BYTES:
        raise ValueError("حجم فایل بیش از ۲ مگابایت است.")
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("فایل باید UTF-8 باشد.") from exc


def parse_csv(text: str) -> ParseResult:
    result = ParseResult()
    reader = csv.DictReader(io.StringIO(text))
    missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
    if missing:
        result.errors.append(
            {"row": 1, "message": f"ستون‌های لازم نیست: {', '.join(sorted(missing))}"}
        )
        return result

    seen: set[tuple[int, str]] = set()
    for line_no, raw in enumerate(reader, start=2):
        row = {key: (value or "").strip() for key, value in raw.items() if key is not None}
        if not row.get("german") and not row.get("persian"):
            continue
        try:
            lesson_number = int(row.get("lesson_number", ""))
        except (TypeError, ValueError):
            result.errors.append({"row": line_no, "message": "شمارهٔ درس عدد نیست."})
            continue
        if lesson_number < 1:
            result.errors.append({"row": line_no, "message": "شمارهٔ درس باید مثبت باشد."})
            continue
        if not row.get("lesson_title"):
            result.errors.append({"row": line_no, "message": "عنوان درس خالی است."})
            continue
        for key in ("german", "persian", "word_type"):
            if not row.get(key):
                result.errors.append(
                    {"row": line_no, "message": f"مقدار «{key}» خالی است."}
                )
                break
        else:
            from .models import WORD_TYPE_FA

            if row["word_type"] not in WORD_TYPE_FA:
                result.errors.append(
                    {"row": line_no, "message": f"نوع واژه ناشناخته است: {row['word_type']}"}
                )
                continue
            too_long = [
                key for key in ("german", "persian", "english", "plural", "collocation_de", "collocation_en")
                if len(row.get(key, "")) > MAX_FIELD
            ]
            if too_long:
                result.errors.append(
                    {"row": line_no, "message": f"این ستون‌ها بیش از حد بلندند: {', '.join(too_long)}"}
                )
                continue
            key = (lesson_number, row["german"])
            if key in seen:
                result.warnings.append(
                    {"row": line_no, "message": f"«{row['german']}» در همین درس تکرار شده؛ ردیف آخر اعمال می‌شود."}
                )
            seen.add(key)
            row["lesson_number"] = lesson_number
            result.rows.append(row)
        if len(result.rows) > MAX_ROWS:
            result.errors.append({"row": line_no, "message": f"حداکثر {MAX_ROWS} ردیف مجاز است."})
            break
    return result


def plan_merge(book: VocabularyBook | None, rows: list[dict]) -> dict:
    if book is None:
        chapters = {}
        existing = set()
    else:
        chapters = {
            chapter.order: chapter
            for chapter in VocabularyChapter.objects.filter(book=book)
        }
        existing = set(
            VocabularyEntry.objects.filter(chapter__book=book).values_list(
                "chapter__order", "german"
            )
        )
    new = 0
    updated = 0
    chapter_orders = set()
    for row in rows:
        order = row["lesson_number"]
        chapter_orders.add(order)
        if (order, row["german"]) in existing:
            updated += 1
        else:
            new += 1
    return {
        "rows": len(rows),
        "new": new,
        "updated": updated,
        "chapters": len(chapter_orders),
        "known_chapters": len(chapters),
    }


@transaction.atomic
def apply_merge(book: VocabularyBook, rows: list[dict], *, link_lessons: bool = True) -> dict:
    chapters: dict[int, VocabularyChapter] = {}
    created = 0
    updated = 0
    for row in rows:
        order = row["lesson_number"]
        chapter = chapters.get(order)
        if chapter is None:
            chapter, _ = VocabularyChapter.objects.update_or_create(
                book=book,
                order=order,
                defaults={
                    "title_de": row["lesson_title"],
                    "title_fa": chapter_titles_fa(book.level).get(order, row["lesson_title"]),
                },
            )
            chapters[order] = chapter
        entry = VocabularyEntry.objects.filter(chapter=chapter, german=row["german"]).first()
        is_new = entry is None
        save_entry(
            entry=entry,
            chapter=chapter,
            german=row["german"],
            word_type=row["word_type"],
            meaning_fa=row["persian"],
            article=row.get("article", ""),
            plural=row.get("plural", ""),
            verb_forms=row.get("verb_forms", ""),
            meaning_en=row.get("english", ""),
            example_de=row.get("example_de", ""),
            example_fa=row.get("example_fa", ""),
            example_en=row.get("example_en", ""),
            collocation_de=row.get("collocation_de", ""),
            collocation_fa=row.get("collocation_fa", ""),
            collocation_en=row.get("collocation_en", ""),
            link_lesson=link_lessons,
        )
        created += int(is_new)
        updated += int(not is_new)
    return {"created": created, "updated": updated, "chapters": len(chapters)}
