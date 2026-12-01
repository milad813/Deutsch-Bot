"""Export flagged/review audit rows into fixer batches.

Reads build/vocab_audit/merged.json (first-pass merge output) and writes
build/vocab_audit/fix_batches + fix_jobs for rows whose status is review.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

BASE = Path("build/vocab_audit")
FILES = {
    "A1": Path("data/startenA1Final.csv"),
    "A2": Path("data/startenA2Final.csv"),
    "B1": Path("data/startenB1Final.csv"),
}
FIELDS = [
    "german", "word_type", "article", "plural", "verb_forms", "persian", "english",
    "example_de", "example_fa", "collocation_de", "collocation_fa",
]


def main() -> None:
    merged = json.loads((BASE / "merged.json").read_text(encoding="utf-8"))
    rows_by_level = {}
    for level, path in FILES.items():
        with path.open(encoding="utf-8-sig", newline="") as handle:
            rows_by_level[level] = list(csv.DictReader(handle))

    selected = [record for record in merged.values() if record.get("status") == "review"]
    selected.sort(key=lambda record: (record["level"], record["lesson"], record["row_id"]))
    if not selected:
        print("no review rows")
        return

    batch_dir = BASE / "fix_batches"
    job_dir = BASE / "fix_jobs"
    result_dir = BASE / "fix_results"
    for directory in (batch_dir, job_dir, result_dir):
        directory.mkdir(parents=True, exist_ok=True)
        for old in directory.glob("*"):
            if old.is_file():
                old.unlink()

    per_batch = 64
    for part, start in enumerate(range(0, len(selected), per_batch), start=1):
        chunk = selected[start : start + per_batch]
        level = chunk[0]["level"]
        batch_id = f"FIX-{level}-{part:02d}"
        rows = []
        for record in chunk:
            original = rows_by_level[record["level"]][int(record["row_id"].split(":")[1])]
            rows.append(
                {
                    "row_id": record["row_id"],
                    "level": record["level"],
                    "lesson_number": record["lesson"],
                    "original": {key: original.get(key, "") for key in FIELDS},
                    "first_pass": record["proposed"],
                    "flags": record["flags"],
                    "confidence": record["confidence"],
                }
            )
        payload = {"batch_id": batch_id, "rows": rows}
        (batch_dir / f"{batch_id}.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        job = {
            "batch_id": batch_id,
            "batch_path": str((batch_dir / f"{batch_id}.json").resolve()),
            "style_guide": str((BASE / "style_guide.md").resolve()),
            "instruction_file": str((BASE / "agent_instructions_fix.md").resolve()),
            "result_dir": str(result_dir.resolve()),
            "max_rows_per_file": 16,
            "total_rows": len(rows),
        }
        (job_dir / f"{batch_id}.json").write_text(json.dumps(job, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"fix batches: {len(list(job_dir.glob('*.json')))} / rows {len(selected)}")


if __name__ == "__main__":
    main()
