"""Lektion 12 grammar topics — Wechselpräpositionen, Wege, Verben mit Präpositionen."""

DRILLS = {
    "wohin-wo": """
Im Sommer fahren wir _ Meer.|ans/am/auf/ins|تابستان به دریا می‌رویم.|Wohin? → Akkusativ: ans Meer.
Jetzt sind wir _ Meer.|am/ans/im/auf|الان کنار دریا هستیم.|Wo? → Dativ: am Meer.
Im Winter fahren viele _ Berge.|in die/in den/in der/auf die|زمستان بسیاری به کوه می‌روند.|Wohin? جمع: in die Berge.
Im Winter sind viele _ Bergen.|in den/in die/in der/auf den|زمستان بسیاری در کوه هستند.|Wo? جمع: in den Bergen.
""",
    "weg-beschreiben": """
Gehen Sie bis _ Kreuzung.|zur/zum/zu der/von der|تا چهارراه بروید.|Kreuzung مؤنث است: bis zur.
Fahren Sie bis _ Bahnhof.|zum/zur/zu den/vom|تا ایستگاه برانید.|Bahnhof مذکر است: bis zum.
Ich komme gerade _ Flughafen.|vom/von der/aus der/zur|همین حالا از فرودگاه آمده‌ام.|von + dem = vom.
Sie kommt _ Lokal.|aus dem/aus der/vom/von der|او از رستوران بیرون می‌آید.|از داخل: aus dem Lokal.
""",
    "verben-praepositionen": """
Ich freue mich _ den Urlaub.|auf/für/über/an|منتظر تعطیلات هستم.|sich freuen auf + Akkusativ.
Wir interessieren uns _ die Kultur.|für/auf/über/an|ما به فرهنگ علاقه داریم.|sich interessieren für.
Er ärgert sich _ die Preise.|über/auf/für/an|او از قیمت‌ها ناراضی است.|sich ärgern über.
Sie träumt _ einer Reise.|von/auf/für/über|او خواب سفری می‌بیند.|träumen von + Dativ.
""",
}

REFERENCE_TABLES = {
    "wohin-wo": {
        "headers": ["پرسش", "Akkusativ (مقصد)", "Dativ (محل)"],
        "rows": [
            ["دریا", "ans Meer", "am Meer"],
            ["کوه", "in die Berge", "in den Bergen"],
            ["روستا", "aufs Land", "auf dem Land"],
            ["جزیره", "auf die Insel", "auf der Insel"],
            ["شهر", "in die Stadt", "in der Stadt"],
        ],
        "note_fa": "همان حرف اضافه با دو حالت: Akkusativ برای Wohin و Dativ برای Wo.",
    },
    "weg-beschreiben": {
        "headers": ["حرف اضافه", "Dativ", "مثال"],
        "rows": [
            ["bis zu", "dem / der", "bis zum Bahnhof"],
            ["bis zu", "der", "bis zur Kreuzung"],
            ["aus", "dem / der", "aus dem Lokal"],
            ["von", "dem / der", "vom Flughafen"],
        ],
        "note_fa": "zum = zu dem، zur = zu der، vom = von dem.",
    },
    "verben-praepositionen": {
        "headers": ["فعل", "حرف اضافه", "حالت"],
        "rows": [
            ["sich freuen", "auf", "Akkusativ"],
            ["sich interessieren", "für", "Akkusativ"],
            ["sich ärgern", "über", "Akkusativ"],
            ["sich erinnern", "an", "Akkusativ"],
            ["warten", "auf", "Akkusativ"],
            ["träumen", "von", "Dativ"],
        ],
        "note_fa": "فعل را با حرف اضافه و حالتش یک‌جا حفظ کن.",
    },
}

from .a2_topic_spec import topic  # noqa: E402

TOPICS = {
    12: (
        topic("wohin-wo", "کجا و به کجا؟ — an، in، auf",
              "برای آخر هفته مقصد انتخاب می‌کنی: به دریا، به کوه یا به روستا. بعد از رسیدن می‌گویی کجا هستی.",
              "پس از فعل حرکت (fahren، fliegen، gehen) مقصد با Akkusativ می‌آید: ans Meer، in die Berge، aufs Land.\n"
              "پس از sein و bleiben محل با Dativ می‌آید: am Meer، in den Bergen، auf dem Land.\n"
              "ادغام‌ها را حفظ کن: am، ans، im، ins، aufs.",
              DRILLS["wohin-wo"], supplement=(12, 1), drills=DRILLS, tables=REFERENCE_TABLES),
        topic("weg-beschreiben", "مسیر را نشان بده — bis zum، vom، aus dem",
              "در شهر گم شده‌ای و پذیرش هتل مسیر را توضیح می‌دهد: تا ایستگاه، از کنار استخر و بعد به راست.",
              "bis zu + Dativ یعنی «تا ...»: bis zum Bahnhof، bis zur Kreuzung.\n"
              "aus + Dativ برای خروج از داخل است: aus dem Lokal، aus der U-Bahn؛ von + Dativ برای آمدن از سمت: vom Flughafen.\n"
              "برای مسیر از imperative رسمی استفاده کن: Gehen Sie geradeaus. Fahren Sie bis zum Bahnhof. Dann links.",
              DRILLS["weg-beschreiben"], supplement=(12, 2), drills=DRILLS, tables=REFERENCE_TABLES),
        topic("verben-praepositionen", "فعل‌ها با حرف اضافه — Worauf freust du dich?",
              "نینا و استفی دربارهٔ سفر حرف می‌زنند: هر کس می‌گوید منتظر چه چیزی است و به چه چیزی علاقه دارد.",
              "حرف اضافهٔ فعل را همراه خودش حفظ کن: sich freuen auf، sich interessieren für، sich ärgern über، sich erinnern an، warten auf (Akkusativ) و träumen von (Dativ).\n"
              "برای پرسیدن از چیز: wo + حرف اضافه (Worauf? Wofür? Worüber؟) و برای اشاره: da + حرف اضافه (darauf، dafür، darüber، daran).",
              DRILLS["verben-praepositionen"], supplement=(12, 3), drills=DRILLS, tables=REFERENCE_TABLES),
    ),
}
