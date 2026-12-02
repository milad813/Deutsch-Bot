"""Compose the mobile sequence from authored A2 teaching and stimuli."""
import re
from copy import deepcopy

from .a2_deep import goal as deep_goal, lesson as deep_lesson
from .a2_deep.build import (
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
    "a2-mobile-final-talk", "گفتار · برنامهٔ سفر",
    "مشاور دفتر گردشگری سه سؤال می‌پرسد. پاسخ‌ها را بلند بگو و از او بپرس بلیت رفت و برگشت چند است.",
    "Im Sommer fahre ich mit dem Zug an die Ostsee. Ich packe eine Badehose, Sonnencreme und ein Buch ein. "
    "Ich freue mich auf das Meer. Was kostet ein Ticket hin und zurück?",
    ("Wohin fahren Sie im Urlaub?", "Was packen Sie ein?", "Worauf freuen Sie sich?"),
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
        {"de": row["de"], "fa": row["fa"], "role": row.get("role") or "core"}
        for row in payload.get("words") or []
        if row["de"] not in payload["study_words"]
    ]
    word_context_key = f"a2-study-{number:02d}-word-context-{index}"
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
    prefix = f"a2-study-{number:02d}"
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
        goal = f"a2-mobile-{number:02d}-{index}"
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
                since = _order("a2-mobile-01-seit-check", "Seit einem Jahr lerne ich Deutsch.",
                               "یک سال است آلمانی می‌خوانم.", "بعد از seit اسم در Dativ می‌آید: einem Jahr.")
                since["stage"] = "assessment"
                chosen.append(_activity(_add(pack, since, goals[-1], "construction"), "assessment"))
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
        ("airport", "بلیت فرودگاه",
         "Ankunft am Flughafen\nS-Bahn-Linien 1 und 8: ungefähr 35 Minuten in die Stadt.\n"
         "Airport-City-Day-Ticket: für bis zu fünf Personen gültig, 23,90 Euro.",
         "این بلیت برای چند نفر معتبر است؟", ("تا پنج نفر", "فقط یک نفر", "تا ده نفر"),
         "در متن آمده: für bis zu fünf Personen gültig."),
        ("hotel", "ایمیل هتل",
         "Hallo Frau Wolf, Ihr Zimmer ist ab 15 Uhr fertig. Das Frühstück ist von 7 bis 10 Uhr. "
         "Den Schlüssel bekommen Sie an der Rezeption. Viele Grüße, Hotel Strandblick",
         "کلید اتاق را از کجا می‌گیری؟", ("از پذیرش", "از رستوران", "از فرودگاه"),
         "Den Schlüssel bekommen Sie an der Rezeption."),
        ("apartment", "آگهی خانهٔ تعطیلات",
         "Ferienwohnung am Meer\nZwei Zimmer, Küche, Bad. Der Strand ist 500 Meter entfernt. "
         "Fahrräder können Sie im Haus mieten. Ab 40 Euro pro Nacht.",
         "فاصلهٔ خانه تا ساحل چقدر است؟", ("۵۰۰ متر", "۵ کیلومتر", "۵۰ متر"),
         "Der Strand ist 500 Meter entfernt."),
        ("train", "اعلان قطار",
         "Zug nach Kiel: Gleis 3, Abfahrt 17:40 Uhr. Der Zug hat heute zehn Minuten Verspätung.",
         "قطار با چند دقیقه تأخیر حرکت می‌کند؟", ("۱۰ دقیقه", "۳ دقیقه", "۴۰ دقیقه"),
         "zehn Minuten Verspätung یعنی ده دقیقه تأخیر."),
    )
    for key, title, text, question, options, explanation in prompts:
        item = _choice(f"a2-mobile-final-reading-{key}", question, [{"fa": option} for option in options],
                       explanation, skill="reading", kind="reading_question")
        item["stage"] = "assessment"
        item["prompt"].update(title_fa=title, text_de=text)
        yield item


def _final_listening():
    scripts = (
        ("hotel", "starten-a2:KB:L12:2", "هتل کوکون کجاست؟",
         ("سمت راست، بعد از استخر", "سمت چپ، کنار ایستگاه", "روبروی فرودگاه"),
         "در رونوشت آمده: Dann kommen Sie am Schwimmbad vorbei. Das Hotel ist dann rechts."),
        ("trend", "starten-a2:KB:L12:3", "چند درصد از مردم در سفر کوتاه به دریا می‌روند؟",
         ("۹ درصد", "۳۷ درصد", "۷۶ درصد"),
         "در گزارش آمده: 9 Prozent fahren ans Meer."),
        ("class", "starten-a2:KB:L12:4", "چند نفر از هم‌کلاسی‌ها به کوه می‌روند؟",
         ("پنج نفر", "سه نفر", "ده نفر"),
         "در گزارش آمده: fünf Schüler fahren oft in die Berge."),
        ("route", "starten-a2:KB:L12:6", "رستوران «Goldmarie» کجاست؟",
         ("کنار میدان بازار", "در ایستگاه قطار", "در فرودگاه"),
         "در رونوشت آمده: Dann sehen Sie das Lokal. Es liegt direkt am Marktplatz."),
    )
    for key, media_ref, question, options, explanation in scripts:
        item = _choice(f"a2-mobile-final-listening-{key}", question, [{"fa": option} for option in options],
                       explanation, skill="listening", kind="listening_choice")
        item["stage"] = "assessment"
        item["prompt"].update(title_fa="شنیدن · موقعیت سفر", media_ref=media_ref, help_after_answer=True)
        yield item


def _final_writing():
    tasks = (
        ("postcard", "کارت پستال", "در سه جمله از تعطیلاتت بنویس: کجایی، چه می‌کنی و هوا چطور است.",
         "Hallo! Ich bin am Meer. Ich schwimme jeden Tag und lese viel. Das Wetter ist sonnig. Bis bald!",
         ["مقصد را نوشتم.", "یک فعالیت روزانه گفته‌ام.", "هوا را توصیف کرده‌ام."]),
        ("hotel", "ایمیل به هتل", "در سه جمله از هتل بپرس: اتاق چه زمانی آماده است، صبحانه تا چه ساعتی است و کلید را از کجا بگیر.",
         "Guten Tag, wann ist mein Zimmer fertig? Bis wann gibt es Frühstück? Wo bekomme ich den Schlüssel? Viele Grüße",
         ["زمان آماده شدن اتاق را پرسیدم.", "زمان صبحانه را پرسیدم.", "جای کلید را پرسیدم."]),
        ("answer", "پاسخ به دعوت سفر", "به دوستت جواب بده: تشکر کن، بگو با قطار می‌آیی و پیشنهاد بده شنبه صبح حرکت کنید.",
         "Hallo Inga, danke für die Einladung! Ich komme mit dem Zug. Wollen wir am Samstagmorgen fahren?",
         ["تشکر کردم.", "گفتم با قطار می‌آیم.", "زمان حرکت را پیشنهاد دادم."]),
        ("plans", "برنامهٔ سفر بعدی", "برنامهٔ سفر بعدی‌ات را در سه جمله بنویس: مقصد، وسیله و چه چیزی را بسته‌بندی می‌کنی.",
         "Im Winter fahre ich mit dem Zug in die Berge. Ich packe eine Skijacke und Handschuhe ein. Ich freue mich auf den Schnee.",
         ["مقصد را نوشتم.", "وسیله را نوشتم.", "چیزی که بسته‌بندی می‌کنم را نوشتم."]),
    )
    for key, title, task, model, checklist in tasks:
        yield {
            "key": f"a2-mobile-final-writing-{key}", "kind": "free_writing", "skill": "writing",
            "stage": "assessment",
            "prompt": {"title_fa": title, "task_fa": task},
            "policy": {"answer_kind": "text", "free_text": True, "min_words": 10,
                       "model_de": model, "checklist_fa": checklist},
        }


def final_assessment_items():
    return (*_final_listening(), *_final_reading(), *_final_writing())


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
