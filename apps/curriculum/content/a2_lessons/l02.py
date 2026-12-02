"""Lektion 2 — Gut aussehen: inline slices for the A2 self-study aggregators."""

DATA = {
    "number": 2,
    "audio": (
        (
            "2", "Starten wir! Aufgabe 2", 0,
            "این برنامهٔ رادیویی دربارهٔ چیست؟",
            ("مد و ظاهر", "قیمت بلیت قطار", "دستور پخت"),
            "سارا موهایش را چگونه توصیف می‌کند؟",
            ("lang und blond", "blond", "lange blonde Haare"),
        ),
        (
            "4_5", "Aufgabe 4 und 5", 0,
            "در این گفت‌وگو چه اتفاقی می‌افتد؟",
            ("خرید پلی‌ور در بوتیک", "سفارش غذا در رستوران", "گرفتن بلیت قطار"),
            "ماریا در پایان چه اندازه‌ای می‌پوشد؟",
            ("Größe 40", "40", "vierzig"),
        ),
    ),
    "workbook_tracks": {
        (2, 1): ("10A", "Track 07 Lektion 02 A10a", "07-a10a.mp3"),
    },
    "lesson": (
        "لباس و رنگ را توصیف کنم، چیزها را مقایسه کنم و در بوتیک خرید کنم.",
        "Ein Outfit für die Party",
        "Heute Abend ist die Party im Deutschkurs. Nila sucht ein Outfit. "
        "Sie trägt eine schwarze Hose und eine rote Bluse. Aber die Bluse ist zu klein. "
        "Sie geht in die Boutique am Markt. Die Verkäuferin zeigt ihr eine blaue Bluse in Größe 38. "
        "Die Bluse passt gut und steht ihr super. Nila nimmt sie und zahlt mit Karte.",
        ("نیلا دنبال چه چیزی است؟", "یک بلوز برای مهمانی", "یک کفش ورزشی", "یک کتاب درسی"),
        ("نیلا کدام بلوز را برمی‌دارد؟ به آلمانی بنویس.", "die blaue Bluse", "blaue Bluse", "eine blaue Bluse"),
        "Größen und Preise",
        "Boutique Mode am Markt\nÖffnungszeiten: Montag bis Samstag, 10–19 Uhr\n"
        "Bluse: 39,95 Euro · Größe 36–42\nRock: 49 Euro · Größe 34–44\n"
        "Jacke: 89 Euro\nZahlung: bar oder mit Karte",
        ("این برگه چه اطلاعاتی می‌دهد؟", "قیمت و اندازهٔ لباس‌ها", "برنامهٔ قطار", "منوی رستوران"),
        ("بلوز چند یورو است؟ به آلمانی بنویس.", "39,95 Euro", "39,95", "neununddreißig Euro"),
        "بگو امروز چه می‌پوشی و رنگ لباس‌هایت چیست. بعد بگو کدام رنگ را بیشتر دوست داری.",
        ("Welche Farbe hat dein Pullover?", "Welche Größe brauchst du?", "Wie viel kostet die Jacke?"),
    ),
    "translation": (
        "امشب در دورهٔ آلمانی مهمانی است. نیلا دنبال یک ست لباس می‌گردد. "
        "او شلوار مشکی و بلوز قرمز پوشیده است، ولی بلوز کوچک است. "
        "به بوتیک کنار بازار می‌رود. فروشنده یک بلوز آبی در اندازهٔ ۳۸ نشانش می‌دهد. "
        "بلوز اندازه‌اش است و خیلی به او می‌آید. نیلا آن را برمی‌دارد و با کارت پرداخت می‌کند.",
        "بوتیک مد کنار بازار — ساعت کاری: دوشنبه تا شنبه، ۱۰ تا ۱۹. "
        "بلوز: ۳۹٫۹۵ یورو · اندازهٔ ۳۶ تا ۴۲. دامن: ۴۹ یورو · اندازهٔ ۳۴ تا ۴۴. "
        "ژاکت: ۸۹ یورو. پرداخت: نقدی یا با کارت.",
    ),
    "spoken_models": (
        "Ich trage heute eine schwarze Hose und eine rote Bluse. Am liebsten trage ich Schwarz.",
        "Ich suche eine blaue Bluse in Größe 38. Was kostet sie?",
    ),
    "sounds": (
        "صدای ü و ö در رنگ و لباس",
        "نمونه‌ها را بلند بخوان؛ در «grün» و «Mütze» لب‌ها را گرد کن و صدای ö را در «schön» کوتاه نگه دار.",
        ("grün", "schön", "die Mütze", "Welche Größe?"),
    ),
    "grammar_refs": (None, 17, 19, 18),
    "workbook": (
        (19, "Farben und Akkusativ", "تمرین A1b و A3: شکل Akkusativ لباس‌ها را بنویس و رنگ‌ها را کامل کن."),
        (20, "Komparativ", "تمرین A5 و A6: مکالمهٔ بوتیک را مرتب کن و شکل مقایسه‌ای صفت‌ها را بنویس."),
        (23, "Frageformen im Text", "تمرین B3: پرسش‌های متن «Berlin macht Mode» را مرتب کن و به متن وصل کن."),
        (25, "Aussehen beschreiben", "تمرین C2 و C3: توصیف ظاهر را کامل کن و رنگ چشم و مو را بنویس."),
    ),
    "scene": (
        "در بوتیک",
        """
der Pullover,Pullover|Der Pullover ist blau und warm.|پلی‌ور آبی و گرم است.
die Hose,Hose|Die Hose ist zu eng.|شلوار خیلی تنگ است.
das Hemd,Hemd|Das Hemd ist weiß.|پیراهن سفید است.
der Rock,Rock|Der Rock ist billiger als die Jacke.|دامن از ژاکت ارزان‌تر است.
die Mütze,Mütze|Die Mütze ist grün.|کلاه بافتنی سبز است.
die Größe,Größe|Welche Größe brauchst du?|چه اندازه‌ای لازم داری؟
passen,passt|Die Jacke passt mir nicht.|ژاکت اندازه‌ام نیست.
stehen,steht|Das Kleid steht dir gut.|پیراهن به تو می‌آید.
""",
    ),
    "recap": (
        "Nila sucht ein Outfit für die Party. Die rote Bluse ist zu klein. "
        "In der Boutique bekommt sie eine blaue Bluse in Größe 38. "
        "Sie passt gut, steht ihr super und kostet 39,95 Euro. Nila zahlt mit Karte.",
        (
            ("نیلا چرا بلوز قرمز را نمی‌پوشد؟", "چون کوچک است/چون گران است/چون رنگش را دوست ندارد", "در متن آمده: die Bluse ist zu klein."),
            ("بلوز آبی چه اندازه‌ای دارد؟", "۳۸/۴۰/۳۶", "در متن آمده: eine blaue Bluse in Größe 38."),
        ),
    ),
    "more_examples": """
der Mantel,Mantel|Im Winter trage ich einen Mantel.|در زمستان پالتو می‌پوشم.
die Stiefel,Stiefel|Meine Stiefel sind schwarz.|چکمه‌های من مشکی هستند.
besser,besser|Diese Jacke ist besser als die andere.|این ژاکت از آن یکی بهتر است.
am liebsten,liebsten|Am liebsten trage ich Jeans.|از همه بیشتر شلوار جین می‌پوشم.
empfehlen,empfiehlt|Welchen Laden empfiehlst du?|کدام مغازه را توصیه می‌کنی؟
""",
}
