"""Compose the mobile sequence from authored B1 teaching and stimuli."""
import re
from copy import deepcopy

from .b1_deep import goal as deep_goal, lesson as deep_lesson
from .b1_deep.build import (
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


FINAL_SPEAKING = _speaking_beat(
    "b1-mobile-final-talk", "گفتار · دوستان قدیمی و برنامهٔ آینده",
    "از یک دوست قدیمی بگو، پیشنهاد دیدار بده و از طرف مقابل یک سؤال بپرس.",
    "Ich habe letzte Woche ein altes Foto von meiner Schulfreundin Nina gefunden. Wir haben uns seit fünf Jahren "
    "nicht gesehen und wollen uns im Sommer treffen. Wollen wir am Wochenende zusammen einen Kaffee trinken?",
    ("Hast du noch Kontakt zu deinen Schulfreunden?", "Was machst du im Sommer?", "Wollen wir uns bald treffen?"),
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
    word_context_key = f"b1-study-{number:02d}-word-context-{index}"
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
    for offset, row in enumerate(words[1:4], 1):
        key = f"{word_context_key}-{offset}"
        if any(item["key"] == key for item in pack["exercises"]):
            continue
        word = row["word"]
        noun = word.split(" ")[-1]
        frame = "___"
        accepted = word
        for candidate in dict.fromkeys((word, noun)):
            match = re.search(rf"(?<![\w-]){re.escape(candidate)}(?![\w-])", row["de"], re.IGNORECASE)
            if match:
                left, right = match.span()
                frame = row["de"][:left] + "___" + row["de"][right:]
                accepted = match.group()
                break
        pack["exercises"].append({
            "key": key,
            "kind": "typed_recall",
            "skill": "vocabulary",
            "stage": "learn",
            "requires": {"goals": [goal], "words": []},
            "prompt": {
                "title_fa": "واژه را از حافظه در جمله بگذار",
                "question_fa": row["fa"],
                "template_de": frame,
            },
            "policy": {
                "answer_kind": "text",
                "accepted": [accepted],
                "display_answer": row["de"],
                "correct_note_fa": f"واژهٔ «{word}» را در جمله به کار بردی.",
                "wrong_note_fa": f"واژهٔ «{word}» یعنی «{row['meaning']}»؛ جمله را دوباره بساز.",
            },
        })
    return [
        built["items"][key]
        for key in [*built["active"], *(key for key in built["extras"] if key not in built["active"])]
        if key in built["items"]
    ]


def _teach(pack, beat, number, index, goal, words, deep=None):
    if deep:
        return _teach_deep(pack, beat, number, index, goal, words, deep)
    raise ValueError(f"Lektion {number}: محتوای عمیق هدف {index} پیدا نشد.")


def apply_mobile_sequence(pack, vocabulary, word_examples):
    number = pack["lektion"]["number"]
    prefix = f"b1-study-{number:02d}"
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
        goal = f"b1-mobile-{number:02d}-{index}"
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
        ("friend", "پیام دوست قدیمی",
         "Hallo Sara, wie geht es dir? Ich habe unser altes Foto gefunden und musste sofort an die Schulzeit denken. "
         "Wir haben uns seit fünf Jahren nicht gesehen! Hast du im Sommer Zeit für ein Treffen? Liebe Grüße, Nina",
         "نینا چرا به سارا پیام داده است؟", ("برای پیشنهاد دیدار", "برای فروش بلیت", "برای پرسیدن نشانی"),
         "جملهٔ «Hast du im Sommer Zeit für ein Treffen?» پیشنهاد دیدار است."),
        ("school", "سیستم مدرسه در آلمان",
         "In Deutschland entscheiden sich Kinder am Ende der Grundschule für einen Schultyp: Mittelschule, Realschule oder Gymnasium. "
         "Das Gymnasium führt zum Abitur, mit dem man an der Universität studieren kann.",
         "برای تحصیل در دانشگاه کدام مدرک لازم است؟", ("Abitur", "Hauptschulabschluss", "Mittlere Reife"),
         "در متن آمده: Das Gymnasium führt zum Abitur, mit dem man an der Universität studieren kann."),
        ("flat", "آگهی اتاق در خانه مشترک",
         "Zimmer in WG frei ab 1. September. 18 m², möbliert, 420 Euro plus Nebenkosten. "
         "Die Wohnung liegt im dritten Stock, direkt am Park. Kontakt nur abends ab 18 Uhr.",
         "اتاق از چه زمانی آزاد می‌شود؟", ("از اول سپتامبر", "از اول اکتبر", "از اول ژوئیه"),
         "در آگهی نوشته شده: Zimmer in WG frei ab 1. September."),
        ("workshop", "اعلان کارگاه",
         "Workshop „Bewerbung schreiben“ am Samstag, 10–14 Uhr. Wir üben Lebenslauf und Anschreiben. "
         "Die Teilnahme ist kostenlos, aber die Anmeldung ist bis Mittwoch nötig.",
         "تا چه زمانی باید ثبت‌نام کرد؟", ("تا چهارشنبه", "تا شنبه", "تا پایان ماه"),
         "در متن آمده: die Anmeldung ist bis Mittwoch nötig."),
    )
    for key, title, text, question, options, explanation in prompts:
        item = _choice(f"b1-mobile-final-reading-{key}", question, [{"fa": option} for option in options],
                       explanation, skill="reading", kind="reading_question")
        item["stage"] = "assessment"
        item["prompt"].update(title_fa=title, text_de=text)
        yield item

def _final_listening():
    scripts = (
        ("school", "starten-b1:KB:L12:B_2_3", "یوناس برای شاگردان چه چیزی را توضیح می‌دهد؟",
         ("نظام آموزشی آلمان", "برنامهٔ گردش مدرسه", "قوانین کلاس"),
         "در ابتدای رونوشت آمده: möchte ich ein paar Worte über unser Schulsystem hier in Deutschland sagen."),
        ("career", "starten-b1:KB:L12:B_7", "یوناس پیش از دانشگاه چه مسیری را رفت؟",
         ("Realschule، آموزش حرفه‌ای و سپس Abitur شبانه", "Gymnasium و سپس دانشگاه", "فقط Hauptschule"),
         "یوناس می‌گوید: ich war ja auf der Realschule … eine Ausbildung zum Fremdsprachenkorrespondenten … Abitur an der Abendschule nachgemacht."),
        ("bike", "starten-b1:KB:L12:C_7", "چه چیزی در دوچرخهٔ برقی آن‌ها ویژه است؟",
         ("موتور کوچک در چارچوب پنهان است", "سه چرخ دارد", "تاشو است"),
         "در رونوشت آمده: der neue Elektromotor … verschwindet vollständig im Rahmen."),
        ("coach", "starten-b1:KB:L12:XTRA_PRUEFUNG_HOEREN_1", "اولین توصیهٔ مشاور شغلی چیست؟",
         ("برای تصمیم‌گیری وقت بگذارید", "همان سال در دانشگاه ثبت‌نام کنید", "نظر والدین را مقدم بدانید"),
         "او می‌گوید: Lassen Sie sich Zeit! Denn die Entscheidungen … beeinflussen Ihre Zukunft."),
    )
    for key, media_ref, question, options, explanation in scripts:
        item = _choice(f"b1-mobile-final-listening-{key}", question, [{"fa": option} for option in options],
                       explanation, skill="listening", kind="listening_choice")
        item["stage"] = "assessment"
        item["prompt"].update(title_fa="شنیدن · موقعیت", media_ref=media_ref, help_after_answer=True)
        yield item

def _final_writing():
    tasks = (
        ("friend", "پیام به دوست قدیمی",
         "در سه جمله به دوست قدیمی‌ات بنویس: از پیامش تشکر کن، دیدار را پیشنهاد بده و یک زمان پیشنهاد کن.",
         "Hallo Nina, danke für deine Nachricht! Ich habe mich sehr gefreut. Wollen wir uns im Juli am Wochenende treffen?",
         ["تشکر کردم.", "پیشنهاد دیدار داده‌ام.", "یک زمان پیشنهاد کرده‌ام."]),
        ("school", "ایمیل به مدرسه زبان",
         "در سه جمله از یک مدرسهٔ زبان بپرس: دوره‌های B1 چه زمانی شروع می‌شوند، هزینه چقدر است و آیا مدرک می‌دهند.",
         "Guten Tag, wann beginnen Ihre B1-Kurse? Was kostet der Kurs? Bekomme ich am Ende ein Zertifikat? Viele Grüße",
         ["زمان شروع را پرسیدم.", "قیمت را پرسیدم.", "مدرک را پرسیدم."]),
        ("invite", "پاسخ به دعوت",
         "به دعوت دوستت پاسخ بده: تشکر کن، بپذیر و بگو چه چیزی می‌آوری.",
         "Hallo Tim, vielen Dank für die Einladung! Ich komme gern am Samstag. Ich bringe einen Salat mit.",
         ["تشکر کردم.", "دعوت را پذیرفتم.", "گفتم چه می‌آورم."]),
        ("workshop", "پست دربارهٔ کارگاه",
         "در سه جمله دربارهٔ یک کارگاه بنویس: موضوع، زمان و اینکه برای چه کسانی مناسب است.",
         "Am Samstag besuche ich einen Workshop zum Thema Bewerbung. Er dauert von 10 bis 14 Uhr. Der Workshop ist ideal für alle, die einen Job suchen.",
         ["موضوع را نوشتم.", "زمان را نوشتم.", "مخاطب مناسب را نوشتم."]),
    )
    for key, title, task, model, checklist in tasks:
        yield {
            "key": f"b1-mobile-final-writing-{key}", "kind": "free_writing", "skill": "writing",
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
