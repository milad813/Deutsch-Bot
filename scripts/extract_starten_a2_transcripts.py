"""Extract Starten-Wir A2 audio transcripts (Kursbuch/Arbeitsbuch PDFs).

The A2 transcript PDFs carry a real text layer (unlike the A1 scans), so the
text is extracted with ``pdftotext`` in reading order and Latin-1 output (the
embedded fonts map to cp1252), cleaned of footers/watermark, split per
Lektion/Aufgabe, and written to the private pack folder as
``self_study_transcripts.json`` (source_ref -> German transcript).
Duplicate headings of one Aufgabe are merged in reading order.

Run from the repo root:
    .venv/Scripts/python.exe scripts/extract_starten_a2_transcripts.py --dry-run
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

SOURCE = Path(r"D:\Deutsch\Starten wir\A2\Bücher")
OUT = Path("content_packs/starten_a2/self_study_transcripts.json")

PDFS = {
    "KB": "Kursbuch/Starten wir A2 Kursbuch-Audio-Transkriptionen.pdf",
    "AB": "Arbeitsbuch/Starten wir A2 Arbeitsbuch-Audio-Transkriptionen.pdf",
}

LESSON_RE = re.compile(r"^Lektion\s+(\d+)$", re.IGNORECASE)
KB_TASK_RE = re.compile(r"^Aufgabe\s+((?:\d+[a-z]?\s*(?:,|und)?\s*)+)$", re.IGNORECASE)
KB_START_RE = re.compile(r"^Starten wir!\s*(?:A2,?\s*)?Aufgabe\s+((?:\d+[a-z]?\s*(?:,|und)?\s*)+)$", re.IGNORECASE)
KB_XTRA_RE = re.compile(r"^Xtra Lesen,?\s*Aufgabe\s+(.+)$", re.IGNORECASE)
AB_TASK_RE = re.compile(r"^[ÜU]bung\s+(.+)$", re.IGNORECASE)
NUMBER_RE = re.compile(r"\d+[a-z]?", re.IGNORECASE)
PAGE_RE = re.compile(r"^\d+$")
SKIP_MARKERS = ("germanbase", "isbn", "transkriptionen", "starten wir! a2")


def pdf_text(path: Path) -> str:
    result = subprocess.run(
        ["pdftotext", "-enc", "Latin1", str(path), "-"],
        capture_output=True, check=True,
    )
    return result.stdout.decode("cp1252", errors="replace")


def clean_lines(raw: str) -> list[str]:
    lines = []
    for line in raw.splitlines():
        stripped = line.strip()
        if not stripped or PAGE_RE.match(stripped):
            continue
        lowered = stripped.casefold()
        if any(marker in lowered for marker in SKIP_MARKERS):
            continue
        lines.append(stripped)
    return lines


def ab_task(line: str) -> str:
    parts = [part.upper() for part in NUMBER_RE.findall(line)]
    return "_".join(parts)


def split_transcripts(book: str, lines: list[str]) -> dict[tuple[int, str], str]:
    result: dict[tuple[int, str], list[str]] = {}
    lesson = None
    task = None
    for line in lines:
        lesson_match = LESSON_RE.match(line)
        if lesson_match:
            lesson, task = int(lesson_match.group(1)), None
            continue
        if book == "KB":
            xtra_match = KB_XTRA_RE.match(line)
            task_match = KB_TASK_RE.match(line) or KB_START_RE.match(line) or xtra_match
            task_label = ""
            if xtra_match:
                task_label = "XTRA_LESEN_" + "_".join(NUMBER_RE.findall(xtra_match.group(1)))
            elif task_match:
                task_label = "START" if KB_START_RE.match(line) else "_".join(NUMBER_RE.findall(task_match.group(1)))
        else:
            task_match = AB_TASK_RE.match(line)
            task_label = ab_task(task_match.group(1)) if task_match else ""
        if task_match and lesson is not None:
            task = task_label
            result.setdefault((lesson, task), [])
            continue
        if lesson is not None and task is not None:
            result[(lesson, task)].append(line)
    return {key: " ".join(value).strip() for key, value in result.items() if value}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default=str(SOURCE))
    parser.add_argument("--out", default=str(OUT))
    parser.add_argument("--dry-run", action="store_true")
    options = vars(parser.parse_args())

    source = Path(options["source"])
    payload: dict[str, str] = {}
    for book, relative in PDFS.items():
        path = source / relative
        if not path.exists():
            print(f"⚠ PDF پیدا نشد: {path}")
            continue
        transcripts = split_transcripts(book, clean_lines(pdf_text(path)))
        lessons = sorted({lesson for lesson, _ in transcripts})
        print(f"{book}: {len(transcripts)} رونوشت در {len(lessons)} Lektion")
        for (lesson, task), text in sorted(transcripts.items()):
            ref = f"starten-a2:{book}:L{lesson:02d}:{task}"
            if ref in payload:
                payload[ref] = payload[ref] + " " + text
            else:
                payload[ref] = text

    # One Arbeitsbuch track is labelled 6C in the audio filenames while the
    # transcript heading lost the suffix; keep the media ref authoritative.
    alias = {"starten-a2:AB:L01:6C": "starten-a2:AB:L01:6"}
    for target, start in alias.items():
        if target not in payload and start in payload:
            payload[target] = payload.pop(start)

    missing = sorted(
        f"L{lesson:02d}" for lesson in range(1, 13)
        if not any(f":L{lesson:02d}:" in ref for ref in payload)
    )
    if missing:
        print("⚠ Lektion بدون رونوشت: " + ", ".join(missing))

    if options["dry_run"]:
        sample = sorted(payload)[:3]
        for ref in sample:
            print(f"— {ref}: {payload[ref][:140]}…")
        print(f"DRY RUN — {len(payload)} کلید آماده بود؛ فایلی نوشته نشد.")
        return 0
    out = Path(options["out"])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
    print(f"نوشته شد: {out} ({len(payload)} کلید)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
