"""Build the revised self-study sequence from a private Starten Wir pack."""
from copy import deepcopy
import re

from apps.content.parsing import parse_article

from .a1_practice import BOOK_NOTES, CHUNK_EXAMPLES, GRAMMAR_PRACTICE, GRAMMAR_REFERENCES, SOUNDS
from .a1_audio import TRACKS, WORKBOOK_TRACKS
from .a1_situations import LESSONS, SPOKEN_MODELS, TRANSLATIONS
from .a1_teaching import GRAMMAR

GOETHE_SAMPLE = "https://www.goethe.de/en/m/spr/prf/ueb/pa1.html"
WORKBOOK_SOLUTIONS = "https://exercises.hueber.de/media/36/Starten_wir_A1_Loesungen_AB.pdf"
WORKBOOK = (
    ((5, "Schreiben Sie richtig", "نام‌ها را با حروف درست بازنویسی کن. سپس نام خودت را بنویس."),
     (8, "Ordnen Sie zu", "تکه‌های گفت‌وگو را به هم وصل کن و هر دو نقش را بلند بخوان."),
     (11, "das oder das ist?", "شکل مناسب را بنویس و یک شیء نزدیکت را معرفی کن."),
     (20, "Diktat", "دیکته را گوش کن و بنویس. در دور دوم کلمات دشوار را بررسی کن.")),
    ((23, "Formell oder informell?", "سلام‌ها را رسمی و خودمانی دسته‌بندی کن."),
     (25, "Betonen Sie richtig", "گوش کن، روی کلمهٔ دارای تکیه علامت بزن و آن را تکرار کن."),
     (30, "Familie", "شکل‌های Familienwörter را به زبان مربوط وصل کن و نمونهٔ فارسی را اضافه کن."),
     (34, "Ergänzen Sie er, es und sie", "ضمیر درست را بنویس و به اسم قبلی برگرد تا انتخابت را بررسی کنی.")),
    ((41, "Kreuzworträtsel", "خوراکی‌های عکس را در جدول بنویس و نامشان را با آرتیکل بگو."),
     (44, "Ergänzen Sie in 12a noch mehr Nomen", "به تمرین ۱۲الف چند اسم اضافه کن و جمعشان را بررسی کن."),
     (50, "Und Sie? Was lieben Sie?", "غذا، نوشیدنی و سبزی دلخواهت را در سه سطر شخصی بنویس."),
     (53, "Schreiben Sie die Zahlen", "عددها را با حروف بنویس و بعد بلند بخوان.")),
    ((59, "Kreuzworträtsel", "واژه‌های کار و زندگی را در جدول بازیابی کن."),
     (63, "XING-Portal", "جمله‌ها را به پرسش‌های پروفایل نسبت بده و یک پاسخ دربارهٔ خودت بنویس."),
     (67, "Was ist Ihre Lieblingsfarbe?", "پاسخ کامل خودت را با رنگ دلخواه بنویس."),
     (70, "Ordnen Sie zu und schreiben Sie", "واژه‌های سمت چپ و راست را به ترکیب طبیعی تبدیل کن و پایان فعل جداشدنی را بررسی کن.")),
    ((73, "Ordnen Sie die Verben zu", "برای فعالیت‌ها فعل مناسب را پیدا کن و دو ترکیب را کامل بخوان."),
     (77, "Was sind Ihre Hobbys?", "دو سرگرمی خودت را با عبارت کامل بنویس."),
     (81, "Und Sie? Was machen Sie gerne?", "با الگوی صفحه سه جملهٔ شخصی دربارهٔ سرگرمی‌ات بنویس."),
     (85, "Was können Sie am Wochenende machen?", "با können دو کار ممکن آخر هفته را بنویس.")),
    ((91, "Schreiben Sie mit Artikel", "مکان‌ها را به تصویر وصل کن و اسم و آرتیکل را با هم بنویس."),
     (95, "Und Sie? Wo wohnen Sie?", "در دو جمله خیابان یا محله‌ات را توصیف کن. پاسخ را در دفترت بنویس."),
     (98, "Diktat · Track 53", "یک بار برای مفهوم و یک بار برای نوشتن به ترک ۵۳ گوش کن."),
     (102, "Ergänzen Sie das Gegenteil", "برای صفت‌های داده‌شده متضاد بنویس و یکی را دربارهٔ خانهٔ خودت به کار ببر.")),
    ((105, "Markieren Sie die Wetter-Wörter", "واژه‌های هوا را پیدا کن و همراه آرتیکل بنویس."),
     (109, "Postkarte", "یک کارت‌پستال کوتاه با توضیح آب‌وهوا برای یک دوست بنویس."),
     (113, "Ergänzen Sie die Monate", "ماه‌های جاافتاده را بنویس و یکی را در تاریخ کامل بخوان."),
     (118, "D Lebenslauf · Aufgabe 1a", "تاریخ تولد یکی از افراد فهرست را پیدا کن و آن را در یک جمله بنویس.")),
    ((124, "Schreiben Sie den Plural", "نام وسیله‌ها را کامل کن و شکل جمعشان را بنویس."),
     (126, "Wie kommst du in die Stadt?", "شکل آرتیکل وسایل را پس از mit در سه جواب تمرین کن."),
     (131, "C · Markieren Sie die Verben", "فعل‌های بخش حمل‌ونقل را پیدا کن و با یکی جمله بساز."),
     (136, "Wie heißen Ihre Lieblingsstädte?", "نام دو شهر را بنویس و دربارهٔ یکی سؤال بساز.")),
    ((140, "Sortieren Sie und ordnen Sie zu", "اجزای اسم‌ها را به هم وصل کن و آرتیکل فراموش‌شده را بررسی کن."),
     (145, "Schreiben Sie Fragen. Variieren Sie", "دو سؤال با تغییر خوراکی یا نوشیدنی بنویس."),
     (150, "Sortieren und ergänzen Sie", "واژه‌های به‌هم‌ریخته را در متن مهمانی بازسازی کن."),
     (152, "Themen für ein Party-Gespräch", "موضوع‌های مناسب گفت‌وگو را انتخاب کن و یک سؤال کوتاه بساز.")),
    ((156, "Ergänzen Sie die Vokale", "حروف صدادار جاافتادهٔ واژه‌های سفر را کامل کن."),
     (159, "Waren die Personen schon mal da?", "با war و würde gern دربارهٔ مقصد دیگری یک نمونه بنویس."),
     (164, "Mein Lieblingsland", "نام کشور و مکان دلخواهت را بنویس و یکی را توضیح بده."),
     (167, "Schreiben Sie Sätze im Perfekt", "دو جمله در گذشته بساز و انتخاب haben یا sein را بررسی کن.")),
    ((169, "Sortieren Sie und ordnen Sie zu", "فعالیت‌های ورزشی صفحه را مرتب کن و یکی را بلند بگو."),
     (172, "Schreiben Sie Dialoge wie in 9a", "یک گفت‌وگوی مشابه با تغییر زمان یا ورزش بنویس."),
     (177, "Ergänzen Sie gefallen, danken, helfen und schmecken", "فعل مناسب و شکل صرف‌شدهٔ آن را در جمله بنویس."),
     (186, "Diktat", "متن دیکته را بنویس و یکی از جمله‌ها را بدون نگاه‌کردن تکرار کن.")),
    ((190, "A Traumjob · Lesen Sie den Text …", "اطلاعات محل کار بن را از متن پیدا کن و بنویس."),
     (194, "Markieren und schreiben Sie die Job-Wörter", "واژه‌های کار را با آرتیکل بنویس و یکی را در جمله به کار ببر."),
     (198, "Typisch Mann! · Voicemail", "اطلاعات ضروری پیام را پیدا کن و برای نفر دیگری بازگو کن.")),
)
# These recognition-only entries appeared only in source dialogue lines
# shortened for the nightly path.
RECOGNITION_EXTRAS = {
    2: {"Kollegin"}, 3: {"wenig", "Regenbogen"}, 5: {"auch"},
    11: {"pro Monat", "rauchen", "Rauchen"},
}
EXTRA_CORE = {
    (8, 1): ("Zug", "Verkehrsmittel", "zu Fuß"),
    (8, 3): ("Gleis", "Abfahrt", "Ankunft"),
    (8, 4): ("geradeaus", "Weg", "Bushaltestelle"),
}
CHECKLIST = (
    "به همهٔ پرسش‌ها پاسخ دادم یا اطلاعات خواسته‌شده را گفتم.",
    "کلمات را واضح گفتم و شنونده می‌توانست پیام را بفهمد.",
)
VOCABULARY = (
    ("der Name · die Namen", "Wie ist Ihr Name?", "نام شما چیست؟"),
    ("die Schwester · die Schwestern", "Das ist meine Schwester.", "این خواهرم است."),
    ("der Apfel · die Äpfel", "Ich nehme zwei Äpfel.", "دو سیب برمی‌دارم."),
    ("der Drucker · die Drucker", "Ich brauche einen Drucker.", "یک چاپگر لازم دارم."),
    ("das Kino · die Kinos", "Wir gehen ins Kino.", "به سینما می‌رویم."),
    ("die Wohnung · die Wohnungen", "Wir suchen eine Wohnung.", "دنبال خانه می‌گردیم."),
    ("der Regen", "Am Vormittag gibt es Regen.", "صبح باران می‌بارد."),
    ("das Gleis · die Gleise", "Der Zug fährt von Gleis drei.", "قطار از سکوی سه می‌رود."),
    ("die Einladung · die Einladungen", "Danke für die Einladung!", "ممنون از دعوت!"),
    ("das Zimmer · die Zimmer", "Haben Sie ein Zimmer frei?", "اتاق خالی دارید؟"),
    ("der Husten", "Ich habe seit gestern Husten.", "از دیروز سرفه دارم."),
    ("die Pause · die Pausen", "Nach der Pause arbeite ich weiter.", "بعد از استراحت به کار ادامه می‌دهم."),
)


def _exercise(key, number, skill, prompt, *, choices=(), answers=(), stage="learn"):
    is_listening = skill == "listening"
    kind = (
        "listening_choice" if is_listening else "reading_question"
    ) if choices else ("cloze_typed" if skill == "grammar" else "typed_recall")
    item = {
        "key": key, "kind": kind, "skill": skill, "stage": stage,
        "prompt": {"help_after_answer": True, **prompt},
        "instructions_fa": "اول خودت پاسخ بده." if choices else "فقط اطلاعات خواسته‌شده را بنویس.",
        "source_refs": [f"Lektion {number}"] + ([prompt["media_ref"]] if is_listening else []),
    }
    if choices:
        item["policy"] = {"answer_kind": "option", "display_answer": choices[0]}
        item["options"] = [({"fa": value}, index == 0) for index, value in enumerate(choices)]
    else:
        item["policy"] = {"answer_kind": "text", "accepted": list(answers), "display_answer": answers[0]}
    return item


def _beat(key, kind, minutes, *, payload=None, exercise=None):
    result = {"stable_key": key, "type": kind, "minutes": minutes, "payload": payload or {}}
    if exercise:
        result["exercise_key"] = exercise
    return result


def _pair(prefix, number, skill, prompt, gist, detail, *, stage="learn"):
    question, *choices = gist
    detail_question, *answers = detail
    return (
        _exercise(f"{prefix}-gist", number, skill,
                  {**prompt, "question_fa": question, "reveal_transcript": False, "reveal_translation": False}, choices=choices, stage=stage),
        _exercise(f"{prefix}-detail", number, skill, {**prompt, "question_fa": detail_question}, answers=answers, stage=stage),
    )


def _speaking(prefix, goal, monologue, turns, models):
    activities = []
    tasks = (
        ("talk", "بلند توضیح بده", monologue, (turns[0], turns[1])),
        ("dialog", "گفت‌وگوی نوبتی", f"نقش طرف مقابل را بگیر. بلند جواب بده. هدف درس: {goal}", turns),
    )
    for (kind, title, prompt, lines), model in zip(tasks, models, strict=True):
        payload = {
            "title_fa": title, "speaking": True, "speaking_mode": kind,
            "task_fa": prompt, "task_slug": f"{prefix}-{kind}", "checklist_fa": list(CHECKLIST),
            "model_de": model,
            "lines": [{"speaker": "A", "de": line} for line in lines],
        }
        activities.append(_beat(f"{prefix}-{kind}", "input", 5, payload=payload))
    return activities


def _workbook(number, night):
    page, title, task = WORKBOOK[number - 1][night - 1]
    return {
        "title_fa": "تمرین منتخب کتاب کار", "instructions_fa": task,
        "source_ref": f"Arbeitsbuch · Lektion {number} · S. {page} · {title}",
        "answer_url": WORKBOOK_SOLUTIONS, "minutes": 6,
    }


def _word_key(text):
    return re.sub(r"^(?:[🔵🔴🟢🟡]\s*)?(?:der|die|das) ", "", text.strip())


def _entry_article(row):
    return parse_article(row.get("article", ""), word_type=row.get("word_type", ""), plural=row.get("plural", ""))


def _word_examples(words, words_by_name):
    for word in words:
        if word.get("role") == "recognition":
            continue
        entry = words_by_name.get(_word_key(word["de"]))
        if entry and entry.get("example_de"):
            article = _entry_article(entry)
            label = " ".join(filter(None, (article, entry["german"])))
            yield {
                "word": label, "plural": entry.get("plural", ""), "noun": bool(article),
                "de": entry["example_de"], "fa": entry["example_fa"],
                "collocation_de": entry.get("collocation_de", ""), "collocation_fa": entry.get("collocation_fa", ""),
            }


def _grammar_references(lesson, night):
    references = [f"Starten wir! A1 Kursbuch · Lektion {lesson} · Grammatik Xpress"]
    if companion_chapter := GRAMMAR_REFERENCES[lesson - 1][night - 1]:
        references.append(f"Grammatik A1 · Wie Deutsch · Lektion {companion_chapter}")
    return references


def _grammar_practice(prefix, lesson, night):
    task, frame, correct, explanation = GRAMMAR_PRACTICE[lesson - 1][night - 1]
    answers = (correct, correct.replace("’", "'")) if "’" in correct else (correct,)
    item = _exercise(
        f"{prefix}-grammar-{night}", lesson, "grammar",
        {"title_fa": "قاعده را به کار ببر", "question_fa": task, "template_de": frame},
        answers=answers,
    )
    item["order"] = 100 + night
    item["instructions_fa"] = ""
    item["policy"].update(correct_note_fa=explanation, wrong_note_fa=explanation)
    item["source_refs"].extend(_grammar_references(lesson, night))
    return item


def _word_practice(prefix, lesson, night, examples):
    for example in examples:
        word = example["word"]
        match = re.search(rf"(?<![\w-]){re.escape(word)}(?![\w-])", example["de"], re.IGNORECASE)
        if not match or not example["fa"]:
            continue
        # Avoid a sentence with the answer elsewhere in the same prompt.
        left, right = match.span()
        frame = example["de"][:left] + "___" + example["de"][right:]
        if word.casefold() in frame.casefold():
            continue
        answer = match.group()
        answers = (answer, answer[0].swapcase() + answer[1:]) if example["noun"] else (answer,)
        item = _exercise(
            f"{prefix}-word-context-{night}", lesson, "vocabulary",
            {"title_fa": "واژه را از حافظه در جمله بگذار", "question_fa": example["fa"], "template_de": frame},
            answers=answers,
        )
        note = f"{word} · {example['plural']}" if example["plural"] else word
        item["order"] = 200 + night
        item["instructions_fa"] = "بخش خالی جمله را از حافظه بنویس."
        capitalization = " اسم را با حرف بزرگ بنویس." if example["noun"] else ""
        item["policy"].update(
            correct_note_fa=f"عبارت را در جمله یادآوری کردی. {note}",
            wrong_note_fa=f"این ترکیب را یک‌جا بلند بگو و دوباره از حفظ بنویس.{capitalization} {note}",
            display_answer=example["de"],
            case_insensitive=not example["noun"],
        )
        return item
    return None


def build_self_study_pack(raw, transcripts, vocabulary=()):
    pack = deepcopy(raw)
    number = pack["lektion"]["number"]
    goal, story_title, story, story_gist, story_detail, form_title, form, form_gist, form_detail, monologue, turns = LESSONS[number - 1]
    prefix = f"a1-study-{number:02d}"
    words_by_name = {_word_key(row["german"]): row for row in vocabulary}
    pack["self_study_goal"] = goal
    pack["self_study_goal_key"] = prefix
    pack["lektion"]["minutes"] = 240 if number == 12 else 250
    exercises = {item["key"]: item for item in pack["exercises"]}
    nights = {night["number"]: night for night in pack["nights"]}
    audio_by_ref = {item["source_ref"]: item for item in pack["media"] if item["kind"] == "audio"}
    story_translation, document_translation = TRANSLATIONS[number - 1]
    document_prompt = {"title_fa": form_title, "text_de": form, "text_fa": document_translation, "genre": "document"}
    if number == 6:
        document_prompt["floor_plan"] = [
            {"label": "Küche", "contents": "Tisch am Fenster"},
            {"label": "Zimmer 1", "contents": "Fenster zur Straße"},
            {"label": "Flur", "contents": "Eingang"},
            {"label": "Zimmer 2", "contents": "Fenster zum Hof"},
        ]
    reading = [
        _pair(f"{prefix}-story", number, "reading",
              {"title_fa": story_title, "text_de": story, "text_fa": story_translation, "genre": "story"},
              story_gist, story_detail),
        _pair(f"{prefix}-document", number, "reading",
              document_prompt, form_gist, form_detail),
    ]
    listening = []
    for index, (track, _, _, gist, choices, detail, answers) in enumerate(TRACKS[number - 1], 1):
        ref = f"starten-a1:KB:L{number:02d}:{track}"
        asset = audio_by_ref[ref]
        transcript = transcripts.get(ref)
        if not transcript:
            raise ValueError(f"Missing verified-source transcript: {ref}")
        asset["transcript_de"] = transcript
        asset["transcript_source"] = "book"
        listening.append(_pair(
            f"{prefix}-audio-{index}", number, "listening",
            {"title_fa": "شنیدن در موقعیت", "media_ref": ref},
            (gist, *choices), (detail, *answers),
        ))
    speaking = _speaking(prefix, goal, monologue, turns, SPOKEN_MODELS[number - 1])
    for index, night in nights.items():
        night["estimated_minutes"] = 50
        night["summary_fa"] = goal
        original = night["beats"]
        tailored_items = []
        for beat in original:
            payload = beat.get("payload") or {}
            if beat["type"] == "teach" and index <= 4:
                topic, explanation, first, second, error = GRAMMAR[number - 1][index - 1]
                payload["why_fa"] = f"کاربرد امشب: {topic}"
                payload["reference_fa"] = " | ".join(_grammar_references(number, index))
                if index == 1:
                    sound_title, sound_task, sound_examples = SOUNDS[number - 1]
                    payload["sound_practice"] = {"title": sound_title, "task": sound_task, "examples": sound_examples}
                source_detail = [BOOK_NOTES.get((number, index)), payload["body_fa"]]
                payload["detail_fa"] = "\n\n".join(filter(None, source_detail))
                payload["body_fa"] = explanation
                payload["examples"] = [{"de": first}, {"de": second}]
                payload["common_error_fa"] = error
                extra_core = EXTRA_CORE.get((number, index), ())
                for name in extra_core:
                    row = words_by_name.get(_word_key(name))
                    if not row:
                        continue
                    existing = next((word for word in payload["words"] if _word_key(word["de"]) == _word_key(name)), None)
                    if existing:
                        existing["role"] = "core"
                    else:
                        display = " ".join(filter(None, (_entry_article(row), row["german"])))
                        payload["words"].insert(0, {"de": display, "fa": row["persian"], "role": "core"})
                all_examples = list(_word_examples(payload.get("words", []), words_by_name))
                word_examples = all_examples[:3]
                if not word_examples and index == 1:
                    word, example, translation = VOCABULARY[number - 1]
                    word_examples = [{"word": word, "de": example, "fa": translation, "plural": ""}]
                payload["vocab_examples"] = word_examples
                tailored_items.append(_grammar_practice(prefix, number, index))
                candidates = all_examples
                if chunk := CHUNK_EXAMPLES.get((number, index)):
                    word, german, persian = chunk
                    candidates = [*candidates, {"word": word, "de": german, "fa": persian, "plural": "", "noun": False}]
                if item := _word_practice(prefix, number, index, candidates):
                    practiced = next(example for example in candidates if example["de"] == item["policy"]["display_answer"])
                    if practiced not in word_examples:
                        payload["vocab_examples"] = [practiced, *word_examples[:2]]
                    tailored_items.append(item)
                if index == 4 and number in RECOGNITION_EXTRAS:
                    for word in vocabulary:
                        if word["german"] in RECOGNITION_EXTRAS[number]:
                            name = " ".join(filter(None, (_entry_article(word), word["german"])))
                            payload["words"].append({"de": name, "fa": word["persian"], "role": "recognition"})
                if (number, index) == (10, 3):
                    payload["title_de"] = "Perfekt mit haben / sein"
                if (number, index) == (12, 2):
                    payload["table"]["note_fa"] = "در کاربرد زمانی این درس، vor و nach با Dativ می‌آیند."
            if beat["type"] == "teach" and index == 5:
                payload["why_fa"] = f"در جمع‌بندی خودت را بسنج: {goal}"

        night["focus_fa"] = GRAMMAR[number - 1][index - 1][0] if index < 5 else "کاربرد مستقل و مرور"
        workbook = _workbook(number, index) if index <= len(WORKBOOK[number - 1]) else None
        if workbook:
            night["homework"] = [workbook, *night.get("homework", [])[1:]]
        else:
            night["homework"] = night.get("homework", [])[1:]
        # Keep tagged practice, written targets and legacy revisions. Remove
        # nonessential repetitions from this sequence, leaving them in the bank.
        first_input = next((beat for beat in original if beat["type"] == "input"), None)
        short_input = None
        if first_input:
            short_input = deepcopy(first_input)
            short_input["payload"].pop("translation_fa", None)
            short_input["payload"]["lines"] = short_input["payload"]["lines"][:3]
            short_input["media_refs"] = [ref for ref in short_input.get("media_refs", []) if ":IMG:" in ref][:1]
            short_input["minutes"] = 4
        essential = []
        choice_kept = bool(tailored_items)
        for beat in original:
            kind = beat["type"]
            if kind == "input":
                continue
            item = exercises.get(beat.get("exercise_key"))
            if kind == "drill" and item and item["kind"] == "cloze_choice" and not item.get("grammar_tags"):
                if choice_kept:
                    continue
                choice_kept = True
            if kind == "drill" and item and item["kind"] == "listening_choice" and index in {1, 3}:
                continue
            if kind == "assessment" and (number in {4, 8} and index == 5):
                continue
            beat["minutes"] = {"teach": 8, "drill": 2, "production": 4, "assessment": 2, "wrap": 3}[kind]
            essential.append(beat)
            if kind == "teach":
                for item in tailored_items:
                    pack["exercises"].append(item)
                    essential.append(_beat(item["key"], "drill", 2, exercise=item["key"]))
        wrap = next(beat for beat in reversed(essential) if beat["type"] == "wrap")
        essential.remove(wrap)
        if short_input:
            essential.insert(0, short_input)
        if index in {1, 3}:
            pair = listening[(index - 1) // 2]
        elif index in {2, 4}:
            pair = reading[(index - 2) // 2]
        else:
            pair = ()
        new_beats = []
        for item in pair:
            pack["exercises"].append(item)
            new_beats.append(_beat(item["key"], "drill", 3, exercise=item["key"]))
        if index in {2, 4}:
            new_beats.append(speaking[(index - 2) // 2])
        if workbook:
            work_beat = _beat(f"{prefix}-workbook-{index}", "teach", 6, payload={
                "title_fa": "کاربرد در Arbeitsbuch",
                "body_fa": workbook["instructions_fa"],
                "workbook": workbook,
            })
            if track := WORKBOOK_TRACKS.get((number, index)):
                exercise, _, filename = track
                ref = f"starten-a1:AB:L{number:02d}:{exercise}"
                workbook["source_ref"] += f" · {exercise} · Track {filename.split('-')[0]}"
                pack["media"].append({
                    "kind": "audio", "source_ref": ref,
                    "file": f"starten_a1/ab/l{number:02d}/{filename}", "book_ref": workbook["source_ref"],
                })
                work_beat["media_refs"] = [ref]
            new_beats.append(work_beat)
        if index in {1, 3}:
            night["beats"] = [*new_beats[:2], *essential, *new_beats[2:], wrap]
        else:
            night["beats"] = [*essential, *new_beats, wrap]

    if number in {4, 8}:
        _checkpoint(pack, nights[5], number, prefix)
    if number == 12:
        _final_sample(pack, nights, prefix)
    if number == 8:
        for (lesson, target_night), words in EXTRA_CORE.items():
            for night_number, night in nights.items():
                if lesson != number or night_number >= target_night:
                    continue
                for beat in night["beats"]:
                    if beat["type"] == "teach" and not beat.get("payload", {}).get("workbook"):
                        word_rows = beat["payload"].get("words", [])
                        beat["payload"]["words"] = [
                            word for word in word_rows if _word_key(word["de"]) not in {_word_key(name) for name in words}
                        ]
    _add_revision_practice(pack, nights, prefix)
    _add_fluency_practice(nights, prefix, GRAMMAR[number - 1])
    source_max_order = max((item.get("order", 0) for item in raw["exercises"]), default=0)
    next_order = source_max_order + 1
    for item in pack["exercises"]:
        if item["key"].startswith(prefix):
            item["prompt"]["goal_key"] = prefix
            if "order" in item:
                item["order"] += source_max_order
            else:
                item["order"] = next_order
                next_order += 1
    return pack


def _add_fluency_practice(nights, prefix, grammar):
    for number, night in nights.items():
        if any(beat.get("payload", {}).get("goethe_sample") for beat in night["beats"]):
            continue
        minutes = min(8, 45 - sum(beat.get("minutes", 0) for beat in night["beats"]))
        if minutes < 4:
            continue
        example = grammar[min(number, 4) - 1][2]
        night["beats"].insert(-1, _beat(f"{prefix}-fluency-{number}", "teach", minutes, payload={
            "title_fa": "روان‌تر بگو",
            "body_fa": "نمونهٔ آشنا را بلند بگو. بعد بدون نگاه‌کردن میانهٔ جمله را با اطلاعات خودت عوض کن. یک بار دیگر همان پیام را روان‌تر بگو.",
            "examples": [{"de": example}],
        }))


def _add_revision_practice(pack, nights, prefix):
    by_key = {item["key"]: item for item in pack["exercises"]}
    for night in nights.values():
        for index, beat in enumerate(night["beats"]):
            item = by_key.get(beat.get("exercise_key"))
            if not item or item["kind"] != "free_writing" or beat["type"] == "assessment":
                continue
            revision = deepcopy(item)
            revision.pop("order", None)
            revision["key"] = f"{prefix}-rewrite"
            revision["prompt"]["title_fa"] = "بازنویسی پس از بازبینی"
            revision["instructions_fa"] = "یک مورد را از چک‌لیست انتخاب کن و نسخهٔ بهتر نوشتهٔ خودت را ثبت کن."
            pack["exercises"].append(revision)
            night["beats"].insert(index + 1, _beat(revision["key"], "production", 3, exercise=revision["key"],
                                                    payload={"prompt_fa": "نوشته‌ات را یک بار بهتر کن."}))
            return


def _checkpoint(pack, night, number, prefix):
    # Fresh stimuli and output with earlier content, not copies of earlier questions.
    if number == 4:
        text = "Hallo Amir, am Dienstag ist unser Kurs in Raum 12. Er beginnt um 17 Uhr. Bring bitte ein Heft mit. Sara"
        gist = ("چرا سارا این پیام را فرستاده؟", "اطلاع دادن برنامهٔ کلاس", "دعوت به سفر", "درخواست تماس")
        detail = ("شمارهٔ اتاق چیست؟", "12", "zwölf")
        task = "در سه جمله به سارا جواب بده. بگو پیام را گرفتی، چه ساعتی می‌آیی و چه می‌آوری."
        model = "Hallo Sara, danke für die Nachricht. Ich komme um fünf und bringe ein Heft mit. Viele Grüße!"
    else:
        text = "Hi Leo! Der Bus 12 fährt heute nicht. Nimm bitte die Bahn bis Markt. Dort treffen wir uns um 16 Uhr. Mina"
        gist = ("مینا چه چیزی را تغییر می‌دهد؟", "وسیلهٔ رفت‌وآمد", "شغلش", "قیمت بلیت")
        detail = ("نام ایستگاه را بنویس.", "Markt", "bis Markt")
        task = "به مینا جواب بده. بگو با چه وسیله‌ای می‌آیی، چند دقیقه دیر می‌رسی و کجا می‌بینید همدیگر را."
        model = "Hallo Mina, ich nehme die Bahn. Ich komme zehn Minuten später. Wir treffen uns am Markt. Bis dann!"
    items = list(_pair(f"{prefix}-checkpoint", number, "reading",
                       {"title_fa": "مرور تجمعی", "text_de": text}, gist, detail, stage="assessment"))
    items.append({
        "key": f"{prefix}-checkpoint-write", "kind": "free_writing", "skill": "writing",
        "stage": "assessment", "prompt": {"title_fa": "پاسخ به پیام", "task_fa": task},
        "policy": {"answer_kind": "text", "free_text": True, "min_words": 10,
                   "checklist_fa": ["به سه بخش پیام پاسخ داده‌ام."], "model_de": model},
    })
    pack["exercises"].extend(items)
    night["beats"][-1:-1] = [
        _beat(item["key"], "assessment", 5, exercise=item["key"], payload={"independent_check": True})
        for item in items
    ]
    night["focus_fa"] = f"مرور تجمعی درس‌های ۱ تا {number}"


def _final_sample(pack, nights, prefix):
    # Fit the last lesson's invitation, speaking, reading and writing before the sample.
    before_sample = nights[3]["beats"]
    former_four = nights[4]["beats"]
    transfer = [
        beat for beat in former_four if beat["stable_key"] in {
            f"{prefix}-document-gist", f"{prefix}-document-detail", f"{prefix}-dialog",
            f"{prefix}-grammar-4", f"{prefix}-word-context-4",
        } or beat.get("introduces") or beat["type"] == "production"
    ]
    invitation = next(beat for beat in former_four if beat["type"] == "teach" and not beat["payload"].get("workbook"))
    if invitation not in transfer:
        transfer.insert(0, invitation)
    for beat in nights[5]["beats"]:
        if any(item["key"] == beat.get("exercise_key") and item["kind"] == "free_writing" for item in pack["exercises"]):
            beat["type"] = "production"
            beat["payload"] = {"prompt_fa": "یک دعوت برای آخر هفته بنویس."}
            transfer.append(beat)
            break
    prior_homework = f"{prefix}-workbook-3"
    before_sample[:] = [beat for beat in before_sample if beat["stable_key"] != prior_homework]
    before_sample[-1:-1] = transfer
    nights[3]["estimated_minutes"] = 60
    nights[3]["focus_fa"] = "توصیه، دعوت و آمادگی سنجش"
    for index, minutes, skills in (
        (4, 45, "شنیدن ۲۰ دقیقه · خواندن ۲۵ دقیقه"),
        (5, 35, "نوشتن ۲۰ دقیقه · گفتن ۱۵ دقیقه"),
    ):
        night = nights[index]
        # The legacy vocabulary payload remains on the teaching nights,
        # including recognition-only words previously shown on nights 4–5.
        old_teach = next((beat for beat in night["beats"] if beat["type"] == "teach"), None)
        if old_teach is not None and old_teach is not invitation:
            review = next(beat for beat in transfer if beat["type"] == "teach")
            review["payload"]["words"].extend(old_teach["payload"].get("words", []))
        wrap = night["beats"][-1]
        night.update(title_fa=f"نمونهٔ گوته · {skills}", focus_fa=skills,
                     summary_fa=skills, estimated_minutes=max(35, minutes), homework=[])
        night["beats"] = [_beat(
            f"{prefix}-goethe-{index}", "teach", minutes - 3,
            payload={"title_fa": "نمونهٔ رسمی بزرگسالان گوته", "body_fa": skills,
                     "goethe_sample": True, "sample_part": index - 3},
        ), wrap]


def self_study_gaps(pack):
    """Validate text and audio stimuli, rather than counting repeated questions."""
    beats = [beat for night in pack["nights"] for beat in night["beats"]]
    active = {beat.get("exercise_key") for beat in beats}
    items = [item for item in pack["exercises"] if item["key"] in active]
    reading = {
        genre: {item["prompt"]["text_de"] for item in items if item["prompt"].get("genre") == genre}
        for genre in ("story", "document")
    }
    audio = {item["prompt"]["media_ref"] for item in items if item["skill"] == "listening" and item["prompt"].get("media_ref")}
    transcripts = {item["source_ref"] for item in pack["media"] if item.get("transcript_de")}
    speaking = {beat.get("payload", {}).get("speaking_mode") for beat in beats if beat.get("payload", {}).get("speaking")}
    gaps = []
    if not reading["story"] or not reading["document"] or len(reading["story"] | reading["document"]) < 2:
        gaps.append("خواندن به یک داستان و یک متن کاربردی مجزا نیاز دارد.")
    if len(audio & transcripts) < 2:
        gaps.append("شنیدن به دو ترک موقعیتی با رونوشت نیاز دارد.")
    if speaking != {"talk", "dialog"}:
        gaps.append("تمرین گفتن باید تک‌گویی و گفت‌وگوی نوبتی داشته باشد.")
    if sum(item["kind"] == "free_writing" and item.get("stage") != "assessment" for item in items) < 2:
        gaps.append("یک متن آزاد و یک بازنویسی در مسیر لازم است.")
    if not any(
        item["prompt"].get("goal_key") == pack["self_study_goal_key"] and item["policy"]["answer_kind"] == "text"
        for item in items
    ):
        gaps.append("هدف درس به یک پاسخ مستقل پیوند نخورده است.")
    return gaps
