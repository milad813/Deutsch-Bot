"""Authored pilot content — A1 lesson 1 (meeting a new classmate).

Every scored item has exactly four distinct normalized options, one defensible
answer, a specific core objective, difficulty, context/family IDs, an activity
purpose, and a Persian rationale for the answer and each distractor.

Objectives (all core; a checkpoint needs all of them):
  O1 identify name and place of residence in a short introduction
  O2 choose an appropriate question and reply in an introduction
  O3 distinguish residence (wohnen) from origin (kommen aus)

Optional extension: express an interest. Optional vocabulary never blocks the
checkpoint. ``validate_content`` enforces the authoring quality gates; semantic
uniqueness still needs a human reviewer (flagged in the status document).

Pool sizes per objective: teaching + 4 initial checkpoint + 4 fresh recovery
+ 1 unseen probe per window (1d, 7d). The initial checkpoint never reuses a
practice context; recovery and probes never reuse checkpoint items.
"""
from __future__ import annotations

import unicodedata

PILOT_KEY = "a1-l1-meeting-classmate"
CHECKPOINT_ID = "a1-l1-checkpoint-1"
RECOVERY_ID = "a1-l1-recovery-1"

OBJECTIVES = [
    "a1-l1-identify-name-residence",
    "a1-l1-choose-question-reply",
    "a1-l1-origin-vs-residence",
]
OBJECTIVE_LABELS = {
    OBJECTIVES[0]: "شناخت نام و محل زندگی در معرفی کوتاه",
    OBJECTIVES[1]: "انتخاب پرسش و پاسخ مناسب در آشنایی",
    OBJECTIVES[2]: "تمایز محل زندگی از محل مبدأ",
}
OPTIONAL_EXTENSION = "a1-l1-express-interest"


def normalize(text):
    return " ".join(
        unicodedata.normalize("NFKC", text).translate(str.maketrans("يك", "یک")).replace("\u200c", " ").casefold().split()
    )


def opt(text, correct=False):
    return {"text": text, "correct": correct}


def task(task_id, objective, title_fa, question_fa, options, explanation_fa,
         *, context, family, source_de="", audio="", skill="vocabulary",
         transfer=False, difficulty=1, purpose="practice", checkpoint="",
         size=0, unseen=True, extension=False, translation_fa="", glossary=""):
    option_rows = [o if isinstance(o, dict) else {"text": o[0], "correct": o[1], "rationale_fa": o[2]}
                   for o in options]
    for row in option_rows:
        row.setdefault("rationale_fa", "")
    return {
        "id": task_id, "objective": objective, "title_fa": title_fa,
        "question_fa": question_fa, "options": option_rows,
        "explanation_fa": explanation_fa, "context": context, "family": family,
        "source_de": source_de, "audio": audio, "skill": skill,
        "transfer": transfer, "difficulty": difficulty, "purpose": purpose,
        "checkpoint": checkpoint, "size": size, "unseen": unseen,
        "extension": extension, "translation_fa": translation_fa,
        "glossary": glossary,
    }


TEACHING = [
    {
        "id": "encounter-1", "kind": "encounter",
        "title_fa": "دو هم‌کلاسی در کلاس آلمانی",
        "body_fa": "به گفت‌وگو گوش کن یا بخوان. اول در ذهن خودت بگو چه فهمیدی؛ بعد گزینه‌ها را ببین.",
        "lines": [
            {"speaker": "Mina", "de": "Hallo, ich bin Mina. Ich komme aus Teheran und wohne jetzt in Köln."},
            {"speaker": "Lars", "de": "Hi Mina! Ich heiße Lars. Ich wohne in Köln. Woher kommst du?"},
            {"speaker": "Mina", "de": "Ich komme aus dem Iran."},
        ],
        "translation_fa": "سلام، من مینا هستم. اهل تهرانم و حالا در کلن زندگی می‌کنم. / سلام مینا! من لارس هستم. من در کلن زندگی می‌کنم. اهل کجایی؟ / من اهل ایرانم.",
        "question_fa": "مینا الان کجا زندگی می‌کند؟",
        "options": [opt("در کلن.", True), opt("در تهران."), opt("در ایران."), opt("در برلین.")],
        "explanation_fa": "«Ich wohne jetzt in Köln» محل زندگی فعلی میناست؛ تهران محل تولد/مبدأ اوست.",
    },
    {
        "id": "teach-heisse", "kind": "card",
        "title_fa": "نام خود را بگو", "title_de": "Ich heiße …",
        "body_fa": "«Ich heiße Mina.» یعنی «نام من مینا است.» یا بگو «Ich bin Mina.» — هر دو طبیعی‌اند. «Ich bin» فقط اسم را می‌گوید، نه محل زندگی.",
        "examples": [{"de": "Ich heiße Mina.", "fa": "نام من مینا است."},
                     {"de": "Wie heißt du?", "fa": "اسم تو چیست؟"}],
    },
    {
        "id": "teach-aus-in", "kind": "card",
        "title_fa": "aus برای مبدأ، in برای محل زندگی", "title_de": "aus / in",
        "body_fa": "«Ich komme aus dem Iran» مبدأ را می‌گوید. «Ich wohne in Köln» محل زندگی فعلی را می‌گوید. با «wohne» و «jetzt» محل فعلی را مشخص کن.",
        "examples": [
            {"de": "Ich komme aus dem Iran.", "fa": "من اهل ایرانم."},
            {"de": "Ich wohne in Köln.", "fa": "من در کلن زندگی می‌کنم."},
            {"de": "Ich komme aus Wien, aber jetzt wohne ich in Berlin.", "fa": "اهل وینم، ولی حالا در برلین زندگی می‌کنم."},
        ],
        "contrast_fa": "aus + مبدأ (کشور/شهر)، in + محل زندگی. با «aber jetzt» به محل فعلی توجه کن.",
    },
    {
        "id": "teach-wo-woher", "kind": "card",
        "title_fa": "wo یا woher؟", "title_de": "wo / woher",
        "body_fa": "«Wo wohnst du?» یعنی «کجا زندگی می‌کنی؟» و پاسخش «Ich wohne in …». «Woher kommst du?» یعنی «اهل کجایی؟» و پاسخش «Ich komme aus …».",
        "examples": [
            {"de": "Wo wohnst du? – Ich wohne in Köln.", "fa": "کجا زندگی می‌کنی؟ – در کلن."},
            {"de": "Woher kommst du? – Ich komme aus dem Iran.", "fa": "اهل کجایی؟ – اهل ایرانم."},
        ],
        "contrast_fa": "wo = مکان فعلی؛ woher = مبدأ. به «-her» در woher دقت کن.",
    },
    {
        "id": "teach-antwort", "kind": "card",
        "title_fa": "پاسخ مناسب برای آشنایی", "title_de": "Antworten",
        "body_fa": "به «Wie heißt du?» با نام پاسخ بده: «Ich heiße …». به «Woher kommst du?» با مبدأ پاسخ بده: «Ich komme aus …». هر سؤال پاسخ خودش را دارد.",
        "examples": [
            {"de": "Wie heißt du? – Ich heiße Sara.", "fa": "اسم تو چیست؟ – سارا."},
            {"de": "Woher kommst du? – Ich komme aus dem Iran.", "fa": "اهل کجایی؟ – اهل ایرانم."},
        ],
    },
]

EXTENSION = [
    {
        "id": "ext-interest", "kind": "card", "optional": True,
        "title_fa": "اختیاری: علاقه‌ات را بگو", "title_de": "Mein Hobby ist …",
        "body_fa": "برای گفتن علاقه می‌توانی بگویی «Mein Hobby ist Musik.» یا «Ich interessiere mich für Musik.» این بخش اختیاری است و در سنجش درس اثر ندارد.",
        "examples": [{"de": "Mein Hobby ist Musik.", "fa": "سرگرمی من موسیقی است."},
                     {"de": "Ich interessiere mich für Fußball.", "fa": "به فوتبال علاقه دارم."}],
    },
]

# ---------------------------------------------------------------------------
# Instructional practice (11 authored four-option items, all four options visible)
# ---------------------------------------------------------------------------
PRACTICE = [
    task("p-1", OBJECTIVES[2], "فهم خواندنی", "این شخص الان کجا زندگی می‌کند؟", [
        ("In Berlin.", True, "درست است: «wohne jetzt» محل زندگی فعلی را می‌گوید."),
        ("In Wien.", False, "وین محل مبدأ اوست. برای محل زندگی فعلی به wohne و jetzt توجه کن."),
        ("In Hamburg.", False, "در جمله شهری به نام هامبورگ نیامده است."),
        ("In Bonn.", False, "بُن در این جمله نیست؛ «wohne jetzt» را دوباره بخوان."),
    ], "«Ich komme aus Wien, aber jetzt wohne ich in Berlin.» پس محل زندگی فعلی برلین است.",
        context="practice-vienna-berlin", family="residence-vs-origin",
        source_de="Ich komme aus Wien, aber jetzt wohne ich in Berlin.", skill="reading"),
    task("p-2", OBJECTIVES[1], "گفت‌وگو", "هم‌کلاسی می‌پرسد: «Woher kommst du?» کدام پاسخ درست است؟", [
        ("Ich komme aus dem Iran.", True, "درست است: woher دربارهٔ مبدأ می‌پرسد."),
        ("Ich wohne in Köln.", False, "این پاسخ به «Wo wohnst du?» می‌خورد، نه به مبدأ."),
        ("Ich heiße Sara.", False, "این پاسخ نام را می‌گوید، نه مبدأ را."),
        ("Ich lerne Deutsch.", False, "این جمله دربارهٔ زبان است، نه دربارهٔ مبدأ."),
    ], "«Woher kommst du?» یعنی «اهل کجایی؟»؛ پاسخش می‌شود «Ich komme aus dem Iran.»",
        context="practice-woher-question", family="question-reply-matching"),
    task("p-3", OBJECTIVES[0], "فهم معرفی", "نام این شخص چیست؟", [
        ("Mina.", True, "درست است: «Ich bin Mina» نام او را می‌گوید."),
        ("Sara.", False, "سارا در جمله نیست؛ نامی که پس از «Ich bin» آمده را بخوان."),
        ("Lina.", False, "لینا شبیه میناست ولی در جمله نیامده."),
        ("Nina.", False, "نینا در جمله نیست؛ اسم را دوباره بخوان."),
    ], "«Hallo, ich bin Mina. Ich wohne in Köln.» پس نام او Mina است.",
        context="practice-intro-mina", family="identify-name",
        source_de="Hallo, ich bin Mina. Ich wohne in Köln."),
    task("p-4", OBJECTIVES[2], "شنیدن", "به جمله گوش کن. پاول اهل کدام شهر است؟", [
        ("Bonn.", True, "درست است: «Ich komme aus Bonn» مبدأ را می‌گوید."),
        ("Mainz.", False, "ماینتس محل زندگی فعلی اوست («wohne jetzt in Mainz»)."),
        ("Berlin.", False, "برلین در جمله نیامده است."),
        ("München.", False, "مونیخ در جمله نیامده است."),
    ], "«Ich heiße Paul. Ich komme aus Bonn und wohne jetzt in Mainz.» پس اهل Bonn است.",
        context="practice-paul-listening", family="origin-vs-residence",
        source_de="", audio="Ich heiße Paul. Ich komme aus Bonn und wohne jetzt in Mainz.",
        skill="listening", translation_fa="من پاول هستم. اهل بُن هستم و الان در ماینتس زندگی می‌کنم."),
    task("p-5", OBJECTIVES[2], "کاربردی: فرم ثبت‌نام", "در فرم «Wohnort» چه شهری را می‌نویسیم؟", [
        ("Hamburg.", True, "درست است: «Jetzt wohne ich in Hamburg» محل زندگی فعلی است."),
        ("Schiraz.", False, "«Geboren in Schiraz» زادگاه است، نه محل زندگی فعلی."),
        ("Bremen.", False, "برمن محل کلاس درس است، نه محل زندگی او."),
        ("Wien.", False, "وین در گفت‌وگو نیامده است؛ به «wohne jetzt» توجه کن."),
    ], "«Wohnort» یعنی محل زندگی. او می‌گوید «Jetzt wohne ich in Hamburg»؛ پس Hamburg.",
        context="practice-form-wohnort", family="residence-form",
        source_de="Guten Tag! Mein Name ist Neda. Ich bin in Schiraz geboren. Jetzt wohne ich in Hamburg. Der Deutschkurs ist in Bremen.",
        glossary="Wohnort = محل زندگی · geboren = متولد"),
    task("p-6", OBJECTIVES[1], "پرسش مناسب", "می‌خواهی نام طرف مقابل را بپرسی. کدام پرسش درست است؟", [
        ("Wie heißt du?", True, "درست است: این پرسش نام را می‌پرسد."),
        ("Wo wohnst du?", False, "این پرسش محل زندگی را می‌پرسد."),
        ("Woher kommst du?", False, "این پرسش مبدأ را می‌پرسد."),
        ("Wie geht es dir?", False, "این پرسش حال کسی را می‌پرسد، نه نام او را."),
    ], "برای پرسیدن نام از «Wie heißt du?» استفاده می‌کنیم.",
        context="practice-ask-name", family="ask-name"),
    task("p-7", OBJECTIVES[2], "تضاد wo / woher", "برای پرسیدن محل زندگی کدام پرسش را می‌پرسی؟", [
        ("Wo wohnst du?", True, "درست است: wo مکان فعلی را می‌پرسد."),
        ("Woher kommst du?", False, "این پرسش مبدأ را می‌پرسد؛ به «-her» توجه کن."),
        ("Wie heißt du?", False, "این پرسش نام را می‌پرسد."),
        ("Woher wohnst du?", False, "«woher wohnen» در آلمانی طبیعی نیست؛ «wo wohnst du» درست است."),
    ], "«Wo wohnst du?» محل زندگی را می‌پرسد و پاسخش «Ich wohne in …» است.",
        context="practice-wo-residence", family="wo-vs-woher"),
    task("p-8", OBJECTIVES[0], "فهم مکان", "«Ich bin Tom. Ich wohne in Hamburg.» — تام کجا زندگی می‌کند؟", [
        ("In Hamburg.", True, "درست است: «wohne in Hamburg» محل زندگی است."),
        ("In Berlin.", False, "برلین در جمله نیامده است."),
        ("In Bonn.", False, "بُن در جمله نیامده است."),
        ("In München.", False, "مونیخ در جمله نیامده است."),
    ], "«Ich wohne in Hamburg» یعنی در هامبورگ زندگی می‌کند.",
        context="practice-tom-hamburg", family="identify-residence",
        source_de="Ich bin Tom. Ich wohne in Hamburg."),
    task("p-9", OBJECTIVES[1], "پاسخ مناسب", "کسی می‌پرسد: «Wie heißt du?» کدام پاسخ مناسب است؟", [
        ("Ich heiße Sara.", True, "درست است: این پاسخ نام را می‌گوید."),
        ("Ich wohne in Köln.", False, "این پاسخ محل زندگی را می‌گوید، نه نام را."),
        ("Ich komme aus dem Iran.", False, "این پاسخ مبدأ را می‌گوید، نه نام را."),
        ("Mir geht es gut.", False, "این پاسخ به «Wie geht es dir?» می‌خورد."),
    ], "«Wie heißt du?» نام را می‌پرسد؛ پاسخ «Ich heiße Sara.» است.",
        context="practice-answer-name", family="question-reply-matching"),
    task("p-10", OBJECTIVES[2], "فهم تضاد", "«Sie kommt aus der Türkei, aber sie wohnt in München.» — او اهل کجاست؟", [
        ("Aus der Türkei.", True, "درست است: «kommt aus» مبدأ را می‌گوید."),
        ("Aus München.", False, "مونیخ محل زندگی فعلی اوست («wohnt in München»)."),
        ("Aus Deutschland.", False, "مبدأ او ترکیه است؛ آلمان محل زندگی است."),
        ("Aus Österreich.", False, "اتریش در جمله نیامده است."),
    ], "«kommt aus der Türkei» یعنی اهل ترکیه است؛ «wohnt in München» محل زندگی اوست.",
        context="practice-turkey-munich", family="origin-vs-residence",
        source_de="Sie kommt aus der Türkei, aber sie wohnt in München."),
    task("p-11", OPTIONAL_EXTENSION, "اختیاری: علاقه", "«Mein Hobby ist Musik.» یعنی چه؟", [
        ("سرگرمی من موسیقی است.", True, "درست است: Hobby یعنی سرگرمی/علاقه."),
        ("من در موسیقی زندگی می‌کنم.", False, "«wohnen» نیست؛ اینجا از علاقه صحبت می‌شود."),
        ("من اهل موسیقی هستم.", False, "«kommen aus» نیست؛ موضوع علاقه است."),
        ("نام من موسیقی است.", False, "«heißen» نیست؛ «Mein Hobby ist…» دربارهٔ علاقه است."),
    ], "«Mein Hobby ist Musik.» یعنی سرگرمی من موسیقی است.",
        context="practice-extension-hobby", family="express-interest", extension=True),
]

# ---------------------------------------------------------------------------
# Initial checkpoint: 4 items per objective, 4 distinct contexts, 1 transfer.
# ---------------------------------------------------------------------------
CHECKPOINT = [
    task("cp1-o1-1", OBJECTIVES[0], "فهم معرفی", "این شخص در کدام شهر زندگی می‌کند؟", [
        ("In Köln.", True, "درست است: «wohne in Köln» محل زندگی است."),
        ("In Teheran.", False, "تهران مبدأ اوست («komme aus Teheran»)."),
        ("In Bonn.", False, "بُن در جمله نیامده است."),
        ("In Wien.", False, "وین در جمله نیامده است."),
    ], "«Ich komme aus Teheran und wohne in Köln.» پس در کلن زندگی می‌کند.",
        context="cp1-o1-a", family="identify-residence",
        source_de="Ich komme aus Teheran und wohne in Köln.", purpose="checkpoint",
        checkpoint=CHECKPOINT_ID, size=4),
    task("cp1-o1-2", OBJECTIVES[0], "فهم نام", "نام این شخص چیست؟", [
        ("Neda.", True, "درست است: «Ich heiße Neda» نام را می‌گوید."),
        ("Leila.", False, "لیلا در جمله نیامده است؛ پس از «heiße» را بخوان."),
        ("Lars.", False, "لارس در جمله نیست."),
        ("Nima.", False, "نیما شبیه ندا است ولی در جمله نیامده."),
    ], "«Ich heiße Neda. Ich wohne in Berlin.» نام او Neda است.",
        context="cp1-o1-b", family="identify-name",
        source_de="Ich heiße Neda. Ich wohne in Berlin.", purpose="checkpoint",
        checkpoint=CHECKPOINT_ID, size=4),
    task("cp1-o1-3", OBJECTIVES[0], "فهم از روی شنیدن", "به جمله گوش کن. این شخص کجا زندگی می‌کند؟", [
        ("In Hamburg.", True, "درست است: «wohne in Hamburg» محل زندگی است."),
        ("In Bonn.", False, "بُن مبدأ اوست («komme aus Bonn»)."),
        ("In Bremen.", False, "برمن در جمله نیامده است."),
        ("In Mainz.", False, "ماینتس در جمله نیامده است."),
    ], "«Hallo, ich heiße Ramin. Ich komme aus Bonn und wohne in Hamburg.» پس در هامبورگ زندگی می‌کند.",
        context="cp1-o1-c", family="identify-residence-listening",
        audio="Hallo, ich heiße Ramin. Ich komme aus Bonn und wohne in Hamburg.",
        skill="listening", purpose="checkpoint", checkpoint=CHECKPOINT_ID, size=4,
        translation_fa="سلام، من رامین هستم. اهل بُن هستم و در هامبورگ زندگی می‌کنم."),
    task("cp1-o1-4", OBJECTIVES[0], "انتقال: معرفی تازه", "این شخص در کدام شهر زندگی می‌کند؟", [
        ("In Graz.", True, "درست است: «wohne in Graz» محل زندگی است."),
        ("In Salzburg.", False, "زالتسبورگ مبدأ اوست («komme aus Salzburg»)."),
        ("In Wien.", False, "وین در جمله نیامده است."),
        ("In Linz.", False, "لینتس در جمله نیامده است."),
    ], "«Ich komme aus Salzburg, aber jetzt wohne ich in Graz.» پس در گراتس زندگی می‌کند.",
        context="cp1-o1-d-new", family="identify-residence-transfer",
        source_de="Ich komme aus Salzburg, aber jetzt wohne ich in Graz.",
        transfer=True, difficulty=2, purpose="checkpoint", checkpoint=CHECKPOINT_ID, size=4),
    task("cp1-o2-1", OBJECTIVES[1], "پاسخ به مبدأ", "هم‌کلاسی می‌پرسد: «Woher kommst du?» کدام پاسخ مناسب است؟", [
        ("Ich komme aus Österreich.", True, "درست است: پاسخ woher مبدأ را می‌دهد."),
        ("Ich wohne in Wien.", False, "این پاسخ به «Wo wohnst du?» می‌خورد."),
        ("Ich heiße Lena.", False, "این پاسخ نام را می‌گوید."),
        ("Ich bin 20 Jahre alt.", False, "این پاسخ سن را می‌گوید."),
    ], "«Woher kommst du?» مبدأ را می‌پرسد؛ «Ich komme aus Österreich.» پاسخ مناسب است.",
        context="cp1-o2-a", family="question-reply-matching", purpose="checkpoint",
        checkpoint=CHECKPOINT_ID, size=4),
    task("cp1-o2-2", OBJECTIVES[1], "پرسش نام", "تازه با کسی آشنا شده‌ای. کدام پرسش نام او را می‌پرسد؟", [
        ("Wie heißt du?", True, "درست است: این پرسش نام را می‌پرسد."),
        ("Wo wohnst du?", False, "این پرسش محل زندگی را می‌پرسد."),
        ("Woher kommst du?", False, "این پرسش مبدأ را می‌پرسد."),
        ("Was machst du?", False, "این پرسش کار کسی را می‌پرسد."),
    ], "«Wie heißt du?» یعنی «اسمت چیست؟»",
        context="cp1-o2-b", family="ask-name", purpose="checkpoint",
        checkpoint=CHECKPOINT_ID, size=4),
    task("cp1-o2-3", OBJECTIVES[1], "پاسخ به نام", "کسی می‌گوید: «Hallo, ich heiße Omar.» کدام پاسخ مناسب است؟", [
        ("Hallo Omar! Ich heiße Eva.", True, "درست است: این پاسخ هم سلام می‌کند و هم نام خود را می‌گوید."),
        ("Ich wohne in Köln.", False, "این جمله محل زندگی را می‌گوید ولی به معرفی او پاسخ نمی‌دهد."),
        ("Woher kommst du?", False, "این پرسش برای این لحظه غیرطبیعی است؛ اول خودت را معرفی کن."),
        ("Ich komme aus Spanien.", False, "پاسخ به مبدأ است، نه پاسخ به معرفی نام او."),
    ], "پس از «Hallo, ich heiße Omar.» طبیعی است بگویی «Hallo Omar! Ich heiße Eva.»",
        context="cp1-o2-c", family="reply-to-introduction", purpose="checkpoint",
        checkpoint=CHECKPOINT_ID, size=4),
    task("cp1-o2-4", OBJECTIVES[1], "انتقال: پاسخ در موقعیت تازه", "در راهروی کلاس کسی می‌گوید: «Hi, ich bin Lea. Ich komme aus Hamburg.» کدام پاسخ مناسب است؟", [
        ("Hi Lea! Ich heiße Ali. Ich komme aus dem Iran.", True, "درست است: سلام، نام و مبدأ خودت را معرفی می‌کنی."),
        ("Ich wohne in Hamburg.", False, "این پاسخ دربارهٔ محل زندگی خودت است و به معرفی او پاسخ نمی‌دهد."),
        ("Wie alt bist du?", False, "پرسیدن سن در اولین برخورد، پاسخ متعارف به معرفی نیست."),
        ("Ich komme aus dem Iran.", False, "این جمله فقط مبدأ را می‌گوید؛ سلام و نام را جا انداخته."),
    ], "پاسخ متعارف «Hi Lea! Ich heiße Ali. Ich komme aus dem Iran.» است.",
        context="cp1-o2-d-new", family="reply-to-introduction-transfer",
        transfer=True, difficulty=2, purpose="checkpoint", checkpoint=CHECKPOINT_ID, size=4),
    task("cp1-o3-1", OBJECTIVES[2], "محل زندگی", "«Ich komme aus dem Iran, aber ich wohne in Berlin.» — او الان کجا زندگی می‌کند؟", [
        ("In Berlin.", True, "درست است: «wohne in Berlin» محل زندگی فعلی است."),
        ("Im Iran.", False, "ایران مبدأ اوست («komme aus dem Iran»)."),
        ("In Hamburg.", False, "هامبورگ در جمله نیامده است."),
        ("In München.", False, "مونیخ در جمله نیامده است."),
    ], "«wohne in Berlin» محل زندگی فعلی است؛ ایران مبدأ است.",
        context="cp1-o3-a", family="residence-vs-origin",
        source_de="Ich komme aus dem Iran, aber ich wohne in Berlin.", purpose="checkpoint",
        checkpoint=CHECKPOINT_ID, size=4),
    task("cp1-o3-2", OBJECTIVES[2], "مبدأ", "«Sie wohnt in Zürich, aber sie kommt aus Spanien.» — او اهل کجاست؟", [
        ("Aus Spanien.", True, "درست است: «kommt aus» مبدأ را می‌گوید."),
        ("Aus Zürich.", False, "زوریخ محل زندگی فعلی اوست («wohnt in Zürich»)."),
        ("Aus der Schweiz.", False, "کشور محل زندگی اوست، نه مبدأ او."),
        ("Aus Italien.", False, "ایتالیا در جمله نیامده است."),
    ], "«kommt aus Spanien» مبدأ را می‌گوید و «wohnt in Zürich» محل زندگی است.",
        context="cp1-o3-b", family="origin-from-reading",
        source_de="Sie wohnt in Zürich, aber sie kommt aus Spanien.", purpose="checkpoint",
        checkpoint=CHECKPOINT_ID, size=4),
    task("cp1-o3-3", OBJECTIVES[2], "انتخاب پرسش درست", "دوستت می‌گوید «Ich wohne in Köln.» کدام پرسش با این پاسخ جور است؟", [
        ("Wo wohnst du?", True, "درست است: wo محل زندگی را می‌پرسد."),
        ("Woher kommst du?", False, "این پرسش مبدأ را می‌پرسد؛ Köln محل زندگی است."),
        ("Wie heißt du?", False, "این پرسش نام را می‌پرسد."),
        ("Woher wohnst du?", False, "این ساختمان در آلمانی طبیعی نیست؛ «wo wohnst du» درست است."),
    ], "پرسشِ محل زندگی «Wo wohnst du?» است و پاسخ «Ich wohne in Köln.» می‌گیرد.",
        context="cp1-o3-c", family="wo-vs-woher", purpose="checkpoint",
        checkpoint=CHECKPOINT_ID, size=4),
    task("cp1-o3-4", OBJECTIVES[2], "انتقال: فرم ثبت‌نام", "فرم «Wohnort» را پر می‌کنی. «Mein Name ist Kian. Ich bin in Isfahan geboren. Jetzt wohne ich in Köln. Der Kurs ist in Bonn.» کدام شهر؟", [
        ("Köln.", True, "درست است: «Jetzt wohne ich in Köln» محل زندگی فعلی است."),
        ("Isfahan.", False, "«geboren in Isfahan» زادگاه است، نه محل زندگی فعلی."),
        ("Bonn.", False, "بُن محل کلاس درس است، نه محل زندگی او."),
        ("Hamburg.", False, "هامبورگ در متن نیامده است."),
    ], "«Wohnort» محل زندگی است: «Jetzt wohne ich in Köln.» پس Köln.",
        context="cp1-o3-d-new", family="residence-form-transfer",
        source_de="Mein Name ist Kian. Ich bin in Isfahan geboren. Jetzt wohne ich in Köln. Der Kurs ist in Bonn.",
        transfer=True, difficulty=2, purpose="checkpoint", checkpoint=CHECKPOINT_ID, size=4,
        glossary="Wohnort = محل زندگی · geboren = متولد"),
]

# ---------------------------------------------------------------------------
# Recovery: a genuinely fresh checkpoint (12 new items, same objectives).
# ---------------------------------------------------------------------------
RECOVERY = [
    task("rec-o1-1", OBJECTIVES[0], "بازسازی: فهم معرفی", "این شخص کجا زندگی می‌کند؟", [
        ("In Dresden.", True, "درست است: «wohne in Dresden» محل زندگی است."),
        ("In Leipzig.", False, "لایپزیگ مبدأ اوست («komme aus Leipzig»)."),
        ("In Bremen.", False, "برمن در جمله نیامده است."),
        ("In Erfurt.", False, "ارفورت در جمله نیامده است."),
    ], "«komme aus Leipzig» مبدأ است؛ «wohne in Dresden» محل زندگی است.",
        context="rec-o1-a", family="identify-residence-recovery",
        source_de="Ich komme aus Leipzig und wohne in Dresden.", purpose="recovery",
        checkpoint=RECOVERY_ID, size=4),
    task("rec-o1-2", OBJECTIVES[0], "بازسازی: فهم نام", "نام این شخص چیست؟", [
        ("Armin.", True, "درست است: «Ich heiße Armin» نام را می‌گوید."),
        ("Amir.", False, "امیر در جمله نیامده؛ پس از «heiße» را بخوان."),
        ("Arman.", False, "ارمان در جمله نیامده است."),
        ("Reza.", False, "رضا در جمله نیامده است."),
    ], "«Ich heiße Armin» نام او را می‌گوید.",
        context="rec-o1-b", family="identify-name-recovery",
        source_de="Ich heiße Armin und wohne in Hannover.", purpose="recovery",
        checkpoint=RECOVERY_ID, size=4),
    task("rec-o1-3", OBJECTIVES[0], "بازسازی: شنیدن", "به جمله گوش کن. این شخص اهل کجاست؟", [
        ("Aus Bremen.", True, "درست است: «komme aus Bremen» مبدأ را می‌گوید."),
        ("Aus Hannover.", False, "هانوفر محل زندگی اوست («wohne in Hannover»)."),
        ("Aus Kiel.", False, "کیل در جمله نیامده است."),
        ("Aus Ulm.", False, "اولم در جمله نیامده است."),
    ], "«komme aus Bremen» مبدأ است؛ «wohne in Hannover» محل زندگی.",
        context="rec-o1-c", family="origin-listening-recovery",
        audio="Ich heiße Javad. Ich komme aus Bremen und wohne in Hannover.",
        skill="listening", purpose="recovery", checkpoint=RECOVERY_ID, size=4),
    task("rec-o1-4", OBJECTIVES[0], "بازسازی: انتقال", "«Ich heiße Sina. Ich komme aus dem Iran und wohne jetzt in Stuttgart.» — او در کدام شهر زندگی می‌کند؟", [
        ("In Stuttgart.", True, "درست است: «wohne jetzt in Stuttgart» محل زندگی است."),
        ("In Berlin.", False, "برلین در جمله نیامده است."),
        ("Im Iran.", False, "ایران مبدأ اوست."),
        ("In München.", False, "مونیخ در جمله نیامده است."),
    ], "«wohne jetzt in Stuttgart» محل زندگی فعلی است.",
        context="rec-o1-d", family="residence-transfer-recovery",
        source_de="Ich heiße Sina. Ich komme aus dem Iran und wohne jetzt in Stuttgart.",
        transfer=True, purpose="recovery", checkpoint=RECOVERY_ID, size=4),
    task("rec-o2-1", OBJECTIVES[1], "بازسازی: پاسخ آشنایی", "کسی می‌گوید «Hallo, ich bin Sara.» کدام پاسخ مناسب است؟", [
        ("Hallo Sara! Ich heiße Mina.", True, "درست است: سلام می‌کنی و نام خودت را می‌گویی."),
        ("Ich wohne in Köln.", False, "این پاسخ فقط محل زندگی را می‌گوید و به معرفی او پاسخ نمی‌دهد."),
        ("Woher kommst du?", False, "اول باید خودت را معرفی کنی؛ این پرسش برای شروع عجیب است."),
        ("Ich bin 30 Jahre alt.", False, "این جمله سن را می‌گوید، نه معرفی نام."),
    ], "پاسخ «Hallo Sara! Ich heiße Mina.» سلام و نام را با هم دارد.",
        context="rec-o2-a", family="reply-introduction-recovery", purpose="recovery",
        checkpoint=RECOVERY_ID, size=4),
    task("rec-o2-2", OBJECTIVES[1], "بازسازی: پرسش مبدأ", "می‌خواهی مبدأ طرف مقابل را بپرسی. کدام پرسش درست است؟", [
        ("Woher kommst du?", True, "درست است: woher مبدأ را می‌پرسد."),
        ("Wo wohnst du?", False, "این پرسش محل زندگی را می‌پرسد."),
        ("Wie heißt du?", False, "این پرسش نام را می‌پرسد."),
        ("Wie geht es dir?", False, "این پرسش حال کسی را می‌پرسد."),
    ], "«Woher kommst du?» یعنی «اهل کجایی؟»",
        context="rec-o2-b", family="ask-origin-recovery", purpose="recovery",
        checkpoint=RECOVERY_ID, size=4),
    task("rec-o2-3", OBJECTIVES[1], "بازسازی: پاسخ نام", "هم‌کلاسی می‌پرسد «Wie heißt du?» کدام پاسخ مناسب است؟", [
        ("Ich heiße Leila.", True, "درست است: این پاسخ نام را می‌گوید."),
        ("Ich wohne in Bonn.", False, "این پاسخ محل زندگی را می‌گوید، نه نام را."),
        ("Ich komme aus dem Iran.", False, "این پاسخ مبدأ را می‌گوید."),
        ("Ich mag Musik.", False, "این پاسخ علاقه را می‌گوید."),
    ], "«Wie heißt du?» با نام پاسخ می‌گیرد: «Ich heiße Leila.»",
        context="rec-o2-c", family="reply-name-recovery", purpose="recovery",
        checkpoint=RECOVERY_ID, size=4),
    task("rec-o2-4", OBJECTIVES[1], "بازسازی: انتقال پرسش و پاسخ", "در جلسهٔ آشنایی، کدام پاسخ به «Woher kommst du?» درست است؟", [
        ("Ich komme aus der Schweiz.", True, "درست است: این پاسخ مبدأ را می‌گوید."),
        ("Ich wohne in der Schweiz.", False, "این جمله محل زندگی را می‌گوید، نه مبدأ را."),
        ("Ich heiße Schweiz.", False, "این جمله بی‌معناست؛ Schweiz نام کشور است."),
        ("Ich komme in der Schweiz.", False, "حرف اضافه اشتباه است؛ با «kommen aus» مبدأ را می‌گوییم."),
    ], "پاسخ woher با «Ich komme aus …» ساخته می‌شود.",
        context="rec-o2-d", family="answer-origin-transfer-recovery",
        transfer=True, purpose="recovery", checkpoint=RECOVERY_ID, size=4),
    task("rec-o3-1", OBJECTIVES[2], "بازسازی: مبدأ", "«Er wohnt in Bonn, aber er kommt aus Italien.» — او اهل کجاست؟", [
        ("Aus Italien.", True, "درست است: «kommt aus Italien» مبدأ را می‌گوید."),
        ("Aus Bonn.", False, "بُن محل زندگی فعلی اوست («wohnt in Bonn»)."),
        ("Aus Spanien.", False, "اسپانیا در جمله نیامده است."),
        ("Aus Frankreich.", False, "فرانسه در جمله نیامده است."),
    ], "«kommt aus Italien» مبدأ را می‌گوید؛ «wohnt in Bonn» محل زندگی است.",
        context="rec-o3-a", family="origin-recovery",
        source_de="Er wohnt in Bonn, aber er kommt aus Italien.", purpose="recovery",
        checkpoint=RECOVERY_ID, size=4),
    task("rec-o3-2", OBJECTIVES[2], "بازسازی: wo / woher", "«Ich wohne in Hamburg.» کدام پرسش با این پاسخ جور است؟", [
        ("Wo wohnst du?", True, "درست است: wo مکانی را می‌پرسد."),
        ("Woher kommst du?", False, "این پرسش مبدأ را می‌پرسد، نه محل زندگی را."),
        ("Wie heißt du?", False, "این پرسش نام را می‌پرسد."),
        ("Woher wohnst du?", False, "این ترکیب در آلمانی طبیعی نیست."),
    ], "«Wo wohnst du?» مکانی را می‌پرسد و پاسخش «Ich wohne in …» است.",
        context="rec-o3-b", family="wo-woher-recovery", purpose="recovery",
        checkpoint=RECOVERY_ID, size=4),
    task("rec-o3-3", OBJECTIVES[2], "بازسازی: محل زندگی در برابر مبدأ", "«Ich komme aus Portugal und wohne jetzt in Berlin.» — او اهل کجاست؟", [
        ("Aus Portugal.", True, "درست است: «komme aus Portugal» مبدأ را می‌گوید."),
        ("Aus Berlin.", False, "برلین محل زندگی فعلی اوست."),
        ("Aus Spanien.", False, "اسپانیا در جمله نیامده است."),
        ("Aus Deutschland.", False, "آلمان محل زندگی است، نه مبدأ او."),
    ], "«komme aus Portugal» مبدأ است.",
        context="rec-o3-c", family="origin-reading-recovery",
        source_de="Ich komme aus Portugal und wohne jetzt in Berlin.", purpose="recovery",
        checkpoint=RECOVERY_ID, size=4),
    task("rec-o3-4", OBJECTIVES[2], "بازسازی: انتقال با فرم", "فرم «Wohnort» را پر می‌کنی. «Ich bin in Shiraz geboren. Ich wohne jetzt in Ulm. Mein Deutschkurs ist in Stuttgart.» کدام شهر؟", [
        ("Ulm.", True, "درست است: «wohne jetzt in Ulm» محل زندگی فعلی است."),
        ("Shiraz.", False, "شیراز زادگاه است، نه محل زندگی فعلی."),
        ("Stuttgart.", False, "اشتوتگارت محل کلاس درس است."),
        ("München.", False, "مونیخ در متن نیامده است."),
    ], "«Wohnort» یعنی محل زندگی: «wohne jetzt in Ulm».",
        context="rec-o3-d", family="residence-form-transfer-recovery",
        source_de="Ich bin in Shiraz geboren. Ich wohne jetzt in Ulm. Mein Deutschkurs ist in Stuttgart.",
        transfer=True, purpose="recovery", checkpoint=RECOVERY_ID, size=4,
        glossary="Wohnort = محل زندگی · geboren = متولد"),
]

# ---------------------------------------------------------------------------
# Delayed probes: one unseen, unassisted, fresh item per objective per window.
# ---------------------------------------------------------------------------
PROBES = {
    "1d": [
        task("probe-1d-o1", OBJECTIVES[0], "یادآوری پس از یک روز",
             "«Ich heiße Dara. Ich wohne in Essen.» — دارا کجا زندگی می‌کند؟", [
                 ("In Essen.", True, "درست است: «wohne in Essen» محل زندگی اوست."),
                 ("In Dortmund.", False, "دورتموند در جمله نیامده است."),
                 ("In Köln.", False, "کلن در جمله نیامده است."),
                 ("In Bonn.", False, "بُن در جمله نیامده است."),
             ], "«Ich wohne in Essen» محل زندگی او را می‌گوید.",
             context="probe-1d-o1", family="probe-residence", source_de="Ich heiße Dara. Ich wohne in Essen.",
             purpose="probe"),
        task("probe-1d-o2", OBJECTIVES[1], "یادآوری پس از یک روز",
             "کسی می‌پرسد «Woher kommst du?» کدام پاسخ مناسب است؟", [
                 ("Ich komme aus Tunesien.", True, "درست است: پاسخ woher مبدأ را می‌گوید."),
                 ("Ich wohne in Berlin.", False, "این پاسخ به «Wo wohnst du?» می‌خورد."),
                 ("Ich heiße Karim.", False, "این پاسخ نام را می‌گوید."),
                 ("Ich bin 22 Jahre alt.", False, "این پاسخ سن را می‌گوید."),
             ], "«Woher kommst du?» مبدأ را می‌پرسد: «Ich komme aus Tunesien.»",
             context="probe-1d-o2", family="probe-question-reply", purpose="probe"),
        task("probe-1d-o3", OBJECTIVES[2], "یادآوری پس از یک روز",
             "«Pia wohnt in Wien, aber sie kommt aus Ungarn.» — پیا اهل کجاست؟", [
                 ("Aus Ungarn.", True, "درست است: «kommt aus Ungarn» مبدأ را می‌گوید."),
                 ("Aus Wien.", False, "وین محل زندگی فعلی اوست."),
                 ("Aus Deutschland.", False, "آلمان در جمله نیامده است."),
                 ("Aus der Slowakei.", False, "اسلواکی در جمله نیامده است."),
             ], "«kommt aus Ungarn» مبدأ است؛ «wohnt in Wien» محل زندگی.",
             context="probe-1d-o3", family="probe-origin-residence",
             source_de="Pia wohnt in Wien, aber sie kommt aus Ungarn.", purpose="probe"),
    ],
    "7d": [
        task("probe-7d-o1", OBJECTIVES[0], "یادآوری پس از هفت روز",
             "«Hallo, ich bin Tara. Ich wohne in Mainz.» — تارا کجا زندگی می‌کند؟", [
                 ("In Mainz.", True, "درست است: «wohne in Mainz» محل زندگی اوست."),
                 ("In Kiel.", False, "کیل در جمله نیامده است."),
                 ("In Ulm.", False, "اولم در جمله نیامده است."),
                 ("In Trier.", False, "تریر در جمله نیامده است."),
             ], "«Ich wohne in Mainz» محل زندگی اوست.",
             context="probe-7d-o1", family="probe-residence",
             source_de="Hallo, ich bin Tara. Ich wohne in Mainz.", purpose="probe"),
        task("probe-7d-o2", OBJECTIVES[1], "یادآوری پس از هفت روز",
             "کسی می‌گوید «Hi, ich bin Ben.» کدام پاسخ مناسب است؟", [
                 ("Hi Ben! Ich heiße Sana.", True, "درست است: سلام و نام خودت را می‌گویی."),
                 ("Ich wohne in Hamburg.", False, "این جمله فقط محل زندگی را می‌گوید."),
                 ("Woher kommst du?", False, "این پرسش برای پاسخ به معرفی عجیب است."),
                 ("Ich komme aus Spanien.", False, "این جمله مبدأ را می‌گوید ولی سلام و نام را ندارد."),
             ], "پاسخ «Hi Ben! Ich heiße Sana.» طبیعی است.",
             context="probe-7d-o2", family="probe-reply-introduction", purpose="probe"),
        task("probe-7d-o3", OBJECTIVES[2], "یادآوری پس از هفت روز",
             "«Omar kommt aus Marokko und wohnt jetzt in Madrid.» — او اهل کجاست؟", [
                 ("Aus Marokko.", True, "درست است: «kommt aus Marokko» مبدأ را می‌گوید."),
                 ("Aus Madrid.", False, "مادرید محل زندگی فعلی اوست."),
                 ("Aus Spanien.", False, "اسپانیا محل زندگی اوست، نه مبدأ."),
                 ("Aus Ägypten.", False, "مصر در جمله نیامده است."),
             ], "«kommt aus Marokko» مبدأ است و «wohnt jetzt in Madrid» محل زندگی.",
             context="probe-7d-o3", family="probe-origin-residence",
             source_de="Omar kommt aus Marokko und wohnt jetzt in Madrid.", purpose="probe"),
    ],
}


def validate_task(row):
    errors = []
    options = row.get("options") or []
    if len(options) != 4:
        errors.append(f"{row.get('id')}: {len(options)} options")
        return errors
    texts = [normalize(option.get("text", "")) for option in options]
    if len(set(texts)) != 4 or any(not text for text in texts):
        errors.append(f"{row.get('id')}: options not four distinct normalized texts")
    if sum(bool(option.get("correct")) for option in options) != 1:
        errors.append(f"{row.get('id')}: correct count != 1")
    for field in ("id", "objective", "context", "family", "explanation_fa", "purpose", "difficulty"):
        if row.get(field) in (None, ""):
            errors.append(f"{row.get('id')}: missing {field}")
    for option in options:
        if not option.get("rationale_fa"):
            errors.append(f"{row.get('id')}: missing option rationale for {option.get('text')}")
    return errors


def item_by_id(item_id):
    for bucket in (PRACTICE, CHECKPOINT, RECOVERY, PROBES["1d"], PROBES["7d"]):
        for row in bucket:
            if row["id"] == item_id:
                return row
    raise KeyError(item_id)


def tasks_for(objective, purpose):
    """Authored tasks of one purpose/objective, e.g. a 1-day probe."""
    bucket = {
        "practice": PRACTICE, "checkpoint": CHECKPOINT,
        "recovery": RECOVERY, "probe-1d": PROBES["1d"], "probe-7d": PROBES["7d"],
    }[purpose]
    return [row for row in bucket if row["objective"] == objective]


def validate_content():
    errors = []
    scored = [*PRACTICE, *CHECKPOINT, *RECOVERY, *PROBES["1d"], *PROBES["7d"]]
    ids = [row["id"] for row in scored]
    if len(set(ids)) != len(ids):
        errors.append("duplicate item ids")
    for row in scored:
        errors.extend(validate_task(row))
    for label, rows in (("checkpoint", CHECKPOINT), ("recovery", RECOVERY)):
        checkpoint = {row["checkpoint"] for row in rows}
        if len(checkpoint) != 1:
            errors.append(f"{label}: one checkpoint id required")
        for objective in OBJECTIVES:
            group = [row for row in rows if row["objective"] == objective]
            if len(group) != 4:
                errors.append(f"{label}/{objective}: needs 4 items")
            if len({row["context"] for row in group}) != 4:
                errors.append(f"{label}/{objective}: needs 4 distinct contexts")
            if sum(bool(row["transfer"]) for row in group) != 1:
                errors.append(f"{label}/{objective}: needs exactly one transfer item")
    for window, rows in PROBES.items():
        for objective in OBJECTIVES:
            group = [row for row in rows if row["objective"] == objective]
            if len(group) != 1 or not group[0]["unseen"]:
                errors.append(f"probe {window}/{objective}: needs one unseen probe")
    checkpoint_ids = {row["id"] for row in CHECKPOINT}
    for label, rows in (("recovery", RECOVERY), ("probe-1d", PROBES["1d"]), ("probe-7d", PROBES["7d"])):
        if checkpoint_ids & {row["id"] for row in rows}:
            errors.append(f"{label}: reuses a checkpoint item")
    if checkpoint_ids & {row["id"] for row in PRACTICE}:
        errors.append("practice reuses a checkpoint item")
    return errors


CONTENT = {
    PILOT_KEY: {
        "objectives": OBJECTIVES,
        "objective_labels": OBJECTIVE_LABELS,
        "optional_extension": OPTIONAL_EXTENSION,
        "teaching": TEACHING,
        "extension": EXTENSION,
        "practice": PRACTICE,
        "checkpoint": CHECKPOINT,
        "recovery": RECOVERY,
        "probes": PROBES,
        "checkpoint_id": CHECKPOINT_ID,
        "recovery_id": RECOVERY_ID,
    }
}
