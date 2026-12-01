"""TutorPack contract: schema, validation, and SPEC adapter (plan §6).

Pack data is private (content_packs/, gitignored) — only this contract and
the seed/validate commands are committed. Answer keys live in exercise
policies; beat payloads must never carry them (checked recursively).
"""
from __future__ import annotations

import json
from pathlib import Path

from apps.exercises.grading import validate_pattern
from apps.exercises.models import ExerciseKind, Skill
from .a1_mobile import MOBILE_VERSION, mobile_gaps

SCHEMA_VERSION = 1
SOURCE_PREFIX = "starten-a1:v1"
COURSE_SLUG = "starten-wir-a1"

BEAT_TYPES = {"teach", "input", "drill", "production", "assessment", "wrap"}
FORBIDDEN_PAYLOAD_KEYS = {
    "accepted",
    "correct_order",
    "is_correct",
    "display_answer",
    "answer_kind",
    "policy",
}
ANSWER_KINDS = {"option", "text", "token_order"}


class PackError(ValueError):
    """Raised when a pack cannot even be parsed."""


def load_pack(path: str | Path) -> dict:
    try:
        raw = Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        raise PackError(f"خواندن پک ممکن نشد: {exc}") from None
    try:
        pack = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise PackError(f"پک JSON معتبر نیست: {exc}") from None
    if not isinstance(pack, dict):
        raise PackError("ریشهٔ پک باید یک شیء JSON باشد.")
    return pack


def _require(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def _scan_forbidden(value, where: str, errors: list[str]) -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            if key in FORBIDDEN_PAYLOAD_KEYS:
                errors.append(f"{where}: کلید کلید-پاسخ «{key}» در payload مجاز نیست.")
            _scan_forbidden(child, f"{where}.{key}", errors)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _scan_forbidden(child, f"{where}[{index}]", errors)


def _validate_exercises(pack: dict, errors: list[str]) -> dict[str, dict]:
    exercises = pack.get("exercises")
    if not isinstance(exercises, list) or not exercises:
        errors.append("exercises باید فهرست غیرخالی باشد.")
        return {}
    kinds = set(ExerciseKind.values)
    skills = set(Skill.values)
    by_key: dict[str, dict] = {}
    for index, item in enumerate(exercises):
        where = f"exercises[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{where} باید شیء باشد.")
            continue
        key = str(item.get("key") or "").strip()
        _require(bool(key), f"{where}: key لازم است.", errors)
        if key:
            if key in by_key:
                errors.append(f"{where}: key تکراری «{key}».")
            by_key[key] = item
        _require(item.get("kind") in kinds, f"{where}: kind نامعتبر «{item.get('kind')}».", errors)
        _require(item.get("skill") in skills, f"{where}: skill نامعتبر «{item.get('skill')}».", errors)
        if item.get("kind") == "free_writing":
            _require(item.get("skill") == "writing", f"{where}: نوشتن آزاد باید skill=writing داشته باشد.", errors)
        prompt = item.get("prompt")
        _require(isinstance(prompt, dict) and bool(prompt), f"{where}: prompt لازم است.", errors)
        policy = item.get("policy")
        if not isinstance(policy, dict):
            errors.append(f"{where}: policy لازم است.")
            continue
        answer_kind = policy.get("answer_kind")
        _require(answer_kind in ANSWER_KINDS, f"{where}: answer_kind نامعتبر.", errors)
        if answer_kind == "option":
            options = item.get("options") or []
            correct = [option for option in options if isinstance(option, (list, tuple)) and len(option) == 2 and option[1] is True]
            _require(len(correct) == 1, f"{where}: گزینه‌ای باید دقیقاً یک پاسخ درست داشته باشد.", errors)
            _require(len(options) >= 2, f"{where}: حداقل دو گزینه لازم است.", errors)
        elif answer_kind == "text":
            if policy.get("free_text"):
                _require(
                    isinstance(policy.get("min_words"), int) and policy["min_words"] >= 1,
                    f"{where}: نوشتن آزاد به min_words مثبت نیاز دارد.",
                    errors,
                )
                _require(
                    isinstance(policy.get("checklist_fa"), list) and bool(policy["checklist_fa"]),
                    f"{where}: نوشتن آزاد به checklist_fa نیاز دارد.",
                    errors,
                )
                _require(_text(policy.get("model_de")), f"{where}: نوشتن آزاد به model_de نیاز دارد.", errors)
            else:
                accepted = policy.get("accepted") or []
                patterns = policy.get("patterns") or []
                require_article = policy.get("require_article")
                _require(
                    (isinstance(accepted, list) and bool(accepted))
                    or (isinstance(patterns, list) and bool(patterns))
                    or isinstance(require_article, dict),
                    f"{where}: policy متنی به accepted یا patterns یا require_article نیاز دارد.",
                    errors,
                )
        elif answer_kind == "token_order":
            correct_order = policy.get("correct_order") or []
            _require(isinstance(correct_order, list) and bool(correct_order), f"{where}: correct_order خالی است.", errors)
        if item.get("stage") not in (None, "learn", "assessment"):
            errors.append(f"{where}: stage باید learn یا assessment باشد.")
        for pattern in policy.get("patterns") or []:
            if not isinstance(pattern, dict):
                errors.append(f"{where}: هر pattern باید شیء باشد.")
                continue
            try:
                validate_pattern(pattern)
            except ValueError as exc:
                errors.append(f"{where}: الگوی پاسخ نامعتبر است — {exc}")
    return by_key


def _text(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _validate_media(pack: dict, errors: list[str]) -> dict[str, dict]:
    media = pack.get("media") or []
    if not isinstance(media, list):
        errors.append("media باید فهرست باشد.")
        return {}
    by_ref: dict[str, dict] = {}
    for index, item in enumerate(media):
        where = f"media[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{where} باید شیء باشد.")
            continue
        ref = str(item.get("source_ref") or "").strip()
        _require(bool(ref), f"{where}: source_ref لازم است.", errors)
        if ref:
            if ref in by_ref:
                errors.append(f"{where}: source_ref تکراری «{ref}».")
            by_ref[ref] = item
        _require(item.get("kind") in {"audio", "image"}, f"{where}: kind باید audio یا image باشد.", errors)
        _require(_text(item.get("file")), f"{where}: file لازم است.", errors)
    return by_ref


def _validate_table(table, where: str, errors: list[str]) -> None:
    if not isinstance(table, dict):
        errors.append(f"{where}: table باید شیء باشد.")
        return
    headers = table.get("headers")
    rows = table.get("rows")
    if not isinstance(headers, list) or not headers:
        errors.append(f"{where}: table.headers باید فهرست غیرخالی باشد.")
    elif len(headers) > 7:
        errors.append(f"{where}: table بیش از ۷ ستون دارد.")
    if not isinstance(rows, list) or not rows:
        errors.append(f"{where}: table.rows باید فهرست غیرخالی باشد.")
    elif isinstance(headers, list):
        for index, row in enumerate(rows):
            if not isinstance(row, list) or len(row) != len(headers):
                errors.append(f"{where}: table.rows[{index}] باید هم‌طول headers باشد.")


def _validate_teach_payload(payload: dict, media_by_ref: dict[str, dict], where: str, errors: list[str]) -> None:
    table = payload.get("table")
    if table is not None:
        _validate_table(table, where, errors)
    tables = payload.get("tables")
    if tables is not None:
        if not isinstance(tables, list):
            errors.append(f"{where}: tables باید فهرست باشد.")
        else:
            for index, extra_table in enumerate(tables):
                _validate_table(extra_table, f"{where}.tables[{index}]", errors)
    sections = payload.get("sections")
    if sections is not None:
        if not isinstance(sections, list):
            errors.append(f"{where}: sections باید فهرست باشد.")
        else:
            for index, section in enumerate(sections):
                if (
                    not isinstance(section, dict)
                    or not _text(section.get("title_fa"))
                    or not _text(section.get("body_fa"))
                ):
                    errors.append(f"{where}: sections[{index}] باید title_fa و body_fa داشته باشد.")
    pitfalls = payload.get("pitfalls")
    if pitfalls is not None:
        if not isinstance(pitfalls, list):
            errors.append(f"{where}: pitfalls باید فهرست باشد.")
        else:
            for index, pitfall in enumerate(pitfalls):
                if not isinstance(pitfall, dict) or not all(
                    _text(pitfall.get(key)) for key in ("wrong_de", "right_de", "why_fa")
                ):
                    errors.append(f"{where}: pitfalls[{index}] باید wrong_de، right_de و why_fa داشته باشد.")
    words = payload.get("words")
    if words is not None:
        if not isinstance(words, list) or len(words) < 2:
            errors.append(f"{where}: words باید فهرست حداقل دو واژه باشد.")
        else:
            for index, word in enumerate(words):
                if isinstance(word, str):
                    errors.append(f"{where}: words[{index}] باید شیء با de و fa باشد.")
                    continue
                if not isinstance(word, dict) or not _text(word.get("de")):
                    errors.append(f"{where}: words[{index}].de لازم است.")
                    continue
                role = word.get("role")
                if role is not None and role not in {"core", "recognition"}:
                    errors.append(f"{where}: words[{index}].role باید core یا recognition باشد.")
    for ref in payload.get("media_refs") or []:
        if ref not in media_by_ref:
            errors.append(f"{where}: media_ref «{ref}» در media نیست.")


def _validate_listening_media(exercise_by_key: dict[str, dict], media_by_ref: dict[str, dict], errors: list[str]) -> None:
    for key, item in exercise_by_key.items():
        if item.get("skill") != "listening" and item.get("kind") != "listening_choice":
            continue
        prompt = item.get("prompt") or {}
        if prompt.get("source_de") or prompt.get("template_de") or prompt.get("item_de"):
            errors.append(f"exercises[{key}]: listening نباید متن آلمانی سؤال را قبل از پاسخ لو بدهد.")
        if not _text(prompt.get("question_fa")):
            errors.append(f"exercises[{key}]: listening به question_fa نیاز دارد.")
        media_ref = prompt.get("media_ref")
        if not media_ref and not _text(prompt.get("audio_de")):
            errors.append(f"exercises[{key}]: listening به media_ref یا audio_de نیاز دارد.")
        if media_ref:
            asset = media_by_ref.get(media_ref)
            if asset is None:
                errors.append(f"exercises[{key}]: media_ref «{media_ref}» در media نیست.")
            elif asset.get("kind") != "audio":
                errors.append(f"exercises[{key}]: media_ref باید به audio اشاره کند.")
        for option_index, option in enumerate(item.get("options") or []):
            if not isinstance(option, (list, tuple)) or len(option) != 2 or not isinstance(option[0], dict):
                errors.append(f"exercises[{key}]: options[{option_index}] نامعتبر است.")
                continue
            content = option[0]
            if not _text(content.get("fa")):
                errors.append(f"exercises[{key}]: هر گزینهٔ listening به fa نیاز دارد.")
            if content.get("de"):
                errors.append(f"exercises[{key}]: گزینهٔ listening نباید de داشته باشد.")


def _validate_pedagogy(pack: dict, exercise_by_key: dict[str, dict], errors: list[str]) -> None:
    available: set[str] = set()
    for night in sorted(pack.get("nights") or [], key=lambda row: row.get("number", 0)):
        for beat in night.get("beats") or []:
            beat_type = beat.get("type")
            if beat_type in {"teach", "wrap"}:
                tags = {str(tag) for tag in (beat.get("introduces") or []) if str(tag).strip()}
                if night.get("number") == 5 and tags:
                    errors.append(f"nights[{night.get('number')}] beat {beat.get('stable_key')}: شب ۵ نباید گرامر تازه معرفی کند.")
                available.update(tags)
            elif beat_type in {"drill", "production", "assessment"}:
                exercise = exercise_by_key.get(str(beat.get("exercise_key") or ""))
                if exercise is None:
                    continue
                tags = {str(tag) for tag in (exercise.get("grammar_tags") or []) if str(tag).strip()}
                missing = sorted(tags - available)
                if missing:
                    errors.append(
                        f"nights[{night.get('number')}] beat {beat.get('stable_key')}: گرامر {', '.join(missing)} قبل از آموزش پرسیده شده."
                    )


def _validate_nights(
    pack: dict,
    exercise_by_key: dict[str, dict],
    media_by_ref: dict[str, dict],
    errors: list[str],
) -> None:
    nights = pack.get("nights")
    if not isinstance(nights, list) or not nights:
        errors.append("nights باید فهرست غیرخالی باشد.")
        return
    seen_numbers: set[int] = set()
    for n_index, night in enumerate(nights):
        where = f"nights[{n_index}]"
        if not isinstance(night, dict):
            errors.append(f"{where} باید شیء باشد.")
            continue
        number = night.get("number")
        _require(isinstance(number, int) and 1 <= number <= 5, f"{where}: number باید ۱..۵ باشد.", errors)
        if isinstance(number, int):
            if number in seen_numbers:
                errors.append(f"{where}: شمارهٔ شب تکراری {number}.")
            seen_numbers.add(number)
        _require(_text(night.get("title_fa")), f"{where}: title_fa لازم است.", errors)
        minutes = night.get("estimated_minutes", 60)
        minimum_minutes = 20 if pack.get("learning_schema_version") == MOBILE_VERSION else 30
        _require(isinstance(minutes, int) and minimum_minutes <= minutes <= 120,
                 f"{where}: estimated_minutes خارج از بازهٔ مجاز است.", errors)
        beats = night.get("beats")
        if not isinstance(beats, list) or not beats:
            errors.append(f"{where}: beats باید فهرست غیرخالی باشد.")
            continue
        seen_keys: set[str] = set()
        total_minutes = 0
        for b_index, beat in enumerate(beats):
            bwhere = f"{where}.beats[{b_index}]"
            if not isinstance(beat, dict):
                errors.append(f"{bwhere} باید شیء باشد.")
                continue
            key = str(beat.get("stable_key") or "").strip()
            _require(bool(key), f"{bwhere}: stable_key لازم است.", errors)
            if key:
                if key in seen_keys:
                    errors.append(f"{bwhere}: stable_key تکراری «{key}».")
                seen_keys.add(key)
            beat_type = beat.get("type")
            _require(beat_type in BEAT_TYPES, f"{bwhere}: type نامعتبر «{beat_type}».", errors)
            beat_minutes = beat.get("minutes", 0)
            _require(isinstance(beat_minutes, int) and 0 <= beat_minutes <= 60, f"{bwhere}: minutes نامعتبر.", errors)
            if isinstance(beat_minutes, int):
                total_minutes += beat_minutes
            payload = beat.get("payload") or {}
            _require(isinstance(payload, dict), f"{bwhere}: payload باید شیء باشد.", errors)
            if isinstance(payload, dict):
                _scan_forbidden(payload, f"{bwhere}.payload", errors)
            if beat_type == "teach":
                _require(_text(payload.get("title_fa")) and _text(payload.get("body_fa")), f"{bwhere}: teach به title_fa و body_fa نیاز دارد.", errors)
                if isinstance(payload, dict):
                    _validate_teach_payload(payload, media_by_ref, bwhere, errors)
            elif beat_type == "input":
                lines = payload.get("lines")
                if isinstance(payload.get("dialog"), dict):
                    lines = payload["dialog"].get("lines")
                ok_lines = isinstance(lines, list) and len(lines) >= 2 and all(
                    isinstance(line, dict) and _text(line.get("de")) for line in lines
                )
                is_monologue = payload.get("speaking_mode") == "talk" and _text(payload.get("model_de"))
                _require(_text(payload.get("title_fa")) and (ok_lines or is_monologue),
                         f"{bwhere}: input به عنوان و دیالوگ یا نمونهٔ تک‌گویی نیاز دارد.", errors)
            elif beat_type in {"drill", "production", "assessment"}:
                exercise_key = str(beat.get("exercise_key") or "").strip()
                _require(exercise_key in exercise_by_key, f"{bwhere}: exercise_key «{exercise_key}» در exercises نیست.", errors)
                if beat_type == "production":
                    _require(_text(payload.get("prompt_fa")), f"{bwhere}: production به prompt_fa نیاز دارد.", errors)
            elif beat_type == "wrap":
                _require(_text(payload.get("summary_fa")), f"{bwhere}: wrap به summary_fa نیاز دارد.", errors)
            for ref in beat.get("media_refs") or []:
                if ref not in media_by_ref:
                    errors.append(f"{bwhere}: media_ref «{ref}» در media نیست.")
        if isinstance(minutes, int) and total_minutes > minutes + 15:
            errors.append(f"{where}: جمع دقیقهٔ بیت‌ها ({total_minutes}) از زمان شب ({minutes}) بیشتر است.")
    if seen_numbers != {1, 2, 3, 4, 5}:
        errors.append("پک باید هر پنج شب (۱..۵) را داشته باشد.")


def validate_pack(pack: dict, *, course_slug: str = COURSE_SLUG) -> list[str]:
    errors: list[str] = []
    _require(pack.get("schema_version") == SCHEMA_VERSION, "schema_version باید ۱ باشد.", errors)
    course = pack.get("course")
    if not isinstance(course, dict):
        errors.append("course لازم است.")
    else:
        _require(course.get("slug") == course_slug, f"course.slug باید «{course_slug}» باشد.", errors)
        _require(_text(course.get("title_fa")), "course.title_fa لازم است.", errors)
    lektion = pack.get("lektion")
    if not isinstance(lektion, dict):
        errors.append("lektion لازم است.")
    else:
        _require(isinstance(lektion.get("number"), int) and 1 <= lektion["number"] <= 12, "lektion.number باید ۱..۱۲ باشد.", errors)
        for field in ("slug", "title_fa", "unit_title_fa", "topic", "summary_fa"):
            _require(_text(lektion.get(field)), f"lektion.{field} لازم است.", errors)
        objectives = lektion.get("objectives")
        ok_objectives = (
            isinstance(objectives, list)
            and 2 <= len(objectives) <= 3
            and all(isinstance(row, (list, tuple)) and len(row) == 2 and all(_text(part) for part in row) for row in objectives)
        )
        _require(ok_objectives, "lektion.objectives باید ۲–۳ جفت (code، توضیح) باشد.", errors)
        minutes = lektion.get("minutes", 300)
        minimum_minutes = 100 if pack.get("learning_schema_version") == MOBILE_VERSION else 240
        _require(isinstance(minutes, int) and minimum_minutes <= minutes <= 360,
                 "lektion.minutes خارج از بازهٔ مجاز است.", errors)
    vocab = pack.get("vocab")
    if not isinstance(vocab, list) or not vocab:
        errors.append("vocab باید فهرست غیرخالی باشد.")
    else:
        for v_index, entry in enumerate(vocab):
            where = f"vocab[{v_index}]"
            if not isinstance(entry, dict):
                errors.append(f"{where} باید شیء باشد.")
                continue
            kind = entry.get("kind")
            _require(kind in {"lexeme", "phrase"}, f"{where}: kind نامعتبر.", errors)
            if kind == "phrase":
                _require(_text(entry.get("surface")) and _text(entry.get("meaning_fa")), f"{where}: عبارت به surface و meaning_fa نیاز دارد.", errors)
            else:
                _require(entry.get("pos") in {"noun", "verb", "verb_phrase"}, f"{where}: pos نامعتبر.", errors)
                _require(_text(entry.get("base_form")) and _text(entry.get("meaning_fa")), f"{where}: واژه به base_form و meaning_fa نیاز دارد.", errors)
                if entry.get("pos") == "noun":
                    _require(entry.get("article") in {"der", "die", "das"}, f"{where}: اسم به آرتیکل معتبر نیاز دارد.", errors)
    exercise_by_key = _validate_exercises(pack, errors)
    media_by_ref = _validate_media(pack, errors)
    orders = [item.get("order") for item in pack.get("exercises") or []]
    numeric = [order for order in orders if isinstance(order, int)]
    if len(numeric) != len(set(numeric)):
        errors.append("order تمرین‌ها باید در هر پک یکتا باشد.")
    _validate_nights(pack, exercise_by_key, media_by_ref, errors)
    _validate_listening_media(exercise_by_key, media_by_ref, errors)
    _validate_pedagogy(pack, exercise_by_key, errors)
    if not errors and pack.get("learning_schema_version") == MOBILE_VERSION:
        errors.extend(mobile_gaps(pack))
    return errors


def spec_from_pack(pack: dict) -> dict:
    lektion = pack["lektion"]
    course = pack["course"]
    return {
        "course_title_fa": course["title_fa"],
        "course_title_de": course.get("title_de", ""),
        "course_description_fa": course.get("description_fa", ""),
        "level": course.get("level") or "A1",
        "unit_order": lektion["number"],
        "unit_title_fa": lektion["unit_title_fa"],
        "unit_title_de": lektion.get("unit_title_de", ""),
        "slug": lektion["slug"],
        "title_fa": lektion["title_fa"],
        "title_de": lektion.get("title_de", ""),
        "topic": lektion["topic"],
        "minutes": lektion.get("minutes", 300),
        "summary_fa": lektion["summary_fa"],
        "objectives": [tuple(row) for row in lektion["objectives"]],
        "vocab": pack.get("vocab", []),
        "dialog": pack.get("dialog") or None,
        "exercises": pack.get("exercises", []),
    }

