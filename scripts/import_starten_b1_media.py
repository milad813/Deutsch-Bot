"""Copy Starten-Wir B1 book audio into MEDIA_ROOT (personal use only).

Book audio is never committed. Run from the repo root:
    .venv/Scripts/python.exe scripts/import_starten_b1_media.py --dry-run
    .venv/Scripts/python.exe scripts/import_starten_b1_media.py
"""
import argparse
import json
import os
import re
import shutil
from pathlib import Path

SOURCE = Path(r"D:\Deutsch\Starten wir\B1\Bücher")
DEST = Path(os.environ.get("MEDIA_ROOT", Path(__file__).resolve().parent.parent / "media"))
MANIFEST = Path("content_packs/starten_b1/media_manifest.json")

# Kursbuch:  {CD}_{track}_Starten wir!_B1_L{lesson}_{section}_{task}.mp3
# Arbeitsbuch: {track}_Starten wir_B1_L{lesson}_{section}_{task}.mp3
# One AB file writes the lesson token without "L" (04_..._B1_1_C_6b.mp3).
PATTERN = re.compile(
    r"^(?:(?P<cd>\d)_)?(?P<track>\d+)_Starten wir!?_B1_(?:L)?(?P<lesson>\d+)_(?P<tail>.+)$",
    re.IGNORECASE,
)


def _clean_tail(tail: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", tail).strip("_").upper()


def parse(path: Path, book: str):
    match = PATTERN.match(path.stem)
    if not match:
        return None
    cd, track, lesson, tail = match.groups()
    book = book.upper()
    if book == "AB":
        # Arbeitsbuch refs use the Übung code without the section letter, so
        # they line up with the "Übung 9d" / "Übung 10a und 10c" headings.
        code = _clean_tail(re.sub(r"^(?:[A-Za-z][_\s]*)", "", tail))
    else:
        code = _clean_tail(tail)
    slug = re.sub(r"[^a-z0-9]+", "-", tail.lower()).strip("-")
    lesson = int(lesson)
    track_number = int(track)
    prefix = f"{int(cd)}_{track_number:02d}" if cd else f"{track_number:02d}"
    return {
        "book": book,
        "cd": int(cd) if cd else None,
        "track": track_number,
        "lesson": lesson,
        "code": code,
        "ref": f"starten-b1:{book}:L{lesson:02d}:{code}",
        "dest": f"starten_b1/{book.lower()}/l{lesson:02d}/{prefix}-{slug}.mp3",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default=str(SOURCE))
    parser.add_argument("--dest", default=str(DEST))
    parser.add_argument("--manifest", default=str(MANIFEST))
    parser.add_argument("--dry-run", action="store_true")
    options = vars(parser.parse_args())

    source = Path(options["source"])
    dest = Path(options["dest"])
    manifest_path = Path(options["manifest"])
    if not source.exists():
        print(f"مبنا پیدا نشد: {source}")
        return 1

    entries: dict[str, dict] = {}
    unknown: list[str] = []
    per_lesson: dict[tuple, int] = {}
    for book_dir, book in (("Kursbuch", "KB"), ("Arbeitsbuch", "AB")):
        audio_dir = source / book_dir / "Audio"
        if not audio_dir.exists():
            continue
        for lesson_dir in sorted(
            (path for path in audio_dir.iterdir() if path.is_dir()),
            key=lambda path: int(re.sub(r"\D", "", path.name) or 0),
        ):
            lesson_number = int(re.sub(r"\D", "", lesson_dir.name) or 0)
            files = sorted(lesson_dir.glob("*.mp3"))
            parsed = []
            for path in files:
                info = parse(path, book)
                if info is None:
                    unknown.append(str(path))
                else:
                    parsed.append((path, info))
            if not files and book == "AB" and lesson_number in (3, 9):
                print(f"⚠ Arbeitsbuch Lek {lesson_number} صوتی ندارد (فقط Kursbuch).")
            per_lesson[(book, lesson_number)] = len(parsed)
            for path, info in parsed:
                if info["ref"] in entries:
                    print(f"✗ ارجاع تکراری: {info['ref']} ({path.name})")
                    return 1
                entries[info["ref"]] = {
                    **{key: info[key] for key in ("book", "lesson", "cd", "track", "code")},
                    "file": info["dest"],
                    "source": str(path.relative_to(source)).replace("\\", "/"),
                }
                target = dest / info["dest"]
                if options["dry_run"]:
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, target)

    for name in unknown:
        print(f"⚠ الگوی نام ناشناخته: {name}")
    if unknown:
        return 1

    if not options["dry_run"]:
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(
            json.dumps({"source": str(source), "refs": entries}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    total = len(entries)
    kb = sum(1 for info in entries.values() if info["book"] == "KB")
    ab = total - kb
    print(f"{'dry-run' if options['dry_run'] else 'copied'} {total} tracks · KB={kb} AB={ab}")
    for (book, lesson), count in sorted(per_lesson.items()):
        print(f"  {book} L{lesson:02d}: {count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
