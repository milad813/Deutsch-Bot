"""Compose the mobile sequence from authored A1 teaching and stimuli."""
import re
from copy import deepcopy

from .a1_deep import goal as deep_goal, lesson as deep_lesson
from .a1_deep.build import (
    build_goal_items,
    build_reading_pair,
    build_review_item,
    build_tts_listening,
)

MOBILE_VERSION = 2


def _activity(item, kind="drill", **payload):
    return {
        "stable_key": item["key"], "type": kind, "exercise_key": item["key"],
        "minutes": 1, "payload": payload,
    }


def _choice(key, question, options, explanation, *, frame="", source="", skill="grammar", kind="cloze_choice"):
    return {
        "key": key, "kind": kind, "skill": skill, "stage": "learn",
        "prompt": {"title_fa": "تمرین امشب", "question_fa": question, "template_de": frame, "source_de": source},
        "options": [(option, index == 0) for index, option in enumerate(options)],
        "policy": {"answer_kind": "option", "display_answer": options[0].get("de") or options[0]["fa"],
                   "correct_note_fa": explanation, "wrong_note_fa": explanation},
    }


def _order(key, de, fa, explanation, *, skill="grammar"):
    tokens = de.split()
    return {
        "key": key, "kind": "reorder", "skill": skill, "stage": "learn",
        "prompt": {"title_fa": "جمله را بساز", "question_fa": fa, "tokens": tokens},
        "policy": {"answer_kind": "token_order", "correct_order": list(range(len(tokens))),
                   "display_answer": de, "correct_note_fa": explanation, "wrong_note_fa": explanation},
    }


def _context_glossary(text, vocabulary):
    return [
        {"de": row["german"], "fa": row["persian"]}
        for row in vocabulary
        if (surface := row["german"].casefold())
        and re.search(rf"(?<!\w){re.escape(surface)}(?!\w)", text.casefold())
    ][:10]


def _add(pack, item, goal, variant, *, words=()):
    item["requires"] = {"goals": [goal], "words": list(words)}
    item["prompt"].update(study_goal=goal, practice_format=variant)
    pack["exercises"].append(item)
    return item


def _adapt_media(pack, base, goal, vocabulary):
    item = deepcopy(base)
    item["key"] += "-mobile"
    item.pop("order", None)
    item["prompt"].pop("help_after_answer", None)  # reading has glosses before the attempt
    if item["skill"] == "listening":
        item["prompt"].update(help_after_answer=True, reveal_transcript=True)
    else:
        item["prompt"]["text_fa_after_answer"] = True
        item["prompt"]["glossary"] = _context_glossary(item["prompt"]["text_de"], vocabulary)
    item["policy"].setdefault("correct_note_fa", "جواب را در همان متن یا گفت‌وگو پیدا کن و یک بار دیگر از روی آن مرور کن.")
    item["policy"].setdefault("wrong_note_fa", "متن یا رونوشت را دوباره مرور کن و ببین کدام بخش جواب را مشخص می‌کند.")
    return _add(pack, item, goal, "comprehension")


def _speaking_beat(key, title, task, model, lines=None):
    mode = "dialog" if lines else "talk"
    return {
        "stable_key": key, "type": "input", "minutes": 4,
        "payload": {"speaking": True, "speaking_mode": mode, "task_slug": key,
                    "title_fa": title, "task_fa": task, "model_de": model,
                    "lines": [{"speaker": "A", "de": line} for line in (lines or [])],
                    "checklist_fa": ["پیام را کامل و قابل‌فهم گفتم."]},
    }


# The final speaking task is introduced at the end of the cumulative check.
FINAL_SPEAKING = _speaking_beat(
    "a1-mobile-final-talk", "گفتار · ثبت‌نام در کلاس عصر",
    "مسئول ثبت‌نام از تو سه سؤال می‌پرسد. پاسخ‌ها را بلند بگو. بعد از نوبت سوم بپرس کلاس چه ساعتی شروع می‌شود.",
    "Guten Tag. Ich heiße Mina Wolf. Ich wohne in Bonn. Meine Nummer ist null eins sieben sechs, vier zwei fünf. "
    "Um wie viel Uhr beginnt der Kurs?",
    ("Guten Abend! Wie heißen Sie?", "Wo wohnen Sie?", "Wie ist Ihre Telefonnummer?"),
)["payload"]


def _apply_deep_words(beat, deep):
    payload = beat["payload"]
    deep_words = [
        {"de": label, "fa": meaning, "role": role}
        for label, meaning, role in (deep.get("words") or [])
    ]
    seen = {word["de"] for word in deep_words}
    existing = [
        word for word in payload.get("words") or []
        if isinstance(word, dict) and word.get("de") and word["de"] not in seen
    ]
    payload["words"] = [*deep_words, *existing]


def _teach_deep(pack, beat, number, index, goal, words, deep):
    payload = beat["payload"]
    built = build_goal_items(number, index, goal, deep.get("practice") or {}, [row["word"] for row in words])
    for item in built["items"].values():
        item.pop("order", None)
        pack["exercises"].append(item)
    beat["minutes"] = 14
    beat["introduces"] = [goal]
    examples = deep.get("examples") or []
    payload.update(
        mobile_version=MOBILE_VERSION,
        study_goal=goal,
        title_fa=deep["title_fa"],
        title_de=deep.get("title_de", ""),
        situation_fa=deep.get("situation_fa", ""),
        body_fa=deep["body_fa"],
        sections=deep.get("sections") or [],
        tables=deep.get("tables") or [],
        pitfalls=[
            {"wrong_de": wrong, "right_de": right, "why_fa": why}
            for wrong, right, why in (deep.get("pitfalls") or [])
        ],
        examples=[{"de": de, "fa": fa, "compare": row < 2} for row, (de, fa) in enumerate(examples)],
        worked=deep["worked"],
        tip_fa=deep.get("tip_fa", ""),
        common_error_fa=deep.get("common_error_fa", ""),
        vocab_examples=words,
        study_words=[row["word"] for row in words],
        extra_practice=list(built["extras"]),
    )
    if deep.get("table"):
        payload["table"] = deep["table"]
    if deep.get("visual"):
        payload["visual"] = deep["visual"]
    if deep.get("visual_document"):
        payload["visual_document"] = deep["visual_document"]
    if index == 1 and deep.get("alphabet"):
        payload["alphabet"] = list("ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÜß")
    payload["words"] = [
        {"de": row["word"], "fa": row["meaning"], "en": row.get("meaning_en", ""), "role": "core"} for row in words
    ] + [
        {"de": row["de"], "fa": row["fa"], "role": row["role"]}
        for row in payload.get("words") or []
        if row["de"] not in payload["study_words"]
    ]
    word_context_key = f"a1-study-{number:02d}-word-context-{index}"
    if not any(item["key"] == word_context_key for item in pack["exercises"]):
        created = False
        for row in words:
            word = row["word"]
            noun = word.split(" ")[-1]
            for candidate in dict.fromkeys((word, noun)):
                match = re.search(rf"(?<![\w-]){re.escape(candidate)}(?![\w-])", row["de"], re.IGNORECASE)
                if not match:
                    continue
                left, right = match.span()
                frame = row["de"][:left] + "___" + row["de"][right:]
                if candidate.casefold() in frame.casefold():
                    continue
                pack["exercises"].append({
                    "key": word_context_key,
                    "kind": "typed_recall",
                    "skill": "vocabulary",
                    "stage": "learn",
                    "prompt": {
                        "title_fa": "واژه را از حافظه در جمله بگذار",
                        "question_fa": row["fa"],
                        "template_de": frame,
                    },
                    "policy": {
                        "answer_kind": "text",
                        "accepted": [match.group()],
                        "display_answer": row["de"],
                        "correct_note_fa": f"ترکیب {word} را در جمله یادآوری کردی.",
                        "wrong_note_fa": f"ترکیب {word} را یک‌جا بلند بگو و دوباره از حفظ بنویس.",
                    },
                })
                created = True
                break
            if created:
                break
        if not created:
            row = words[0]
            pack["exercises"].append({
                "key": word_context_key,
                "kind": "typed_recall",
                "skill": "vocabulary",
                "stage": "learn",
                "prompt": {
                    "title_fa": "واژه را از حافظه بنویس",
                    "question_fa": f"واژه را از حفظ بنویس: {row['meaning']}",
                    "template_de": "___",
                },
                "policy": {
                    "answer_kind": "text",
                    "accepted": [row["word"]],
                    "display_answer": row["word"],
                    "correct_note_fa": f"{row['word']} یعنی «{row['meaning']}».",
                    "wrong_note_fa": f"{row['word']} یعنی «{row['meaning']}».",
                },
            })
    return [built["items"][key] for key in built["active"]]


def _teach(pack, beat, number, index, goal, words, deep=None):
    if deep:
        return _teach_deep(pack, beat, number, index, goal, words, deep)
    raise ValueError(f"Lektion {number}: محتوای عمیق هدف {index} پیدا نشد.")


def apply_mobile_sequence(pack, vocabulary, word_examples):
    number = pack["lektion"]["number"]
    prefix = f"a1-study-{number:02d}"
    pack["learning_schema_version"] = MOBILE_VERSION
    bank = {item["key"]: item for item in pack["exercises"]}
    teach_blocks = []
    for night in pack["nights"]:
        for beat in night["beats"]:
            if beat["type"] == "teach" and beat["payload"].get("reference_fa"):
                # Lektion 12 moves its fourth teaching block into night 3.
                teach_blocks.append((night, beat))
    goals = []
    mobile_nights = {night["number"]: [] for night in pack["nights"]}
    for index, (night, beat) in enumerate(teach_blocks, 1):
        goal = f"a1-mobile-{number:02d}-{index}"
        goals.append(goal)
        deep = deep_goal(number, index)
        if deep:
            _apply_deep_words(beat, deep)
        words = word_examples(beat["payload"], vocabulary)
        active = _teach(pack, beat, number, index, goal, words, deep)
        path = mobile_nights[night["number"]]
        path.append(beat)
        typed_items = [item for item in active if item["kind"] == "cloze_typed"]
        for item in active:
            if item["kind"] == "cloze_typed":
                continue
            path.append(_activity(item))
            path[-1]["minutes"] = 2
        if deep:
            tts = build_tts_listening(goal, deep["tts"], 4000 + number * 10 + index)
            tts.pop("order", None)
            pack["exercises"].append(tts)
            path.append(_activity(tts))
            path[-1]["minutes"] = 3
            if index == 2 and (extra_reading := deep_lesson(number).get("extra_reading")):
                for item in build_reading_pair(number, extra_reading, list(goals)):
                    item.pop("order", None)
                    pack["exercises"].append(item)
                    path.append(_activity(item))
                    path[-1]["minutes"] = 3
        media_keys = {
            1: (f"{prefix}-audio-1-gist",), 2: (),
            3: (f"{prefix}-audio-2-gist",), 4: (f"{prefix}-story-gist", f"{prefix}-document-gist"),
        }[index]
        for media_key in media_keys:
            media = _adapt_media(pack, bank[media_key], goal, vocabulary)
            if index == 4:
                media["requires"]["goals"] = list(goals)
            path.append(_activity(media))
            path[-1]["minutes"] = 3
            detail = _adapt_media(pack, bank[media_key.removesuffix("-gist") + "-detail"], goal, vocabulary)
            if index == 4:
                detail["requires"]["goals"] = list(goals)
            beat["payload"]["extra_practice"].append(detail["key"])
        for item in typed_items:
            path.append(_activity(item))
            path[-1]["minutes"] = 3
        spoken = next((candidate for candidate in night["beats"]
                       if candidate["stable_key"] == f"{prefix}-{'talk' if index == 2 else 'dialog'}"), None)
        if index == 4 and spoken:
            spoken["minutes"] = 4
            path.append(spoken)
        else:
            example = beat["payload"]["examples"][0]
            task = f"به آلمانی بگو «{example['fa']}». سپس با تغییر یک کلمه نمونهٔ خودت را بساز."
            model = example["de"]
            if (number, index) == (1, 1):
                task = "فرض کن هم‌کلاسی تازه‌ای روبه‌روی توست. سلام کن و نام واقعی خودت را به آلمانی بگو."
                model = "Hallo! Ich heiße Mina."
            path.append(_speaking_beat(f"{goal}-speak", "بلند بگو", task, model))
            if index == 2:
                path[-1]["minutes"] = 5
        wrap = next(candidate for candidate in night["beats"][::-1] if candidate["type"] == "wrap")
        topic = deep["title_fa"]
        wrap["payload"]["summary_fa"] = f"امشب تمرین کردی: {topic}."
        night["focus_fa"] = topic
    for night in pack["nights"]:
        chosen = mobile_nights[night["number"]]
        wrap = night["beats"][-1]
        if not chosen:
            if summary := deep_lesson(number).get("summary"):
                summary_beat = next(beat for beat in night["beats"] if beat["type"] == "teach")
                summary_beat["minutes"] = 12
                summary_beat["introduces"] = []
                payload = summary_beat["payload"]
                payload.pop("introduces", None)
                payload.update(
                    mobile_version=MOBILE_VERSION,
                    title_fa=summary["title_fa"],
                    title_de=summary.get("title_de", ""),
                    situation_fa=summary.get("situation_fa", ""),
                    body_fa=summary["body_fa"],
                    sections=summary.get("sections") or [],
                    tables=summary.get("tables") or [],
                    pitfalls=[
                        {"wrong_de": wrong, "right_de": right, "why_fa": why}
                        for wrong, right, why in (summary.get("pitfalls") or [])
                    ],
                    examples=[
                        {"de": de, "fa": fa, "compare": row < 2}
                        for row, (de, fa) in enumerate(summary.get("examples") or [])
                    ],
                    tip_fa=summary.get("tip_fa", ""),
                    common_error_fa=summary.get("common_error_fa", ""),
                )
                if summary.get("table"):
                    payload["table"] = summary["table"]
                chosen.append(summary_beat)
                for review_index, spec in enumerate(summary.get("practice") or [], 1):
                    item = build_review_item(number, review_index, goals, spec)
                    item.pop("order", None)
                    pack["exercises"].append(item)
                    chosen.append(_activity(item, "assessment"))
                    chosen[-1]["minutes"] = 2
            # Consolidation samples, drawn only from previously taught goals.
            for goal in goals:
                original = next(item for item in pack["exercises"] if item["key"] == f"{goal}-extra-build")
                check = deepcopy(original)
                check["key"] = f"{goal}-check"
                check["stage"] = "assessment"
                check.pop("order", None)
                chosen.append(_activity(_add(pack, check, goal, "construction"), "assessment"))
                chosen[-1]["minutes"] = 2
        if night["number"] == 5:
            if number == 1:
                address = _order("a1-mobile-01-contact-check", "Meine Adresse ist Hauptstraße 5.",
                                 "نشانی من خیابان اصلی، پلاک ۵ است.", "اول Meine Adresse، سپس ist و بعد نام خیابان و پلاک می‌آید.")
                address["stage"] = "assessment"
                chosen.append(_activity(_add(pack, address, goals[-1], "construction"), "assessment"))
                chosen[-1]["minutes"] = 2
            for source in bank.values():
                if source["kind"] != "free_writing" or source.get("stage") == "assessment":
                    continue
                item = deepcopy(source)
                item.pop("order", None)
                item["key"] += "-mobile"
                _add(pack, item, goals[-1], "writing")
                item["requires"]["goals"] = list(goals)
                chosen.append(_activity(item, "production",
                                        prompt_fa=item["prompt"].get("task_fa") or item["prompt"]["question_fa"]))
                chosen[-1]["minutes"] = 5
            if number in {4, 8}:
                source = bank[f"{prefix}-checkpoint-gist"]
                reading = _adapt_media(pack, source, goals[-1], vocabulary)
                chosen.insert(0, _activity(reading, "assessment", independent_check=True))
        night["beats"] = [*chosen, wrap]
        wrap["minutes"] = 2
        wrap["payload"]["mobile_version"] = MOBILE_VERSION
        night["estimated_minutes"] = max(20, sum(beat["minutes"] for beat in night["beats"]))
    pack["lektion"]["minutes"] = sum(night["estimated_minutes"] for night in pack["nights"])
    if number == 12:
        pack["final_speaking"] = FINAL_SPEAKING
        for item in final_assessment_items():
            _add(pack, item, goals[-1], "writing" if item["skill"] == "writing" else "comprehension")


def _final_reading():
    prompts = (
        ("train", "پیام تازه از ایستگاه",
         "Hallo Mina, mein Zug fährt um 17:40 Uhr von Gleis 3. Ich bin schon am Bahnhof. Bis gleich! Inga",
         "اینگا چه چیزی را به مینا اطلاع می‌دهد؟", ("زمان حرکت قطار", "قیمت غذا", "نشانی مطب"),
         "در پیام شمارهٔ خط و زمان حرکت نوشته شده است."),
        ("opening", "تابلوی داروخانه",
         "Apotheke am Markt\nMontag bis Freitag: 8–18 Uhr\nSamstag: 9–12 Uhr\nSonntag geschlossen",
         "کدام زمان برای رفتن به این داروخانه مناسب است؟", ("شنبه ساعت ده صبح", "یکشنبه ساعت ده صبح", "شنبه ساعت چهار عصر"),
         "داروخانه شنبه فقط از ساعت ۹ تا ۱۲ باز است و یکشنبه تعطیل است."),
        ("class", "اطلاعیهٔ کلاس",
         "Deutschkurs A1\nDer Kurs beginnt am 5. Mai.\nBitte bringen Sie am ersten Tag ein Heft und einen Stift mit.",
         "روز اول کلاس چه چیزهایی باید همراهت باشد؟", ("دفتر و قلم", "کارت و کلید", "کتاب و بلیت"),
         "ein Heft und einen Stift یعنی یک دفتر و یک قلم."),
    )
    for key, title, text, question, options, explanation in prompts:
        item = _choice(f"a1-mobile-final-reading-{key}", question, [{"fa": option} for option in options],
                       explanation, skill="reading", kind="reading_question")
        item["stage"] = "assessment"
        item["prompt"].update(title_fa=title, text_de=text)
        yield item


def _final_listening():
    scripts = (
        ("clock", "Der Termin am Montag ist um neun Uhr. Am Dienstag haben wir geschlossen.",
         "وقت ملاقات چه زمانی است؟", ("دوشنبه ساعت نه", "سه‌شنبه ساعت نه", "دوشنبه ساعت ده"),
         "am Montag یعنی دوشنبه و um neun Uhr یعنی ساعت نه."),
        ("price", "Guten Tag! Ein Tee und zwei Brötchen, bitte. Das macht fünf Euro achtzig.",
         "مشتری در مجموع چقدر می‌پردازد؟", ("۵ یورو و ۸۰ سنت", "۸ یورو و ۵۰ سنت", "۵ یورو"),
         "در این سفارش fünf Euro achtzig یعنی پنج یورو و هشتاد سنت."),
        ("travel", "Mina, der Bus kommt heute nicht. Nimm bitte die Bahn. Wir treffen uns am Bahnhof.",
         "مینا باید با چه وسیله‌ای برود؟", ("قطار", "اتوبوس", "تاکسی"),
         "گوینده می‌گوید اتوبوس نمی‌آید و از مینا می‌خواهد با قطار برود."),
    )
    for key, audio, question, options, explanation in scripts:
        item = _choice(f"a1-mobile-final-listening-{key}", question, [{"fa": option} for option in options],
                       explanation, skill="listening", kind="listening_choice")
        item["stage"] = "assessment"
        item["prompt"].update(title_fa="پیام شنیداری تازه", audio_de=audio, help_after_answer=True)
        yield item


def _final_writing():
    return {
        "key": "a1-mobile-final-writing", "kind": "free_writing", "skill": "writing", "stage": "assessment",
        "prompt": {"title_fa": "پاسخ به دعوت",
                   "text_de": "Hallo! Kommst du am Freitag um sechs ins Café am Markt? Viele Grüße, Inga",
                   "task_fa": "در سه جمله به اینگا جواب بده. تشکر کن، بگو جمعه نمی‌توانی و شنبه عصر را پیشنهاد بده."},
        "policy": {"answer_kind": "text", "free_text": True, "min_words": 8,
                   "model_de": "Hallo Inga, danke für deine Einladung! Am Freitag kann ich leider nicht. Hast du am Samstagabend Zeit?",
                   "checklist_fa": ["تشکر کردم.", "گفتم جمعه نمی‌توانم بیایم.", "شنبه عصر را پیشنهاد دادم."]},
    }


def final_assessment_items():
    return (*_final_listening(), *_final_reading(), _final_writing())


def mobile_gaps(pack):
    if pack.get("learning_schema_version") != MOBILE_VERSION:
        return []
    known = {}
    errors = []
    exercises = {item["key"]: item for item in pack["exercises"]}
    active = {beat.get("exercise_key") for night in pack["nights"] for beat in night["beats"]}
    for night in sorted(pack["nights"], key=lambda row: row["number"]):
        for beat in night["beats"]:
            payload = beat.get("payload") or {}
            if goal := payload.get("study_goal"):
                if goal in known or len(payload.get("examples", [])) < 4 or not payload.get("worked"):
                    errors.append(f"{goal}: missing or duplicate teaching")
                known[goal] = set(payload.get("study_words", []))
                keys = payload.get("extra_practice", [])
                if len(set(keys)) < 3 or len(set(keys)) != len(keys) or any(key not in exercises for key in keys):
                    errors.append(f"{goal}: incomplete extra practice")
                for optional_key in (*keys, f"{goal}-recall-7d", f"{goal}-recall-30d"):
                    required = exercises.get(optional_key, {}).get("requires", {})
                    required_goals = set(required.get("goals", []))
                    if (goal not in required_goals or not required_goals <= known.keys()
                            or not set(required.get("words", ())) <= set().union(*(known.get(code, set()) for code in required_goals))):
                        errors.append(f"{optional_key}: missing prerequisite or exercise")
            if key := beat.get("exercise_key"):
                required = exercises[key].get("requires", {})
                goals = required.get("goals", [])
                if (not goals or not set(goals) <= known.keys()
                        or not set(required.get("words", [])) <= set().union(*(known.get(goal, set()) for goal in goals))):
                    errors.append(f"{key}: prerequisite has not been taught")
    for goal in known:
        formats = {item["prompt"].get("practice_format") for item in exercises.values()
                   if item["prompt"].get("study_goal") == goal and item["key"] in active}
        if not {"recognition", "cloze", "construction"} <= formats:
            errors.append(f"{goal}: incomplete core practice")
    if len(known) != 4:
        errors.append("هر Lektion باید چهار هدف تدریس شده داشته باشد.")
    required_items = [exercises[key] for key in active if key]
    touch = sum(item["policy"]["answer_kind"] in {"option", "token_order"} for item in required_items)
    if not required_items or touch / len(required_items) < .8:
        errors.append("حداقل ۸۰٪ تمرین‌های الزامی باید با لمس انجام شوند.")
    return errors
