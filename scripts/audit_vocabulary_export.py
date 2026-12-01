"""Export vocabulary rows into immutable audit batches.

Read-only with respect to data/: writes JSON batch files under build/vocab_audit.
Usage:
  python scripts/audit_vocabulary_export.py [--batch-size 60] [--levels A1,A2,B1]
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

FILES = {
    "A1": Path("data/startenA1Final.csv"),
    "A2": Path("data/startenA2Final.csv"),
    "B1": Path("data/startenB1Final.csv"),
}
OUT = Path("build/vocab_audit")


def read_rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def batch_payload(level: str, rows: list[dict], start: int) -> list[dict]:
    payload = []
    for offset, row in enumerate(rows):
        index = start + offset
        payload.append(
            {
                "row_id": f"{level}:{index:04d}",
                "row_index": index,
                "level": level,
                "lesson_number": int(row["lesson_number"]),
                "lesson_title": row.get("lesson_title", ""),
                "book_name": row.get("book_name", ""),
                "german": row.get("german", ""),
                "word_type": row.get("word_type", ""),
                "article": row.get("article", ""),
                "plural": row.get("plural", ""),
                "verb_forms": row.get("verb_forms", ""),
                "persian": row.get("persian", ""),
                "english": row.get("english", ""),
                "example_de": row.get("example_de", ""),
                "example_fa": row.get("example_fa", ""),
                "collocation_de": row.get("collocation_de", ""),
                "collocation_fa": row.get("collocation_fa", ""),
            }
        )
    return payload


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch-size", type=int, default=60)
    parser.add_argument("--levels", default="A1,A2,B1")
    parser.add_argument("--out", default=str(OUT))
    args = parser.parse_args()
    out = Path(args.out)
    batch_dir = out / "batches"
    batch_dir.mkdir(parents=True, exist_ok=True)
    for old in batch_dir.glob("*.json"):
        old.unlink()

    manifest = {"batch_size": args.batch_size, "files": [], "row_ids": {}}
    total = 0
    for level in [part.strip().upper() for part in args.levels.split(",") if part.strip()]:
        rows = read_rows(FILES[level])
        items = list(enumerate(rows))
        for part, start in enumerate(range(0, len(items), args.batch_size), start=1):
            chunk = items[start : start + args.batch_size]
            payload = batch_payload(level, [row for _, row in chunk], chunk[0][0])
            batch_id = f"{level}-{part:02d}"
            path = batch_dir / f"{batch_id}.json"
            path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            manifest["files"].append(
                {
                    "batch_id": batch_id,
                    "level": level,
                    "lesson": "mixed",
                    "path": str(path),
                    "count": len(payload),
                    "row_ids": [row["row_id"] for row in payload],
                }
            )
            for row in payload:
                manifest["row_ids"][row["row_id"]] = {
                    "level": level,
                    "lesson": row["lesson_number"],
                    "row_index": row["row_index"],
                    "german": row["german"],
                }
            total += len(payload)
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(manifest['files'])} batches / {total} rows to {batch_dir}")
    for level in ("A1", "A2", "B1"):
        count = sum(item["count"] for item in manifest["files"] if item["level"] == level)
        print(f"  {level}: {count}")


if __name__ == "__main__":
    main()
