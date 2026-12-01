"""Report pedagogical coverage of the private Starten-Wir packs (read-only).

This command is a guardrail, not a content seeder. It makes vocabulary,
reading, listening, writing and grammar gaps visible before they reach a
session; ``--strict`` turns the gaps into a non-zero exit for CI/local gates.
"""
import csv
import json
import re
import unicodedata
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError


def _self_study_builders(level):
    if level == "A2":
        from apps.curriculum.content.a2_self_study import build_self_study_pack, self_study_gaps
    elif level == "B1":
        from apps.curriculum.content.b1_self_study import build_self_study_pack, self_study_gaps
    else:
        from apps.curriculum.content.a1_self_study import build_self_study_pack, self_study_gaps
    return build_self_study_pack, self_study_gaps


def _key(value) -> str:
    text = unicodedata.normalize("NFC", str(value or "")).casefold().replace("ß", "ss")
    text = re.sub(r"^(der|die|das)\s+", "", text.strip())
    text = re.sub(r"[^a-zäöü0-9 ]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _contains(key: str, corpus: str) -> bool:
    return bool(key and corpus and re.search(rf"(?<!\w){re.escape(key)}(?!\w)", corpus))


class Command(BaseCommand):
    help = "گزارش پوشش واژه/خواندن/شنیدن/نوشتن/گرامر پک‌های Starten Wir"

    def add_arguments(self, parser):
        parser.add_argument("--packs", default="content_packs/starten_a1", help="ریشهٔ پک‌ها")
        parser.add_argument("--csv", default="data/startenA1Final.csv", help="مسیر CSV واژگان")
        parser.add_argument("--level", default="A1", help="سطح دوره (A1/A2/B1)")
        parser.add_argument("--lessons", default="", help="مثلاً 1-4 یا 1,2,3,4")
        parser.add_argument("--json", action="store_true")
        parser.add_argument("--self-study", action="store_true", help="گزارش مسیر بازطراحی‌شده")
        parser.add_argument("--strict", action="store_true", help="خروج با خطا اگر شکاف بحرانی باشد")

    def handle(self, *args, **options):
        root = Path(options["packs"])
        csv_path = Path(options["csv"])
        if not root.exists():
            raise CommandError(f"ریشهٔ پک پیدا نشد: {root}")
        if not csv_path.exists():
            raise CommandError(f"CSV پیدا نشد: {csv_path}")

        wanted = self._lesson_filter(options["lessons"])
        rows_by_lesson: dict[int, list[dict]] = {}
        with csv_path.open(encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                if not (row.get("german") or "").strip():
                    continue
                number = int(row["lesson_number"])
                if wanted and number not in wanted:
                    continue
                rows_by_lesson.setdefault(number, []).append(row)

        report = []
        revised = options["self_study"]
        build_self_study_pack, self_study_gaps = _self_study_builders(options.get("level") or "A1")
        transcripts = {}
        if revised:
            try:
                transcripts = json.loads((root / "self_study_transcripts.json").read_text(encoding="utf-8"))
            except (OSError, ValueError) as exc:
                raise CommandError(str(exc)) from None
        for path in sorted(root.glob("lek*/pack.json")):
            pack = json.loads(path.read_text(encoding="utf-8"))
            number = pack["lektion"]["number"]
            if wanted and number not in wanted:
                continue
            rows = rows_by_lesson.get(number, [])
            if revised:
                pack = build_self_study_pack(pack, transcripts, rows)
            entry = self._lesson_report(pack, rows)
            if revised:
                entry["study_gaps"] = self_study_gaps(pack)
            report.append(entry)

        payload = {
            "lessons": report,
            "totals": {
                key: sum(item[key] for item in report)
                for key in (
                    "csv_words",
                    "missing_words",
                    "teach_cards",
                    "listening",
                    "listening_with_media",
                    "listening_sentence",
                    "reading",
                    "reading_with_text",
                    "free_writing",
                    "guided_production",
                    "grammar_teaches",
                    "grammar_exercises",
                )
            },
            "strict_passed": {item["lesson"] for item in report} == (wanted or set(range(1, 13))) and all(
                item["missing_words"] == 0
                and item["reading_with_text"] > 0
                and (item["listening_with_media"] > 0 or item["listening_sentence"] > 0)
                and item["free_writing"] > 0
                and not item.get("study_gaps")
                for item in report
            ),
        }
        if options["json"]:
            self.stdout.write(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            for item in report:
                self.stdout.write(
                    f"L{item['lesson']:02d}: واژه {item['csv_words']} (غایب {item['missing_words']}) · "
                    f"خواندن {item['reading']} (متن‌های مجزا {item['distinct_texts']}) · "
                    f"شنیدن {item['listening']} (صوت کتاب {item['listening_with_media']}، جمله‌ای {item['listening_sentence']}) · "
                    f"نوشتن آزاد {item['free_writing']} · گفتن {item['speaking']} · گرامر {item['grammar_teaches']}"
                )
                for gap in item.get("study_gaps", []):
                    self.stderr.write(f"L{item['lesson']:02d}: {gap}")
            totals = payload["totals"]
            self.stdout.write(
                f"جمع: واژه {totals['csv_words']} · غایب {totals['missing_words']} · "
                f"خواندن با متن {totals['reading_with_text']} · "
                f"شنیدن با صوت/جمله {totals['listening_with_media'] + totals['listening_sentence']} · "
                f"نوشتن آزاد {totals['free_writing']}"
            )
        if options["strict"] and not payload["strict_passed"]:
            raise CommandError("پوشش محتوا هنوز به آستانهٔ strict نرسیده است؛ گزارش بالا را ببین.")

    @staticmethod
    def _lesson_filter(raw: str) -> set[int]:
        if not raw.strip():
            return set()
        values: set[int] = set()
        for part in raw.split(","):
            part = part.strip()
            if not part:
                continue
            if "-" in part:
                start, end = part.split("-", 1)
                values.update(range(int(start), int(end) + 1))
            else:
                values.add(int(part))
        return values

    def _lesson_report(self, pack: dict, rows: list[dict]) -> dict:
        texts = []
        teach_cards = listening = listening_with_media = listening_sentence = 0
        reading = free_writing = guided = grammar_teaches = grammar_exercises = 0
        reading_with_text = speaking = 0
        distinct_texts = set()
        exercises = {item["key"]: item for item in pack.get("exercises") or []}
        for night in pack.get("nights") or []:
            for beat in night.get("beats") or []:
                payload = beat.get("payload") or {}
                texts.append(json.dumps(payload, ensure_ascii=False))
                speaking += bool(payload.get("speaking"))
                if beat.get("type") == "teach":
                    teach_cards += 1
                    if beat.get("introduces") or payload.get("introduces"):
                        grammar_teaches += 1
                key = beat.get("exercise_key")
                exercise = exercises.get(key) if key else None
                if exercise is None:
                    continue
                kind = exercise.get("kind")
                prompt = exercise.get("prompt") or {}
                if exercise.get("grammar_tags"):
                    grammar_exercises += 1
                if exercise.get("skill") == "listening":
                    listening += 1
                    if prompt.get("media_ref"):
                        listening_with_media += 1
                    if len(str(prompt.get("audio_de") or "").split()) > 2:
                        listening_sentence += 1
                elif exercise.get("skill") == "reading":
                    reading += 1
                    if prompt.get("text_de"):
                        reading_with_text += 1
                        distinct_texts.add(prompt["text_de"])
                elif kind == "free_writing":
                    free_writing += 1
                elif kind == "guided_production":
                    guided += 1
        corpus = _key(" ".join(texts))
        missing = [
            row["german"]
            for row in rows
            if not _contains(_key(row["german"]), corpus)
        ]
        return {
            "lesson": pack["lektion"]["number"],
            "csv_words": len(rows),
            "missing_words": len(missing),
            "missing_examples": missing[:12],
            "teach_cards": teach_cards,
            "grammar_teaches": grammar_teaches,
            "grammar_exercises": grammar_exercises,
            "reading": reading,
            "reading_with_text": reading_with_text,
            "distinct_texts": len(distinct_texts),
            "speaking": speaking,
            "listening": listening,
            "listening_with_media": listening_with_media,
            "listening_sentence": listening_sentence,
            "free_writing": free_writing,
            "guided_production": guided,
        }
