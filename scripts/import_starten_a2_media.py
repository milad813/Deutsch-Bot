"""Copy Starten-Wir A2 book audio into MEDIA_ROOT (personal use only).

Book audio is never committed. Run from the repo root:
    .venv/Scripts/python.exe scripts/import_starten_a2_media.py --dry-run
    .venv/Scripts/python.exe scripts/import_starten_a2_media.py
"""
import argparse
import os
import re
import shutil
from pathlib import Path

SOURCE = Path(r"D:\Deutsch\Starten wir\A2\Bücher")
DEST = Path(os.environ.get("MEDIA_ROOT", Path(__file__).resolve().parent.parent / "media"))

PATTERN = re.compile(r"^Starten Wir A2 (KB|AB) CD(\d) Track (\d+) Lektion (\d+) (.+)\.mp3$", re.IGNORECASE)


def parse(path: Path):
    match = PATTERN.match(path.name)
    if not match:
        return None
    book, _cd, track, lesson, task = match.groups()
    task = task.strip()
    if task.lower().startswith("starten wir"):
        ref_task = "START"
    elif task.lower().startswith(("xtra lesen", "extra lesen")):
        ref_task = "XTRA_LESEN_" + "_".join(re.findall(r"\d+", task))
    else:
        cleaned = re.sub(r"^(Aufgabe|Übung|Uebung)\s+", "", task, flags=re.IGNORECASE)
        numbers = re.findall(r"\d+[a-z]?", cleaned, re.IGNORECASE)
        ref_task = "_".join(number.upper() for number in numbers)
    slug = re.sub(r"[^a-z0-9]+", "-", task.lower()).strip("-")
    return {
        "book": book.upper(),
        "track": int(track),
        "lesson": int(lesson),
        "ref": f"starten-a2:{book.upper()}:L{int(lesson):02d}:{ref_task}",
        "dest": f"starten_a2/{book.lower()}/l{int(lesson):02d}/{int(track):02d}-{slug}.mp3",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default=str(SOURCE))
    parser.add_argument("--dest", default=str(DEST))
    parser.add_argument("--dry-run", action="store_true")
    options = vars(parser.parse_args())

    source = Path(options["source"])
    dest = Path(options["dest"])
    if not source.exists():
        print(f"مبنا پیدا نشد: {source}")
        return 1

    copied = skipped = failed = 0
    per_lesson: dict[tuple, int] = {}
    for book_dir in ("Kursbuch", "Arbeitsbuch"):
        audio_dir = source / book_dir / "Audio"
        if not audio_dir.exists():
            continue
        for lesson_dir in sorted(audio_dir.iterdir(), key=lambda p: int(re.sub(r"\D", "", p.name) or 0)):
            if not lesson_dir.is_dir():
                continue
            files = sorted(lesson_dir.glob("*.mp3"))
            parsed = [(path, info) for path in files if (info := parse(path))]
            if not parsed:
                if files:
                    print(f"⚠ الگوی نام ناشناخته: {lesson_dir} ({len(files)} فایل)")
                continue
            lesson_number = parsed[0][1]["lesson"]
            per_lesson[(book_dir, lesson_number)] = len(parsed)
            if not files and book_dir == "Arbeitsbuch" and lesson_number == 12:
                print("⚠ Arbeitsbuch Lek 12 خالی است (فقط رسانهٔ Kursbuch).")
            for path, info in parsed:
                target = dest / info["dest"]
                if options["dry_run"]:
                    copied += 1
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                if target.exists() and target.stat().st_size == path.stat().st_size:
                    skipped += 1
                    continue
                try:
                    shutil.copy2(path, target)
                    copied += 1
                except OSError as exc:
                    failed += 1
                    print(f"✗ {path.name}: {exc}")

    for (book, lesson), count in sorted(per_lesson.items()):
        marker = " (خالی)" if count == 0 else ""
        print(f"{book} L{lesson:02d}: {count}{marker}")
    print(f"کپی: {copied} · بدون تغییر: {skipped} · خطا: {failed}")
    if options["dry_run"]:
        print("DRY RUN — فایلی نوشته نشد.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
