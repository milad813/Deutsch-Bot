"""CSV export for the shared vocabulary bank."""
import csv
import io

from .importer import CSV_COLUMNS


def _safe(value) -> str:
    text = "" if value is None else str(value)
    if text and text[0] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + text
    return text


def build_csv(entries) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(CSV_COLUMNS)
    for entry in entries:
        book = entry.chapter.book
        writer.writerow(
            [
                _safe(book.title),
                _safe(book.level),
                entry.chapter.order,
                _safe(entry.chapter.title_de),
                _safe(entry.article),
                _safe(entry.german),
                _safe(entry.word_type),
                _safe(entry.meaning_fa),
                _safe(entry.meaning_en),
                _safe(entry.plural),
                _safe(entry.verb_forms),
                _safe(entry.example_de),
                _safe(entry.example_fa),
                _safe(entry.collocation_de),
                _safe(entry.collocation_fa),
                _safe(entry.example_en),
                _safe(entry.collocation_en),
            ]
        )
    return buffer.getvalue()
