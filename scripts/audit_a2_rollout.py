"""Report A2 rollout completeness per Lektion (read-only).

Usage: py scripts/audit_a2_rollout.py [--level-check]
"""
import sys
from pathlib import Path

BASE = Path("apps/curriculum/content")
PACKS = Path("content_packs/starten_a2")


def lesson_rows():
    rows = []
    for number in range(1, 13):
        deep_path = BASE / "a2_deep" / f"l{number:02d}.py"
        deep = deep_path.exists() and deep_path.stat().st_size > 2000
        data = (BASE / "a2_lessons" / f"l{number:02d}.py").exists() or number == 1
        topics = (BASE / f"a2_topics_l{number:02d}.py").exists()
        pack = (PACKS / f"lek{number:02d}" / "pack_v2.json").exists()
        rows.append((number, deep, data, topics, pack))
    return rows


def main() -> int:
    rows = lesson_rows()
    print("L   deep  data  topics  pack_v2")
    missing = []
    for number, deep, data, topics, pack in rows:
        flags = tuple("✓" if flag else "—" for flag in (deep, data, topics, pack))
        print(f"{number:02d}  " + "     ".join(flags))
        if number != 1 and not all((deep, data, topics, pack)):
            missing.append(number)
    if missing:
        print("ناقص: " + ", ".join(f"L{number:02d}" for number in missing))
        return 1
    print("همهٔ ۱۲ درس کامل‌اند.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
