"""Extract Starten-Wir B1 audio transcripts (Kursbuch/Arbeitsbuch PDFs).

The B1 transcript PDFs carry a clean UTF-8 text layer. Kursbuch headings do
not name the book section and repeat task numbers across sections, so each
lesson's blocks are aligned positionally with that lesson's audio order (task
numbers are only a sanity check). Arbeitsbuch blocks are keyed by their
"Übung ..." code, which matches the manifest refs.

Run from the repo root:
    .venv/Scripts/python.exe scripts/extract_starten_b1_transcripts.py --dry-run
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

SOURCE = Path(r"D:\Deutsch\Starten wir\B1\Bücher")
MANIFEST = Path("content_packs/starten_b1/media_manifest.json")
OUT = Path("content_packs/starten_b1/self_study_transcripts.json")

PDFS = {
    "KB": "Kursbuch/Starten wir B1 Kursbuch-Audio-Transkriptionen.pdf",
    "AB": "Arbeitsbuch/Starten wir B1 Arbeitsbuch-Audio-Transkriptionen(.pdf",
}

LESSON_RE = re.compile(r"^Lektion\s+(\d+)$", re.IGNORECASE)
KB_XTRA_RE = re.compile(
    r"^Xtra[-\s]?Pr(?:ü|u|UE|ue)fung\s+H(?:ö|o|OE|oe)ren,?\s*Aufgabe\s+(.+)$",
    re.IGNORECASE,
)
KB_START_RE = re.compile(
    r"^Starten wir[!,]?\s*(?:B1,?\s*)?Aufgabe\s+(.+)$", re.IGNORECASE
)
KB_TASK_RE = re.compile(r"^Aufgabe\s+(.+)$", re.IGNORECASE)
AB_TASK_RE = re.compile(r"^[ÜU]bung\s+(.+)$", re.IGNORECASE)
NUMBER_RE = re.compile(r"\d+[a-z]?", re.IGNORECASE)
PAGE_RE = re.compile(r"^\d+$")
SKIP_MARKERS = ("germanbase", "isbn", "transkriptionen kursbuch", "transkriptionen arbeitsbuch")


def clean_lines(raw: str) -> list[str]:
    lines = []
    for line in raw.splitlines():
        stripped = line.strip()
        if not stripped or PAGE_RE.match(stripped):
            continue
        lowered = stripped.casefold()
        if any(marker in lowered for marker in SKIP_MARKERS):
            continue
        if stripped.startswith("VS_"):
            continue
        lines.append(stripped)
    return lines


def pdf_lines(path: Path) -> list[str]:
    result = subprocess.run(
        ["pdftotext", "-enc", "UTF-8", str(path), "-"],
        capture_output=True,
        check=True,
    )
    return clean_lines(result.stdout.decode("utf-8", errors="replace"))


def kb_numbers(task: str) -> tuple[str, ...]:
    return tuple(number.upper() for number in NUMBER_RE.findall(task))


def ab_code(task: str) -> str:
    """'10a und 10c' -> '10A_C', '9 und 10' -> '9_10', '6a' -> '6A'."""
    groups: list[tuple[str, list[str]]] = []
    for token in NUMBER_RE.findall(task):
        match = re.match(r"(\d+)([a-z]?)", token, re.IGNORECASE)
        number, letter = match.group(1), match.group(2).upper()
        if groups and groups[-1][0] == number:
            groups[-1][1].append(letter)
        else:
            groups.append((number, [letter]))
    return "_".join(number + "_".join(letter for letter in letters if letter) for number, letters in groups)


def kb_blocks(lines: list[str]) -> dict[int, list[tuple[tuple[str, ...], str]]]:
    """Per lesson: [(task numbers, transcript text)] in document order."""
    blocks: dict[int, list[tuple[tuple[str, ...], list[str]]]] = {}
    lesson = 0
    task: tuple[str, ...] | None = None
    body: list[str] = []

    def flush():
        if lesson and task is not None:
            blocks.setdefault(lesson, []).append((task, body.copy()))

    for line in lines:
        if match := LESSON_RE.match(line):
            flush()
            body.clear()
            task = None
            lesson = int(match.group(1))
            continue
        task_text = None
        if match := KB_XTRA_RE.match(line):
            task_text = match.group(1)
        elif match := KB_START_RE.match(line):
            task_text = match.group(1)
        elif match := KB_TASK_RE.match(line):
            task_text = match.group(1)
        if task_text is not None:
            flush()
            body.clear()
            task = kb_numbers(task_text)
            continue
        if task is not None:
            body.append(line)
    flush()
    return {
        number: [(task_ids, " ".join(body)) for task_ids, body in rows]
        for number, rows in blocks.items()
    }


def ab_blocks(lines: list[str]) -> dict[int, dict[str, list[str]]]:
    blocks: dict[int, dict[str, list[str]]] = {}
    lesson = 0
    code: str | None = None
    body: list[str] = []

    def flush():
        if lesson and code:
            blocks.setdefault(lesson, {}).setdefault(code, []).extend(body)

    for line in lines:
        if match := LESSON_RE.match(line):
            flush()
            body.clear()
            code = None
            lesson = int(match.group(1))
            continue
        if match := AB_TASK_RE.match(line):
            flush()
            body.clear()
            code = ab_code(match.group(1))
            continue
        if code:
            body.append(line)
    flush()
    return {
        number: {code: " ".join(body) for code, body in rows.items()}
        for number, rows in blocks.items()
    }


def extract(source: Path, manifest_path: Path) -> tuple[dict, list[str], list[str]]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))["refs"]
    transcripts: dict[str, str] = {}
    warnings: list[str] = []
    unmatched: list[str] = []

    kb_lines = pdf_lines(source / PDFS["KB"])
    kb = kb_blocks(kb_lines)
    for lesson in range(1, 13):
        refs = sorted(
            (info for info in manifest.values() if info["book"] == "KB" and info["lesson"] == lesson),
            key=lambda info: (info["cd"] or 0, info["track"]),
        )
        blocks = kb.get(lesson, [])
        for info, (numbers, text) in zip(refs, blocks):
            ref = f"starten-b1:KB:L{lesson:02d}:{info['code']}"
            if text:
                transcripts[ref] = text
            expected = kb_numbers(info["code"].replace("_", " "))
            if numbers and expected and not set(numbers) & set(expected):
                warnings.append(f"KB L{lesson:02d} {info['code']}: متن برای Aufgabe {', '.join(numbers)} ثبت شد")
        if len(blocks) < len(refs):
            for info in refs[len(blocks):]:
                unmatched.append(f"starten-b1:KB:L{lesson:02d}:{info['code']}")
        elif len(blocks) > len(refs):
            warnings.append(f"KB L{lesson:02d}: {len(blocks) - len(refs)} بلوک بدون صدا")

    ab_lines = pdf_lines(source / PDFS["AB"])
    ab = ab_blocks(ab_lines)
    for lesson in range(1, 13):
        refs = [info for info in manifest.values() if info["book"] == "AB" and info["lesson"] == lesson]
        for info in refs:
            text = (ab.get(lesson) or {}).get(info["code"])
            ref = f"starten-b1:AB:L{lesson:02d}:{info['code']}"
            if text:
                transcripts[ref] = text
            else:
                unmatched.append(ref)
        if lesson in ab and len(ab[lesson]) > len(refs):
            warnings.append(f"AB L{lesson:02d}: {len(ab[lesson]) - len(refs)} بلوک بدون صدا")

    return transcripts, warnings, unmatched


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default=str(SOURCE))
    parser.add_argument("--manifest", default=str(MANIFEST))
    parser.add_argument("--out", default=str(OUT))
    parser.add_argument("--dry-run", action="store_true")
    options = vars(parser.parse_args())

    source = Path(options["source"])
    manifest_path = Path(options["manifest"])
    if not source.exists() or not manifest_path.exists():
        print("منبع یا مانیفست رسانه پیدا نشد.")
        return 1

    transcripts, warnings, unmatched = extract(source, manifest_path)
    for warning in warnings:
        print(f"⚠ {warning}")
    for ref in unmatched:
        print(f"⚠ بدون ترنسکریپت: {ref}")
    print(f"transcripts={len(transcripts)} warnings={len(warnings)} unmatched={len(unmatched)}")

    if not options["dry_run"]:
        out = Path(options["out"])
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(
            json.dumps(dict(sorted(transcripts.items())), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
