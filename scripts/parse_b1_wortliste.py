"""Parse the Goethe-Zertifikat B1 Wortliste PDF into structured headwords.

The list is extracted with ``pdftotext`` in reading order. Only the
"Alphabetischer Wortschatz" section is read (the topic groups before it
duplicate its headwords). Nouns keep article + plural notation, verbs keep
the 3rd-person/past/participle forms, and numbered usage examples are kept
where the reading order makes them attach cleanly.

Run:
    .venv/Scripts/python.exe scripts/parse_b1_wortliste.py
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

PDF = Path(r"D:\Deutsch\Starten wir\B1\Bücher\B1 Wortschatz.pdf")
OUT = Path("build/b1/wortliste.json")

SECTION_START = re.compile(r"^2\s+Alphabetischer Wortschatz$", re.IGNORECASE)
LETTER_RE = re.compile(r"^[A-ZÄÖÜ]$")
SKIP_MARKERS = ("wortliste", "zertifikat", "vs_", "goethe", "ösd", "seite")
NOUN_RE = re.compile(r"^(?P<article>der|die|das)\s+(?P<noun>[A-ZÄÖÜ][^,]*?)(?:,\s*(?P<rest>.+))?$")
PLURAL_RE = re.compile(r"^(?P<plural>[¨\-–][\wäöüß/¨\-– ]*?)(?:\s*\(\s*Pl\.?\s*\))?\s*$")
FEMININE_RE = re.compile(r"^die\s+(?P<noun>[A-ZÄÖÜ][\wäöüß\- ]*?)(?:,\s*(?P<plural>[¨\-–][\wäöüß/¨\-– ]*))?\s*$")
COMBINED_RE = re.compile(
    r"^(?P<plural>[¨\-–][\wäöüß/¨\-– ]*?)?\s*(?:,\s*)?die\s+"
    r"(?P<noun>[A-ZÄÖÜ][\wäöüß\- ]*?)(?:,\s*(?P<fem_plural>[¨\-–][\wäöüß/¨\-– ]*))?\s*$"
)
VERB_RE = re.compile(r"^(?:sich\s+)?(?P<lemma>[a-zäöüß][\wäöüß]*)\s*,\s*(?P<forms>.+)$")
VERB_FORMS_RE = re.compile(r"^(?P<forms>[^0-9]+?\b(?:hat|ist)\s+\S+)")
SIMPLE_RE = re.compile(r"^[a-zäöüß][a-zäöüß]{1,30}$")
EXAMPLE_RE = re.compile(r"^[12]\.\s*(.+)$")
DIGIT_RE = re.compile(r"\d")


def clean_lines(raw: str) -> list[str]:
    lines: list[str] = []
    for line in raw.splitlines():
        stripped = " ".join(line.split())
        if not stripped:
            continue
        lowered = stripped.casefold()
        if any(marker in lowered for marker in SKIP_MARKERS):
            continue
        if stripped.isdigit():
            continue
        lines.append(stripped)
    return lines


def _entry(kind: str, **fields) -> dict:
    return {"kind": kind, **fields}


def _clean_plural(text: str) -> str:
    token = text.strip().split()[0] if text.strip() else ""
    match = PLURAL_RE.match(token)
    return " ".join(match.group("plural").split()) if match else ""


def _headword(german: str, *, has_comma: bool) -> str:
    """Drop an example tail glued to the headword (lowercase/digit/Paren tail)."""
    german = re.sub(r"\s*\(.*$", "", german).strip()
    kept: list[str] = []
    for token in german.split():
        core = token.strip(".,;:")
        if not core or core[0].islower() or core[0].isdigit():
            break
        kept.append(core)
    if not has_comma and len(kept) > 1:
        return kept[0]
    return " ".join(kept)


def parse_entries(lines: list[str]) -> list[dict]:
    entries: list[dict] = []
    started = False
    last: dict | None = None
    example_continuation = False

    for line in lines:
        if not started:
            if SECTION_START.match(line):
                started = True
            continue
        if LETTER_RE.match(line):
            example_continuation = False
            continue

        noun = NOUN_RE.match(line)
        verb = VERB_RE.match(line)
        simple = SIMPLE_RE.match(line)

        if noun:
            article, german, rest = (
                noun.group("article"),
                _headword(noun.group("noun").strip(), has_comma="," in line),
                (noun.group("rest") or "").strip(),
            )
            if not german:
                continue
            plural = ""
            feminine = None
            if rest:
                feminine = FEMININE_RE.match(rest)
                combined = COMBINED_RE.match(rest) if not feminine else None
                if combined:
                    plural = _clean_plural(combined.group("plural") or "")
                    entries.append(_entry("Noun", german=german, article=article, plural=plural, examples=[]))
                    fem_plural = _clean_plural(combined.group("fem_plural") or "") or plural
                    entries.append(_entry(
                        "Noun", german=combined.group("noun").strip(), article="die",
                        plural=fem_plural, examples=[],
                    ))
                    last = entries[-1]
                    example_continuation = False
                    continue
                if not feminine and _clean_plural(rest):
                    plural = _clean_plural(rest)
            entries.append(_entry("Noun", german=german, article=article, plural=plural, examples=[]))
            if feminine:
                fem_plural = _clean_plural(feminine.group("plural") or "")
                entries.append(_entry(
                    "Noun", german=feminine.group("noun").strip(), article="die",
                    plural=fem_plural, examples=[],
                ))
            last = entries[-1]
            example_continuation = False
            continue
        if verb:
            forms = verb.group("forms")
            match = VERB_FORMS_RE.match(forms)
            if match and not DIGIT_RE.search(match.group("forms")):
                entries.append(_entry(
                    "Verb", german=verb.group("lemma"), verb_forms=match.group("forms").strip(" ,"),
                    examples=[],
                ))
                last = entries[-1]
                example_continuation = False
                continue
        if simple and not simple.group(0).endswith("-"):
            entries.append(_entry("Adjective", german=line, examples=[]))
            last = entries[-1]
            example_continuation = False
            continue
        example = EXAMPLE_RE.match(line)
        if example and last is not None and len(last.get("examples", [])) < 2:
            last["examples"].append(example.group(1).strip())
            example_continuation = True
            continue
        if example_continuation and last is not None and last.get("examples") and len(last["examples"]) < 2:
            joined = f"{last['examples'][-1]} {line}".strip()
            if len(joined) <= 220:
                last["examples"][-1] = joined
    return entries


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", default=str(PDF))
    parser.add_argument("--out", default=str(OUT))
    parser.add_argument("--dry-run", action="store_true")
    options = vars(parser.parse_args())

    pdf = Path(options["pdf"])
    if not pdf.exists():
        print(f"PDF پیدا نشد: {pdf}")
        return 1
    raw = subprocess.run(
        ["pdftotext", "-enc", "UTF-8", str(pdf), "-"],
        capture_output=True, check=True,
    ).stdout.decode("utf-8", errors="replace")
    entries = parse_entries(clean_lines(raw))
    kinds: dict[str, int] = {}
    for entry in entries:
        kinds[entry["kind"]] = kinds.get(entry["kind"], 0) + 1
    print(f"entries={len(entries)} · {kinds}")
    for entry in entries[:6]:
        print(entry)
    if not options["dry_run"]:
        out = Path(options["out"])
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
