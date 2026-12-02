"""Grammar hub topics for Starten wir A2 Lektion 4 — Die Ferienwohnung.

Merged centrally by ``a2_topics`` / ``a2_topic_spec`` during the rollout.
"""

from .a2_topic_spec import topic

DRILLS = {
    "wohnung-es-gibt": """
Es gibt _ Balkon.|einen/eine/ein/keinen|یک بالکن وجود دارد.|بعد از es gibt مفعول مذکر einen می‌گیرد.
Es gibt _ Aufzug.|keinen/keine/kein/einen|آسانسور وجود ندارد.|Aufzug مذکر است؛ منفی آن keinen است.
Es gibt _ Waschmaschine.|eine/einen/ein/keine|یک ماشین لباسشویی وجود دارد.|Waschmaschine مؤنث است.
Es gibt _ Bad.|ein/einen/eine/kein|یک حمام وجود دارد.|Bad خنثی است.
""",
    "wohnung-lage": """
Die Wohnung liegt _ Süden.|im/in/am/ans|خانه در جنوب است.|جهت‌ها با im می‌آیند.
Das Rathaus ist _ der Mitte.|in/im/an/auf|شهرداری در مرکز است.|in der Mitte عبارت ثابت است.
Die Bäckerei ist _ der Nähe.|in/im/an/auf|نانوایی نزدیک است.|in der Nähe یعنی نزدیک.
Die U-Bahn-Station ist direkt _ dem Haus.|vor/vor das/hinter das/neben das|ایستگاه مترو درست جلوی خانه است.|Wo? + Dativ: vor dem Haus.
""",
    "wohnung-wohin": """
Ich stelle die Flasche _ Tisch.|auf den/auf dem/auf der/auf die|بطری را روی میز می‌گذارم.|Wohin? + Akkusativ مذکر: auf den Tisch.
Das Bild hängt _ Sofa.|über dem/über das/über den/über die|تابلو بالای مبل آویزان است.|Wo? + Dativ خنثی: über dem Sofa.
Ich lege den Schlüssel _ Schrank.|auf den/auf dem/auf der/auf die|کلید را روی کمد می‌گذارم.|حرکت به مقصد: auf den Schrank.
Ich stelle die Milch _ Kühlschrank.|in den/in dem/in der/in die|شیر را در یخچال می‌گذارم.|حرکت به داخل: in den Kühlschrank.
""",
}

REFERENCE_TABLES = {
    "wohnung-es-gibt": {
        "headers": ["جنس اسم", "es gibt + Akkusativ", "منفی"],
        "rows": [
            ["مذکر · der Balkon", "einen Balkon", "keinen Balkon"],
            ["مؤنث · die Garage", "eine Garage", "keine Garage"],
            ["خنثی · das Bad", "ein Bad", "kein Bad"],
        ],
        "note_fa": "بعد از es gibt اسم در Akkusativ می‌آید.",
    },
    "wohnung-lage": {
        "headers": ["پرسش", "پاسخ", "حالت"],
        "rows": [
            ["Wo liegt die Wohnung?", "im Süden von Berlin", "im + جهت"],
            ["Wo ist der Markt?", "in der Mitte der Stadt", "in der Mitte"],
            ["Was ist in der Nähe?", "Bäckerei und Supermarkt", "in der Nähe"],
            ["Wo ist die U-Bahn?", "direkt vor dem Haus", "vor + Dativ"],
        ],
        "note_fa": "برای مکان ثابت Wo? می‌پرسیم و Dativ می‌آید.",
    },
    "wohnung-wohin": {
        "headers": ["پرسش", "حرف اضافه", "Dativ (Wo?)", "Akkusativ (Wohin?)"],
        "rows": [
            ["auf", "روی", "auf dem Tisch", "auf den Tisch"],
            ["in", "در", "im Schrank", "in den Schrank"],
            ["unter", "زیر", "unter dem Bett", "unter das Bett"],
            ["neben", "کنار", "neben der Tür", "neben die Tür"],
            ["über", "بالای", "über dem Sofa", "über das Sofa"],
        ],
        "note_fa": "حرف اضافه ثابت می‌ماند؛ فقط حالت عوض می‌شود.",
    },
}

TOPICS = {
    4: (
        topic(
            "wohnung-es-gibt",
            "امکانات خانه: es gibt + Akkusativ",
            "نیلا آگهی یک خانهٔ تعطیلات را می‌خواند و از صاحب‌خانه می‌پرسد خانه چه چیزهایی دارد.",
            "es gibt همیشه با مفعول Akkusativ می‌آید.\n"
            "مذکر: einen Balkon؛ مؤنث: eine Garage؛ خنثی: ein Bad.\n"
            "منفی: keinen Aufzug / keine Heizung / kein Auto.",
            """
Es gibt _ Garten.|einen/eine/ein/keinen|یک باغ وجود دارد.|Garten مذکر است.
Es gibt _ Küche.|eine/einen/ein/keine|یک آشپزخانه وجود دارد.|Küche مؤنث است.
Es gibt _ Aufzug.|keinen/keine/kein/einen|آسانسور وجود ندارد.|منفی مذکر: keinen.
Es gibt _ Bad.|ein/einen/eine/kein|یک حمام وجود دارد.|Bad خنثی است.
""",
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(4, 1),
        ),
        topic(
            "wohnung-lage",
            "موقعیت خانه: im Süden، in der Mitte، in der Nähe",
            "نیلا و دوستش روی نقشهٔ برلین دنبال خانه می‌گردند و می‌پرسند خانه کجاست و چه چیزهایی نزدیک آن است.",
            "برای مکان از liegen استفاده می‌کنیم: Wo liegt die Wohnung?\n"
            "جهت‌ها با im می‌آیند: im Norden، im Süden، im Osten، im Westen.\n"
            "مرکز: in der Mitte؛ نزدیکی: in der Nähe؛ جلوی خانه: direkt vor dem Haus.",
            """
Wo _ die Wohnung?|liegt/legt/steht/ist|خانه کجاست؟|برای موقعیت جغرافیایی liegen می‌آید.
Die Wohnung liegt _ Norden.|im/in/am/ans|خانه در شمال است.|جهت با im.
Alle Geschäfte sind _ der Nähe.|in/im/an/auf|همهٔ مغازه‌ها نزدیک هستند.|in der Nähe عبارت ثابت است.
Das Rathaus ist _ der Mitte.|in/im/an/auf|شهرداری در مرکز است.|in der Mitte.
""",
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(4, 2),
        ),
        topic(
            "wohnung-wohin",
            "Wo یا Wohin؟ — Dativ و Akkusativ",
            "اولیویا و یاکوب خانه را مرتب می‌کنند: می‌گویند هر چیز کجاست و آن را کجا می‌گذارند.",
            "Wo? = مکان ثابت + Dativ: auf dem Tisch، im Schrank.\n"
            "Wohin? = حرکت به مقصد + Akkusativ: auf den Tisch، in den Schrank.\n"
            "افعال: stehen/liegen/hängen برای مکان؛ stellen/legen/hängen برای حرکت.",
            """
Die Teller stehen _ Küchenschrank.|im/in den/in der/auf den|بشقاب‌ها در کمد آشپزخانه هستند.|Wo? + Dativ: im Küchenschrank.
Ich stelle die Teller _ Küchenschrank.|in den/im/in der/auf dem|بشقاب‌ها را در کمد آشپزخانه می‌گذارم.|Wohin? + Akkusativ: in den Küchenschrank.
Das Messer liegt _ Tisch.|auf dem/auf den/auf der/auf die|چاقو روی میز است.|Wo? + Dativ: auf dem Tisch.
Ich lege das Messer _ Tisch.|auf den/auf dem/auf der/auf die|چاقو را روی میز می‌گذارم.|Wohin? + Akkusativ: auf den Tisch.
""",
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(4, 4),
        ),
    ),
}
