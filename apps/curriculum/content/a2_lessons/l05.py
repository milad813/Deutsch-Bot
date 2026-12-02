"""Lektion 5 — Guten Appetit: authorede Slice für die Aggregatoren."""

DATA = {
    "number": 5,
    "audio": (
        ("START", "Starten wir! Aufgabe 2", 0, "این گفت‌وگو دربارهٔ چیست؟",
         ("باز کردن خریدها", "سفارش در رستوران", "خرید لباس"),
         "پدر از تئو چه می‌خواهد؟", ("beim Auspacken helfen", "auspacken", "helfen")),
        ("4", "Aufgabe 4", 0, "این گفت‌وگو کجا اتفاق می‌افتد؟",
         ("در رستوران", "در سوپرمارکت", "در آشپزخانه"),
         "میا به‌عنوان پیش‌غذا چه سفارش می‌دهد؟", ("einen kleinen Salat", "einen Salat", "Salat")),
    ),
    "lesson": (
        "یاد بگیرم خرید و موجودی آشپزخانه را با ضمیرهای نامعین بگویم و در رستوران مؤدبانه سفارش بدهم و حساب کنم.",
        "Einkaufen für die Party",
        "Max und Theo packen am Freitag die Einkäufe aus. Sie haben Nudeln, Salz, Chips und Birnen gekauft. "
        "Theo sucht einen Löffel und ein Glas. Max sagt: Hier ist doch einer. Und hier sind doch welche. "
        "Am Samstag hat Theo Geburtstag. Max ist aber morgen in Wien und besucht Mia. "
        "Deshalb hilft seine Mutter und kauft mit der Kauf24-App ein. Sieben Flaschen Orangensaft sind genug. "
        "Chips brauchen sie nicht, denn Max hat noch welche.",
        ("داستان دربارهٔ چیست؟", "خرید برای تولد تئو", "سفر کاری به هامبورگ", "خرید کتاب"),
        ("مکس آخر هفته کجا می‌رود؟", "nach Wien", "Wien", "in Wien"),
        "Einkaufsliste",
        "Einkaufsliste für Theos Geburtstag\nNudeln: 2 Päckchen\nSalz: 1 Päckchen\n"
        "Orangensaft: 7 Flaschen\nChips: keine (wir haben noch welche)\nBirnen: 1 Kilo\n"
        "Kuchen: 1 Torte\nMineralwasser: 6 Flaschen",
        ("این سند چیست؟", "لیست خرید", "صورتحساب رستوران", "برنامهٔ قطار"),
        ("چند بطری آب پرتقال لازم است؟", "sieben", "7", "sieben Flaschen"),
        "Am Samstag hat Theo Geburtstag. Ich kaufe Nudeln, Salz und Orangensaft. Sieben Flaschen sind genug. "
        "Chips brauchen wir nicht, ich habe noch welche. Meine Mutter backt eine Torte.",
        (
            "Kellner: Was hätten Sie gerne?",
            "Mia: Ich hätte gerne eine Suppe als Vorspeise.",
            "Kellner: Und als Hauptspeise?",
            "Max: Ich hätte gerne das Schnitzel mit Salat.",
        ),
    ),
    "translation": (
        "مکس و تئو روز جمعه خریدها را باز می‌کنند. آن‌ها نودل، نمک، چیپس و گلابی خریده‌اند. تئو دنبال یک قاشق و یک لیوان می‌گردد. مکس می‌گوید: یکی اینجاست. و اینجا هم چند تا هست. شنبه تولد تئو است. اما مکس فردا در وین است و میا را می‌بیند. برای همین مادرش کمک می‌کند و با اپ Kauf24 خرید می‌کند. هفت بطری آب پرتقال کافی است. چیپس لازم ندارند، چون مکس هنوز چند بسته دارد.",
        "لیست خرید تولد تئو. نودل: ۲ بستهٔ کوچک. نمک: ۱ بستهٔ کوچک. آب پرتقال: ۷ بطری. چیپس: لازم نیست (هنوز چند بسته داریم). گلابی: ۱ کیلو. کیک: ۱ کیک. آب معدنی: ۶ بطری.",
    ),
    "spoken_models": (
        "Ich kaufe für die Party ein. Ich brauche Nudeln, Salz und Orangensaft. Sieben Flaschen sind genug. "
        "Chips habe ich noch welche.",
        "Ich hätte gerne einen Salat. — Und was möchten Sie trinken? — Ein Mineralwasser, bitte.",
    ),
    "sounds": (
        "تکیهٔ فعل‌های جداشدنی",
        "نمونه‌ها را بلند بخوان؛ در فعل‌های جداشدنی تکیه روی پیشوند است: EINkaufen، AUSpacken، EINladen، AUFstehen.",
        ("einkaufen", "auspacken", "einladen", "aufstehen"),
    ),
    "grammar_refs": (None, None, None, None),
    "workbook": (
        ((67, "Lebensmittel", "تمرین A1–A2: فعل مناسب را انتخاب کن و اسم‌های غذا را با آرتیکل بنویس."),
         (68, "Akkusativ", "تمرین A2: آرتیکل‌های Akkusativ را در جمله‌های خرید کامل کن.")),
        ((70, "einer/welche", "تمرین A9a–9c: جای خالی را با ضمیر نامعین درست پر کن."),
         (72, "einen/eins/eine", "تمرین B8b–8c: برای هر اسم ضمیر einen/eins/eine/welche را انتخاب کن.")),
        ((74, "Reservieren", "تمرین C1–C2: کشور و زبان را بنویس و جمله‌های دعوت را کامل کن."),
         (76, "Konjunktiv II", "تمرین C6: جدول hätte و könnte را کامل کن.")),
        ((76, "Im Restaurant", "تمرین C4–C5: جمله‌های گارسون و مهمان را مرتب کن و دیالوگ را بنویس."),
         (78, "Höflich bestellen", "تمرین C7b–C7d: جمله‌های مؤدبانه را انتخاب کن و دیالوگ را پر کن.")),
        ((77, "Trinkgeld", "تمرین C12: متن رستوران و انعام را با واژه‌های داده‌شده کامل کن."),
         (77, "Mein Menü", "یک منوی کوتاه برای شام دوستانه بنویس و مؤدبانه سفارش بده.")),
    ),
    "scene": (
        "خرید و رستوران",
        """
die Tüte,Hier ist doch eine.|Ich brauche eine Tüte. — Hier ist doch eine.|به یک کیسه نیاز دارم. — یکی اینجاست.
das Glas,Da ist doch eins.|Wo ist ein Glas? — Da ist doch eins.|لیوان کجاست؟ — یکی آنجاست.
die Chips,welche|Haben wir noch Chips? — Ja, wir haben noch welche.|چیپس داریم؟ — بله، هنوز چند بسته داریم.
die Einkaufsliste,genug|Sieben Flaschen sind genug. Schreib es auf die Einkaufsliste.|هفت بطری کافی است. در لیست خرید بنویس.
die Verpackung,ohne|Der Laden verkauft Produkte ohne Verpackung.|این فروشگاه محصولات را بدون بسته‌بندی می‌فروشد.
der Müll,die Tonne|Der Müll kommt in die Tonne.|زباله در سطل ریخته می‌شود.
die Speisekarte,Haben Sie gewählt?|Die Speisekarte, bitte! — Haben Sie schon gewählt?|منو، لطفاً! — انتخاب کرده‌اید؟
die Vorspeise,hätte|Ich hätte gerne eine Suppe als Vorspeise.|به‌عنوان پیش‌غذا سوپ می‌خواهم.
die Hauptspeise,hätte|Als Hauptspeise hätte ich gerne das Schnitzel.|به‌عنوان غذای اصلی شنیتسل می‌خواهم.
die Nachspeise,Eis|Zur Nachspeise hätte ich gerne ein Eis.|برای دسر بستنی می‌خواهم.
die Rechnung,Könnte ich zahlen?|Wir hätten gerne die Rechnung. Könnte ich bitte zahlen?|صورتحساب می‌خواهیم. می‌توانم لطفاً حساب کنم؟
das Trinkgeld,Stimmt so.|Stimmt so, das Trinkgeld ist für Sie.|باقی‌اش مال شما، انعام برای شماست.
reservieren,Tisch|Ich möchte einen Tisch für zwei Personen reservieren.|می‌خواهم میزی برای دو نفر رزرو کنم.
bestellen,Könnten wir|Könnten wir bitte bestellen?|می‌توانیم لطفاً سفارش بدهیم؟
empfehlen,Was können Sie|Was können Sie mir empfehlen?|چه چیزی به من پیشنهاد می‌کنید؟
""",
    ),
    "recap": (
        "Mia und Max sind in Wien im Restaurant. Mia reserviert einen Tisch und bestellt eine Suppe als Vorspeise. "
        "Max nimmt das Schnitzel mit Salat. Am Ende möchten sie zahlen. Die Rechnung kostet achtundzwanzig Euro. "
        "Mia gibt dreißig Euro und sagt: Stimmt so.",
        (
            ("میا چه چیزی به‌عنوان پیش‌غذا سفارش می‌دهد؟", "سوپ/سالاد/شنیتسل/بستنی", "Als Vorspeise hätte ich gerne eine Suppe."),
            ("چرا میا می‌گوید «Stimmt so»؟", "باقی پول انعام است/صورتحساب اشتباه است/غذا سرد است", "Stimmt so یعنی باقی پول برای گارسون می‌ماند."),
        ),
    ),
    "more_examples": """
einer,Hier ist doch|Hier ist doch einer.|یکی اینجاست.
eins,Da ist doch|Da ist doch eins.|یکی آنجاست.
welche,Hier sind doch|Hier sind doch welche.|این‌ها هم اینجا هستند.
genug,Orangensaft|Sieben Flaschen Orangensaft sind genug.|هفت بطری آب پرتقال کافی است.
zu wenig,Salz|Wir haben zu wenig Salz für die Suppe.|برای سوپ نمک کم داریم.
hätte gerne,Ich|Ich hätte gerne eine Portion Eis.|یک پرس بستنی می‌خواهم.
Könnten wir,Könnten wir bitte bestellen?|Könnten wir bitte bestellen?|می‌توانیم لطفاً سفارش بدهیم؟
Könnte ich,Könnte ich bitte zahlen?|Könnte ich bitte zahlen?|می‌توانم لطفاً حساب کنم؟
Trinkgeld,Stimmt so|Stimmt so, das ist für Sie.|باقی‌اش مال شما.
Reservieren,Tisch|Ich möchte einen Tisch reservieren.|می‌خواهم میز رزرو کنم.
""",
}
