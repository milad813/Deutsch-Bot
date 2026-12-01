"""Link textbook word-list chapters to app lessons and make them reviewable.

The app's 12 lessons and the book's 12 chapters are not in the same order, so
the mapping is explicit and reviewed here. A chapter may feed more than one
lesson (e.g. "Meine Stadt, meine Wohnung" → housing + city). Only
``role="review"`` links with order ≥ 1000 are written, so the authored
``role="target"`` vocabulary is never touched.
"""
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.content.models import LessonVocabulary, VocabularyBook
from apps.curriculum.levels import get_profile
from apps.curriculum.models import Lesson

REVIEW_ORDER_BASE = 1000

CHAPTER_TO_LESSONS: dict[int, tuple[str, ...]] = {
    1: ("stell-dich-vor", "zahlen-und-buchstabieren"),
    2: ("meine-familie",),
    3: ("essen-und-trinken", "kaufen-und-preise"),
    4: ("arbeit-und-alltag",),
    5: ("zeit-und-termine",),
    6: ("wohnen-und-zimmer", "stadt-und-weg"),
    7: ("stadt-und-weg", "zeit-und-termine"),
    8: ("verkehr-und-fahrkarten",),
    9: ("nachricht-und-anfrage",),
    10: ("verkehr-und-fahrkarten", "stadt-und-weg"),
    11: ("gesundheit-basics",),
    12: ("arbeit-und-alltag",),
}


class Command(BaseCommand):
    help = "Link Starten Wir chapters to lessons and schedule their words for review."

    def add_arguments(self, parser):
        parser.add_argument("--book")
        parser.add_argument("--level", default="A1")
        parser.add_argument("--dry-run", action="store_true", help="Report without writing.")
        parser.add_argument("--unlink", action="store_true", help="Remove review links and chapter links.")
        parser.add_argument("--per-lesson", type=int, default=None, help="Cap words per chapter/lesson.")

    @transaction.atomic
    def handle(self, *args, **options):
        dry_run = options["dry_run"]
        profile = get_profile(options.get("level") or "A1")
        book_slug = options.get("book") or profile.course_slug
        book = VocabularyBook.objects.filter(slug=book_slug).first()
        if book is None:
            raise CommandError(f"واژه‌نامهٔ «{book_slug}» پیدا نشد؛ اول import_vocabulary_csv را اجرا کن.")

        if profile.level == "A1":
            chapter_map = CHAPTER_TO_LESSONS
        else:
            chapter_map = {
                lesson.unit.order: (lesson.slug,)
                for lesson in Lesson.objects.filter(unit__course__slug=profile.course_slug).select_related("unit")
            }

        mapped_slugs = {slug for slugs in chapter_map.values() for slug in slugs}

        if options["unlink"]:
            links = LessonVocabulary.objects.filter(
                lesson__slug__in=mapped_slugs, role=LessonVocabulary.ROLE_REVIEW, order__gte=REVIEW_ORDER_BASE
            )
            count = links.count()
            if not dry_run:
                links.delete()
                book.chapters.update(lesson=None)
            self.stdout.write(f"unlinked review links: {0 if dry_run else count} (dry_run={dry_run})")
            return

        chapters = {chapter.order: chapter for chapter in book.chapters.all()}
        lessons = {lesson.slug: lesson for lesson in Lesson.objects.filter(slug__in=mapped_slugs)}
        links_created = 0
        chapters_linked = 0
        missing_lessons = sorted(mapped_slugs - set(lessons))

        for order, slugs in chapter_map.items():
            chapter = chapters.get(order)
            if chapter is None:
                self.stderr.write(f"  · فصل {order}: در واژه‌نامه نیست")
                continue
            target_lessons = [lessons[slug] for slug in slugs if slug in lessons]
            if not target_lessons:
                continue
            if not dry_run and chapter.lesson_id != target_lessons[0].id:
                chapter.lesson = target_lessons[0]
                chapter.save(update_fields=["lesson"])
            chapters_linked += 1
            entries = chapter.entries.order_by("order")
            if options["per_lesson"] is not None:
                entries = entries[: options["per_lesson"]]
            for lesson in target_lessons:
                for entry in entries:
                    if not (entry.lexeme_id or entry.phrase_id):
                        continue
                    link_order = REVIEW_ORDER_BASE + chapter.order * 1000 + entry.order
                    if dry_run:
                        if not LessonVocabulary.objects.filter(lesson=lesson, order=link_order).exists():
                            links_created += 1
                        continue
                    _, created = LessonVocabulary.objects.get_or_create(
                        lesson=lesson,
                        order=link_order,
                        defaults={
                            "role": LessonVocabulary.ROLE_REVIEW,
                            "lexeme_id": entry.lexeme_id,
                            "phrase_id": entry.phrase_id,
                        },
                    )
                    links_created += 1 if created else 0

        if missing_lessons:
            self.stderr.write("  · درس‌های غایب (seed نشده‌اند): " + ", ".join(missing_lessons))
        prefix = "would create" if dry_run else "created"
        self.stdout.write(
            self.style.SUCCESS(
                f"{prefix} {links_created} review link(s) across {chapters_linked} chapter(s); dry_run={dry_run}"
            )
        )
