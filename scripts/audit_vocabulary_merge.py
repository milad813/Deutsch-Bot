"""Merge vocabulary audit results, run deterministic checks, optionally apply.

First pass:
  python scripts/audit_vocabulary_merge.py
Apply after verification:
  python scripts/audit_vocabulary_merge.py --apply --min-confidence medium
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

LEVELS = ("A1", "A2", "B1")
FILES = {
    "A1": Path("data/startenA1Final.csv"),
    "A2": Path("data/startenA2Final.csv"),
    "B1": Path("data/startenB1Final.csv"),
}
HERE = Path("build/vocab_audit")
CHANGE_FIELDS = (
    "german",
    "article",
    "plural",
    "verb_forms",
    "word_type",
    "persian",
    "example_de",
    "example_fa",
    "collocation_de",
    "collocation_fa",
)
MAX_200 = ("article", "plural", "verb_forms", "word_type", "persian", "english",
           "collocation_de", "collocation_fa", "collocation_en")
EXTRA_MARK = "(واژهٔ اضافی)"
FUNCTION_WORDS = {
    "der", "die", "das", "den", "dem", "des", "ein", "eine", "einen", "einem", "einer", "eines",
    "ich", "du", "er", "sie", "es", "wir", "ihr", "man", "mich", "dich", "ihn", "uns", "euch",
    "mir", "dir", "ihm", "ihnen", "mein", "meine", "meinen", "meinem", "meiner", "meines",
    "dein", "deine", "sein", "seine", "ihr", "ihre", "unser", "unsere", "euer", "eure",
    "und", "oder", "aber", "denn", "weil", "dass", "wenn", "als", "auch", "nicht", "kein", "keine",
    "in", "im", "an", "am", "auf", "aus", "bei", "beim", "mit", "nach", "von", "vom", "zu", "zum",
    "zur", "über", "unter", "vor", "für", "gegen", "ohne", "um", "durch", "seit", "bis",
    "bin", "bist", "ist", "sind", "seid", "war", "waren", "habe", "hast", "hat", "haben", "habt",
    "hatte", "hatten", "werde", "wirst", "wird", "werden", "kann", "kannst", "können", "muss",
    "musst", "müssen", "will", "willst", "wollen", "soll", "sollst", "sollen", "darf", "dürfen",
    "ja", "nein", "bitte", "danke", "hallo", "hi", "guten", "tag", "morgen", "abend", "tschüss",
    "eins", "zwei", "drei", "vier", "fünf", "sechs", "sieben", "acht", "neun", "zehn",
    "heute", "morgen", "gestern", "hier", "dort", "da", "so", "sehr", "viel", "viele", "wenig",
    "was", "wer", "wie", "wo", "wann", "warum", "welche", "welcher", "welches",
}


def read_csv(path: Path) -> tuple[list[str], list[dict], bool]:
    raw = path.read_bytes()
    bom = raw.startswith(b"\xef\xbb\xbf")
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader.fieldnames or []), list(reader), bom


def write_csv(path: Path, fieldnames: list[str], rows: list[dict], bom: bool) -> None:
    encoding = "utf-8-sig" if bom else "utf-8"
    with path.open("w", encoding=encoding, newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, lineterminator="\r\n")
        writer.writeheader()
        writer.writerows(rows)


def iter_results(results_dir: Path):
    for path in sorted(results_dir.iterdir()):
        if path.suffix not in {".json", ".jsonl"}:
            continue
        text = path.read_text(encoding="utf-8-sig")
        if path.suffix == ".jsonl":
            for line in text.splitlines():
                line = line.strip()
                if line:
                    yield path, json.loads(line)
            continue
        data = json.loads(text)
        if isinstance(data, dict):
            data = data.get("results") or data.get("rows") or []
        if not isinstance(data, list):
            continue
        for item in data:
            yield path, item


def normalize(value: str) -> str:
    return re.sub(r"\s+", " ", (value or "").strip())


def stem_variants(word: str) -> set[str]:
    word = word.casefold()
    variants = {word}
    for suffix in ("innen", "ungen", "erin", "est", "test", "ten", "tet", "te", "en", "em", "er", "es", "e", "n", "s", "t"):
        if word.endswith(suffix) and len(word) > len(suffix) + 2:
            variants.add(word[: -len(suffix)])
    return variants


def later_vocabulary(rows_by_level: dict[str, list[dict]]) -> dict[tuple[str, int], set[str]]:
    intro: list[tuple[str, int, str]] = []
    for level in LEVELS:
        for row in rows_by_level[level]:
            lesson = int(row["lesson_number"])
            lemma = normalize(row["german"]).casefold()
            if len(lemma.split()) == 1 and len(lemma) >= 3:
                intro.append((level, lesson, lemma))
    result = {}
    for level_index, level in enumerate(LEVELS):
        lessons = {int(row["lesson_number"]) for row in rows_by_level[level]}
        for lesson in lessons:
            allowed = set()
            for intro_level, intro_lesson, lemma in intro:
                if intro_level == level:
                    if intro_lesson <= lesson:
                        allowed.add(lemma)
                elif LEVELS.index(intro_level) < level_index:
                    allowed.add(lemma)
            result[(level, lesson)] = {lemma for _, _, lemma in intro if lemma not in allowed}
    return result


def check_row(row: dict, proposed: dict, later: set[str]) -> list[str]:
    flags = []
    german = normalize(proposed.get("german", row["german"]))
    persian = normalize(proposed.get("persian", row["persian"]))
    english = normalize(proposed.get("english", row.get("english", "")))
    example_de = normalize(proposed.get("example_de", row["example_de"]))
    example_fa = normalize(proposed.get("example_fa", row["example_fa"]))
    example_en = normalize(proposed.get("example_en", ""))
    coll_de = normalize(proposed.get("collocation_de", row.get("collocation_de", "")))
    coll_en = normalize(proposed.get("collocation_en", ""))
    if not english:
        flags.append("missing-english")
    if not example_en:
        flags.append("missing-example-en")
    if coll_de and not coll_en:
        flags.append("missing-collocation-en")
    if re.search(r"[\u0600-\u06ff]", german + english + example_en):
        flags.append("mixed-script")
    if re.search(r"[A-Za-zÄÖÜäöüß]", persian.replace(EXTRA_MARK, "")) and not re.search(r"\([^)]*[A-Za-z][^)]*\)", persian):
        flags.append("persian-latin")
    if example_fa and example_fa == example_de:
        flags.append("example-fa-equals-de")
    if example_en and example_en == example_de:
        flags.append("example-en-equals-de")
    target_tokens = [token for token in re.findall(r"[A-Za-zÄÖÜäöüß]+", german.casefold()) if len(token) >= 3]
    content_tokens = [token for token in target_tokens if token not in FUNCTION_WORDS]
    example_lower = example_de.casefold()
    if content_tokens and not any(
        variant in example_lower
        for token in content_tokens
        for variant in stem_variants(token)
    ):
        flags.append("target-missing")
    tokens = re.findall(r"[A-Za-zÄÖÜäöüß]+", example_de.casefold())
    hits = []
    for token in tokens:
        if token in FUNCTION_WORDS:
            continue
        for variant in stem_variants(token):
            if variant in later:
                hits.append(variant)
                break
    if hits:
        flags.append("later-word:" + ",".join(sorted(set(hits))[:5]))
    return flags


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", default=str(HERE / "results"))
    parser.add_argument("--fix-results", default="")
    parser.add_argument("--out", default=str(HERE))
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--min-confidence", choices=["high", "medium", "low"], default="high")
    args = parser.parse_args()
    results_dir = Path(args.results)
    out = Path(args.out)
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    known = manifest["row_ids"]

    rows_by_level: dict[str, list[dict]] = {}
    meta = {}
    for level in LEVELS:
        fieldnames, rows, bom = read_csv(FILES[level])
        rows_by_level[level] = rows
        meta[level] = {"fieldnames": fieldnames, "bom": bom}
    later = later_vocabulary(rows_by_level)

    results: dict[str, dict] = {}
    duplicate_ids = set()
    bad_files = []
    if results_dir.exists():
        for path, item in iter_results(results_dir):
            row_id = str(item.get("row_id", "")).strip()
            if row_id not in known:
                bad_files.append(f"{path.name}: unknown row_id {row_id}")
                continue
            if row_id in results:
                duplicate_ids.add(row_id)
                continue
            results[row_id] = item
    if args.fix_results:
        fix_dir = Path(args.fix_results)
        if fix_dir.exists():
            for path, item in iter_results(fix_dir):
                row_id = str(item.get("row_id", "")).strip()
                if row_id in known:
                    results[row_id] = item
    missing = [row_id for row_id in known if row_id not in results]

    report = []
    needs_review = []
    merged = {}
    field_counts = Counter()
    status_counts = Counter()
    for level in LEVELS:
        for index, row in enumerate(rows_by_level[level]):
            row_id = f"{level}:{index:04d}"
            item = results.get(row_id)
            if item is None:
                status_counts["missing"] += 1
                needs_review.append({"row_id": row_id, "level": level, "german": row["german"], "reason": "missing-result"})
                continue
            changes = item.get("changes") or {}
            if not isinstance(changes, dict):
                changes = {}
            proposed = dict(row)
            for key in CHANGE_FIELDS:
                if key in changes and changes[key] is not None:
                    proposed[key] = normalize(str(changes[key]))
            proposed["english"] = normalize(str(item.get("english", "")))
            proposed["example_en"] = normalize(str(item.get("example_en", "")))
            proposed["collocation_en"] = normalize(str(item.get("collocation_en", "")))
            if row["persian"].strip().endswith(EXTRA_MARK) and not proposed["persian"].strip().endswith(EXTRA_MARK):
                proposed["persian"] = (proposed["persian"].rstrip() + " " + EXTRA_MARK).strip()
                changes = {**changes, "persian": proposed["persian"]}
            flags = list(item.get("flags") or [])
            if "example_de" in changes and "example_fa" not in changes:
                flags.append("incomplete-example")
            flags += [flag for flag in check_row(row, proposed, later.get((level, int(row["lesson_number"])), set()))
                      if flag not in flags]
            confidence = str(item.get("confidence", "low")).lower()
            if confidence not in {"high", "medium", "low"}:
                confidence = "low"
            changed = {key: {"old": row.get(key, ""), "new": proposed.get(key, "")}
                       for key in (*CHANGE_FIELDS, "english", "example_en", "collocation_en")
                       if normalize(proposed.get(key, "")) != normalize(row.get(key, ""))}
            blocking = [f for f in flags if f in {"missing-english", "missing-example-en", "missing-collocation-en", "mixed-script", "incomplete-example"}]
            too_long = [key for key in MAX_200 if len(proposed.get(key, "")) > 200]
            if too_long:
                blocking.append("too-long:" + ",".join(too_long))
            force_review = any(
                flag in {"uncertain", "marker"}
                for flag in flags
            )
            if blocking or force_review or confidence == "low" or confidence not in {"high", "medium"}:
                status = "review"
            elif confidence == "high" or args.min_confidence in {"medium", "low"}:
                status = "apply"
            else:
                status = "review"
            for key in changed:
                field_counts[key] += 1
            status_counts[status] += 1
            record = {
                "row_id": row_id,
                "level": level,
                "lesson": int(row["lesson_number"]),
                "german": row["german"],
                "changed": changed,
                "flags": flags,
                "confidence": confidence,
                "status": status,
                "proposed": proposed,
            }
            merged[row_id] = record
            if changed or flags:
                report.append(record)
            if status == "review":
                needs_review.append({"row_id": row_id, "level": level, "german": row["german"],
                                     "reason": ",".join(blocking or flags or [f"confidence-{confidence}"])})

    missing_after = [row_id for row_id in known if row_id not in results]
    (out / "merged.json").write_text(json.dumps(merged, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with (out / "report.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["row_id", "level", "lesson", "german", "changed_fields", "old_values", "new_values", "flags", "confidence", "status"])
        for record in report:
            keys = list(record["changed"])
            writer.writerow([
                record["row_id"], record["level"], record["lesson"], record["german"],
                ",".join(keys),
                json.dumps({k: record["changed"][k]["old"] for k in keys}, ensure_ascii=False),
                json.dumps({k: record["changed"][k]["new"] for k in keys}, ensure_ascii=False),
                ",".join(record["flags"]), record["confidence"], record["status"],
            ])
    with (out / "needs_review.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["row_id", "level", "german", "reason"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(needs_review)

    summary = {
        "total": len(known),
        "received": len(results),
        "missing": len(missing_after),
        "duplicate_ids": len(duplicate_ids),
        "bad_files": bad_files[:20],
        "status": dict(status_counts),
        "changed_fields": dict(field_counts),
        "later_word_flags": sum(1 for item in merged.values() if any(f.startswith("later-word:") for f in item["flags"])),
        "target_missing": sum(1 for item in merged.values() if "target-missing" in item["flags"]),
        "duplicates": {},
    }
    dup_map = defaultdict(list)
    for level in LEVELS:
        for row in rows_by_level[level]:
            dup_map[(level, normalize(row["german"]).casefold())].append(row["german"])
    summary["duplicates"] = {f"{key[0]}:{key[1]}": count for key, count in Counter(
        (level, normalize(row["german"]).casefold()) for level in LEVELS for row in rows_by_level[level]
    ).items() if count > 1}
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(json.dumps({k: summary[k] for k in ("total", "received", "missing", "duplicate_ids", "status", "changed_fields")}, ensure_ascii=False, indent=2))
    if missing_after:
        print(f"missing results: {len(missing_after)} (first: {missing_after[:5]})")
    if bad_files:
        print(f"bad result lines: {len(bad_files)} (first: {bad_files[:3]})")

    if not args.apply:
        return
    if missing_after:
        print("refusing to apply: audit results are incomplete")
        return
    incomplete = [
        record["row_id"] for record in merged.values()
        if not record["proposed"].get("example_en")
        or (record["proposed"].get("collocation_de") and not record["proposed"].get("collocation_en"))
    ]
    if incomplete:
        print(f"refusing to apply: {len(incomplete)} rows lack example/collocation English (first: {incomplete[:5]})")
        return
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = out / "backup" / stamp
    backup.mkdir(parents=True, exist_ok=True)
    for level in LEVELS:
        path = FILES[level]
        (backup / path.name).write_bytes(path.read_bytes())
        fieldnames = list(meta[level]["fieldnames"])
        for extra in ("example_en", "collocation_en"):
            if extra not in fieldnames:
                fieldnames.append(extra)
        rows = rows_by_level[level]
        for index, row in enumerate(rows):
            record = merged.get(f"{level}:{index:04d}")
            if not record:
                continue
            for key in ("example_en", "collocation_en"):
                row[key] = record["proposed"].get(key, "") or row.get(key, "")
            row["english"] = record["proposed"].get("english", "") or row.get("english", "")
            if record["status"] != "apply":
                continue
            for key in CHANGE_FIELDS:
                row[key] = record["proposed"].get(key, row.get(key, ""))
        write_csv(path, fieldnames, rows, meta[level]["bom"])
    print(f"applied audit rows; backups in {backup}")


if __name__ == "__main__":
    main()
