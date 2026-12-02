"""Authored Lektion 10 slices (Starten wir A2): polite service, Genitiv, adjectives, lassen."""

DATA = {
    "number": 10,
    "audio": (
        ("START", "Starten wir! Aufgabe 2", 0,
         "این گفت‌وگوها در کجا اتفاق می‌افتند؟",
         ("در مرکز خرید", "در ایستگاه قطار", "در مطب"),
         "مشتری اول کجا می‌خواهد قهوه بنوشد؟",
         ("im Café „Wochenende“", "im Café am Markt", "im ersten Stock")),
        ("9", "Aufgabe 9", 0,
         "این دیالوگ‌ها چه موضوع مشترکی دارند؟",
         ("پاسخ مؤدبانهٔ فروشنده", "قیمت بلیت", "دستور پخت"),
         "جملهٔ «Das ist die Farbe des Jahres» دربارهٔ چیست؟",
         ("رنگ کت", "اندازهٔ کفش", "قیمت شلوار")),
    ),
    "workbook_tracks": {
        (10, 2): ("7C", "Track 41 Lektion 10 B7c", "41-b7c.mp3"),
        (10, 4): ("13", "Track 43 Lektion 10 D13", "43-d13.mp3"),
    },
    "lesson": (
        "در فروشگاه مؤدبانه بپرسم، رنگ و کیفیت را با Genitiv بگویم، لباس را با صفت توصیف کنم و بگویم چه کاری را به چه کسی واگذار می‌کنم.",
        "Ein Geschenk für Stefanie",
        "Alexis sucht ein Geburtstagsgeschenk für Stefanie. Seine Kollegin Maike hilft ihm. "
        "Zuerst finden sie einen kleinen Vampir aus Plastik. Alexis sagt: „Ich schenke ihn ihr.“ "
        "Dann sieht er ein Parfüm und ein neues Buch. Die Qualität des Buches ist gut, aber Stefanie mag keine Bücher. "
        "Am Ende nimmt Alexis das Parfüm. Die Farbe des Parfüms gefällt ihm sehr gut. "
        "Er lässt es als Geschenk verpacken und schenkt es ihr am Abend.",
        ("الکسیس دنبال چه چیزیست؟", "هدیهٔ تولد برای استفانی", "بلیت قطار", "کتاب آشپزی"),
        ("الکسیس در پایان چه چیزی می‌خرد؟", "یک عطر", "یک گوشی", "یک کاپشن"),
        "Kunden-Online: Bewertung",
        "Kunden-Online\nProdukt: Lederjacke Modell Milano\nMaterial: echtes Leder\nFarbe: schwarz\nGröße: M\nPreis: 89 Euro\n"
        "Bewertung: Die Jacke ist elegant und die Qualität des Leders ist sehr gut. "
        "Ich bin mit dem neuen Mantel sehr zufrieden. Die Farbe des Jahres ist Schwarz.",
        ("این متن چه چیزی است؟", "نظر مشتری دربارهٔ یک محصول", "برنامهٔ قطار", "دستور پخت"),
        ("قیمت محصول چند یورو است؟", "89", "98"),
        "Ich suche ein Geschenk für meine Schwester. Die Farbe des Jahres ist Blau, und ich nehme die blaue Bluse. "
        "Ich lasse sie waschen und schenke sie ihr am Samstag.",
        ("Darf ich Ihnen helfen?", "Ja, sehr gerne. Ich suche eine Bluse.", "Ist das in Ordnung?"),
    ),
    "translation": (
        "الکسیس دنبال هدیهٔ تولد برای استفانی است. همکارش مایکه کمکش می‌کند. اول یک خون‌آشام کوچک پلاستیکی پیدا می‌کنند. الکسیس می‌گوید: «آن را به او هدیه می‌دهم.» بعد یک عطر و یک کتاب جدید می‌بیند. کیفیت کتاب خوب است ولی استفانی کتاب دوست ندارد. در پایان الکسیس عطر را برمی‌دارد. رنگ عطر خیلی خوشش می‌آید. می‌گذارد آن را به‌عنوان هدیه بسته‌بندی کنند و عصر به او هدیه می‌دهد.",
        "خرید آنلاین مشتریان. محصول: کاپشن چرمی مدل میلانو. جنس: چرم اصل. رنگ: مشکی. اندازه: M. قیمت: ۸۹ یورو. نظر: کاپشن شیک است و کیفیت چرم خیلی خوب است. از پالتوی جدید خیلی راضی هستم. رنگ سال مشکی است.",
    ),
    "spoken_models": (
        "Ich suche ein Geschenk für meine Schwester. Die Farbe des Jahres ist Blau, und die Qualität der Wolle ist gut. "
        "Ich kaufe die blaue Bluse und lasse sie waschen.",
        "Darf ich Ihnen helfen? — Ja, sehr gerne. Ich suche eine Bluse in Größe M. — Hier haben wir alle Größen. "
        "Ist das in Ordnung? — Aber ja, vielen Dank!",
    ),
    "sounds": (
        "پایان صفت: -e و -en",
        "نمونه‌ها را بلند بخوان؛ در «blau-e» پایان -e و در «neuen» پایان -en را واضح بگو.",
        ("der blaue Anzug", "das neue Hemd", "mit dem neuen Golf", "die italienischen Schuhe"),
    ),
    "grammar_refs": (None, None, None, None),
    "workbook": (
        (
            {"title_fa": "واژه‌های مرکز خرید", "instructions_fa": "تمرین A1–A2 کتاب کار را کامل کن: واژه‌های طبقه‌ها و مغازه‌ها را بنویس و جمله‌های مسیر را بساز.", "source_ref": "AB · Lektion 10 · A1–A2", "minutes": 7, "answer_url": "https://exercises.hueber.de/media/36/Starten_wir_A2_Loesungen_AB.pdf"},
            {"title_fa": "مؤدبانه بپرس", "instructions_fa": "تمرین A5–A7: درخواست‌های مؤدبانه و پاسخ‌های فروشگاه را مرور کن.", "source_ref": "AB · Lektion 10 · A5–A7", "minutes": 6, "answer_url": "https://exercises.hueber.de/media/36/Starten_wir_A2_Loesungen_AB.pdf"},
        ),
        (
            {"title_fa": "Genitiv در فروشگاه", "instructions_fa": "تمرین A11–A12: آرتیکل Genitiv را بگذار و عبارت‌های مالکیت را کامل کن.", "source_ref": "AB · Lektion 10 · A11–A12", "minutes": 8, "answer_url": "https://exercises.hueber.de/media/36/Starten_wir_A2_Loesungen_AB.pdf"},
            {"title_fa": "کیفیت و جنس", "instructions_fa": "تمرین A3–A4: جنس و متریال را با aus کامل کن و برای هر چیز یک جمله بنویس.", "source_ref": "AB · Lektion 10 · A3–A4", "minutes": 6, "answer_url": "https://exercises.hueber.de/media/36/Starten_wir_A2_Loesungen_AB.pdf"},
        ),
        (
            {"title_fa": "صفت پیش از اسم", "instructions_fa": "تمرین B9–B12: صفت را با پایان درست بنویس و جمله‌های Akkusativ را کامل کن.", "source_ref": "AB · Lektion 10 · B9–B12", "minutes": 8, "answer_url": "https://exercises.hueber.de/media/36/Starten_wir_A2_Loesungen_AB.pdf"},
            {"title_fa": "کمپلیمان و صفت", "instructions_fa": "تمرین B5–B6: جمله‌های تعریف را با صفت و ضمیر درست کامل کن.", "source_ref": "AB · Lektion 10 · B5–B6", "minutes": 6, "answer_url": "https://exercises.hueber.de/media/36/Starten_wir_A2_Loesungen_AB.pdf"},
        ),
        (
            {"title_fa": "lassen + مصدر", "instructions_fa": "تمرین C4–C6: فعل lassen را صرف کن و جمله‌های واگذاری کار را بنویس.", "source_ref": "AB · Lektion 10 · C4–C6", "minutes": 7, "answer_url": "https://exercises.hueber.de/media/36/Starten_wir_A2_Loesungen_AB.pdf"},
            {"title_fa": "هدیه دادن با دو مفعول", "instructions_fa": "تمرین D3–D5: ترتیب Dativ und Akkusativ را تمرین کن و جمله‌ها را با ضمیر بازنویسی کن.", "source_ref": "AB · Lektion 10 · D3–D5", "minutes": 8, "answer_url": "https://exercises.hueber.de/media/36/Starten_wir_A2_Loesungen_AB.pdf"},
        ),
    ),
    "scene": (
        "در مرکز خرید",
        """
Darf ich Sie bitten?,im Geschäft|Darf ich Sie bitten, hier zu warten?|اجازه هست از شما خواهش کنم اینجا صبر کنید؟
die Bestellung,ändern|Können Sie die Bestellung bitte ändern?|می‌توانید لطفاً سفارش را تغییر دهید؟
die Qualität,Genitiv|Die Qualität der Wolle ist sehr gut.|کیفیت پشم خیلی خوب است.
die Lederjacke,Anzug|Die schwarze Lederjacke ist cool, aber der blaue Anzug ist eleganter.|کاپشن چرمی مشکی باحال است، ولی کت آبی شیک‌تر است.
lassen,reparieren|Ich lasse den Stuhl reparieren.|می‌گذارم صندلی را تعمیر کنند.
schenken,Dativ|Ich schenke ihr die Rose.|گل رز را به او هدیه می‌دهم.
das Kompliment,Humor|Mein Kompliment für deinen Humor!|تعریف من برای شوخ‌طبعی‌ات!
zufrieden,Dativ|Ich bin mit dem neuen Golf zufrieden.|از گلف جدید راضی هستم.
die Größe,ändern|Haben Sie die Bluse vielleicht eine Nummer kleiner?|بلوز را شاید یک شماره کوچک‌تر دارید؟
elegant,Mantel|Der lange Mantel ist sehr elegant.|پالتوی بلند خیلی شیک است.
""",
    ),
    "recap": (
        "Nila ist im Einkaufszentrum. Die Farbe des Jahres ist Blau, und die Qualität der Wolle ist gut. "
        "Sie nimmt die blaue Bluse und lässt sie waschen. Am Abend schenkt sie sie ihrer Schwester.",
        (
            ("رنگ سال چیست؟", "آبی/مشکی/قرمز/سبز", "die Farbe des Jahres ist Blau."),
            ("نیلا بلوز را چه کار می‌کند؟", "می‌گذارد شسته شود/خودش می‌شوید/به فروشنده می‌دهد/دور می‌اندازد", "Sie lässt die Bluse waschen."),
        ),
    ),
    "more_examples": """
die Verkäuferin,bitten|Die Verkäuferin sagt: „Darf ich Sie bitten?“|فروشنده می‌گوید: «اجازه هست از شما خواهش کنم؟»
Ist das in Ordnung?,Termin|Bis nächsten Dienstag? Ist das in Ordnung?|تا سه‌شنبهٔ آینده؟ اشکالی ندارد؟
die Farbe,Jahr|Das ist die Farbe des Jahres.|این رنگ سال است.
die Schuhe,Genitiv|Die Farbe der Schuhe ist schwarz.|رنگ کفش‌ها مشکی است.
mit dem neuen Golf,zufrieden|Bist du mit dem neuen Golf zufrieden?|از گلف جدید راضی هستی؟
""",
}
