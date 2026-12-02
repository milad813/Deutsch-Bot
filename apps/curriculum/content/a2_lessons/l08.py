"""Lektion 8 — Glück und Gesundheit: authored slices for the A2 aggregators."""

_STORY = (
    "Nila ist krank. Sie hat Husten, Schnupfen und Kopfschmerzen, seit drei Tagen. "
    "Am Montag geht sie zu Dr. Brinkmann in die Arztpraxis. "
    "\"Was fehlt Ihnen denn?\", fragt der Arzt. \"Ich fühle mich schwach und mein Kopf tut weh\", sagt Nila. "
    "Der Arzt untersucht sie und schreibt ein Rezept. \"Nehmen Sie die Tabletten dreimal täglich vor dem Essen. "
    "Und bleiben Sie im Bett!\" Danach geht Nila in die Apotheke. "
    "Die Apothekerin sagt: \"Das macht dann fünf Euro Rezeptgebühr.\" "
    "Zwei Wochen später ist Nila wieder gesund. Sie trifft Leo im Kurs. "
    "\"Ich wäre jetzt gerne am Meer\", sagt Leo. \"Ich auch. Aber ich bin schon glücklich, wenn ich gesund bin\", "
    "antwortet Nila. Leo lacht: \"Du bist ein glücklicher Mensch!\""
)

_DOCUMENT = (
    "Apotheke am Markt\n"
    "Sprechstunde: Montag bis Freitag von 8 bis 18 Uhr, Samstag von 9 bis 12 Uhr.\n"
    "Tabletten: dreimal täglich vor dem Essen, immer mit viel Wasser.\n"
    "Rezeptgebühr: 5 Euro. Bitte bringen Sie die Quittung mit."
)

DATA = {
    "number": 8,
    "audio": (
        ("START", "Starten wir! Aufgabe 1", 0,
         "این مسابقه دربارهٔ چیست؟",
         ("بدن انسان و اعداد آن", "قیمت دارو در آلمان", "برنامهٔ کلاس زبان"),
         "قلب سالم در روز چند بار می‌تپد؟",
         ("100.000-mal", "100.000", "hunderttausend")),
        ("10_11", "Aufgabe 10 und 11", 0,
         "این گفت‌وگوها کجا اتفاق می‌افتند؟",
         ("در داروخانه", "در مطب پزشک", "در کلاس زبان"),
         "مشتری اول چه دردی دارد؟",
         ("Magenschmerzen", "Magen", "Bauchschmerzen")),
    ),
    "workbook_tracks": {
        (8, 1): ("11B", "Track 31 Lektion 08 A11b", "31-a11b.mp3"),
        (8, 3): ("15D", "Track 33 Lektion 08 B15d", "33-b15d.mp3"),
        (8, 4): ("12A", "Track 35 Lektion 08 D12a", "35-d12a.mp3"),
    },
    "lesson": (
        "در مطب و داروخانه مشکل جسمی را بگویم، دو چیز را مقایسه کنم، آرزویم را با wäre بگویم و کسی را با صفت توصیف کنم.",
        "Ein Tag in der Praxis",
        _STORY,
        ("نیلا چرا به مطب می‌رود؟", "چون بیمار است", "چون کار می‌کند", "چون آلمانی یاد می‌گیرد"),
        ("دکتر چه چیزی برای نیلا می‌نویسد؟", "ein Rezept", "Rezept", "ein Rezept für Tabletten"),
        "Apotheke am Markt",
        _DOCUMENT,
        ("این برگه متعلق به کجاست؟", "داروخانه", "مطب", "کلاس زبان"),
        ("دارو را چند بار در روز باید خورد؟", "dreimal täglich", "dreimal", "3-mal"),
        "به دکتر بگو چه دردی داری، از چه زمانی و چه دارویی می‌خواهی. آخر از او خداحافظی کن.",
        ("Guten Tag. Was fehlt Ihnen denn?", "Mein Kopf tut weh, seit gestern.", "Die Sprechstunde ist von 14 bis 18 Uhr."),
    ),
    "translation": (
        "نیلا بیمار است. سه روز است سرفه، آبریزش بینی و سردرد دارد. دوشنبه به مطب دکتر برینکمان می‌رود. دکتر می‌پرسد: «چه مشکلی دارید؟» نیلا می‌گوید: «احساس ضعف می‌کنم و سرم درد می‌کند.» دکتر او را معاینه می‌کند و نسخه می‌نویسد: «قرص‌ها را روزی سه بار قبل از غذا بخورید و در تخت بمانید!» بعد نیلا به داروخانه می‌رود. داروساز می‌گوید: «پنج یورو هزینهٔ نسخه می‌شود.» دو هفته بعد نیلا دوباره سالم است. در کلاس لئو را می‌بیند. لئو می‌گوید: «الان دوست داشتم کنار دریا باشم.» نیلا جواب می‌دهد: «من هم. ولی اگر سالم باشم خوشحالم.» لئو می‌خندد: «تو انسان خوشحالی هستی!»",
        "داروخانهٔ کنار میدان. ساعت پذیرش: دوشنبه تا جمعه از ۸ تا ۱۸، شنبه از ۹ تا ۱۲. قرص‌ها: روزی سه بار قبل از غذا و همیشه با آب زیاد. هزینهٔ نسخه: ۵ یورو. لطفاً رسید را همراه بیاورید.",
    ),
    "spoken_models": (
        "Ich bin krank. Mein Kopf tut weh und ich habe Fieber, seit zwei Tagen. Ich gehe zum Arzt, "
        "weil ich ein Rezept brauche. Die Sprechstunde ist von 9 bis 12 Uhr. Danach gehe ich in die Apotheke.",
        "Guten Tag. Was fehlt Ihnen denn? — Ich habe Halsschmerzen, seit gestern. — Haben Sie Fieber? — "
        "Ja, 38. — Dann bleiben Sie im Bett und trinken Sie viel. Hier ist Ihr Rezept. — Danke. Bis morgen!",
    ),
    "sounds": (
        "صدای ch و پایان -t در tut weh",
        "در «Kopfschmerzen» و «Zahnschmerzen» صدای ch را نرم بگو و در «tut weh» پایان -t را واضح ادا کن؛ سپس جمله را کامل بخوان.",
        ("Kopfschmerzen", "Zahnschmerzen", "Mein Kopf tut weh.", "Bis morgen!"),
    ),
    "grammar_refs": (11, 13, 17, 14),
    "workbook": (
        (
            {"title_fa": "درد و بیماری", "instructions_fa": "تمرین A1–A3: واژه‌های مطب را در جمله بگذار و پرسش‌های دکتر را کامل کن.", "source_ref": "AB Lektion 8 · A1–A3", "minutes": 8, "answer_url": "https://exercises.hueber.de/media/36/Starten_wir_A2_Loesungen_AB.pdf"},
            {"title_fa": "von … bis و bis", "instructions_fa": "تمرین A4–A6: بازهٔ زمانی و روزهای هفته را با bis، seit و von … bis کامل کن.", "source_ref": "AB Lektion 8 · A4–A6", "minutes": 7, "answer_url": "https://exercises.hueber.de/media/36/Starten_wir_A2_Loesungen_AB.pdf"},
        ),
        (
            {"title_fa": "Komparativ و Superlativ", "instructions_fa": "تمرین B5: جدول صفت‌ها را با -er و am …-sten پر کن.", "source_ref": "AB Lektion 8 · B5", "minutes": 8, "answer_url": "https://exercises.hueber.de/media/36/Starten_wir_A2_Loesungen_AB.pdf"},
            {"title_fa": "als یا wie", "instructions_fa": "تمرین B8–B9: جمله‌های مقایسه را با als یا wie کامل کن.", "source_ref": "AB Lektion 8 · B8–B9", "minutes": 7, "answer_url": "https://exercises.hueber.de/media/36/Starten_wir_A2_Loesungen_AB.pdf"},
        ),
        (
            {"title_fa": "آرزو با wäre", "instructions_fa": "تمرین B13–B14: جدول wäre را پر کن و به پرسش «Wo wärst du am liebsten?» پاسخ بده.", "source_ref": "AB Lektion 8 · B13–B14", "minutes": 8, "answer_url": "https://exercises.hueber.de/media/36/Starten_wir_A2_Loesungen_AB.pdf"},
            {"title_fa": "در برنامهٔ رادیویی", "instructions_fa": "تمرین B15: جمله‌های مجری و مهمان را با wären/wärt کامل کن.", "source_ref": "AB Lektion 8 · B15", "minutes": 7, "answer_url": "https://exercises.hueber.de/media/36/Starten_wir_A2_Loesungen_AB.pdf"},
        ),
        (
            {"title_fa": "پایان صفت پس از ein", "instructions_fa": "تمرین C6–C7: صفت را با پایان درست پیش از اسم بنویس.", "source_ref": "AB Lektion 8 · C6–C7", "minutes": 8, "answer_url": "https://exercises.hueber.de/media/36/Starten_wir_A2_Loesungen_AB.pdf"},
            {"title_fa": "توصیف افراد", "instructions_fa": "تمرین C8–C10: افراد را با «Was für ein …!» توصیف کن و پایان صفت را بررسی کن.", "source_ref": "AB Lektion 8 · C8–C10", "minutes": 7, "answer_url": "https://exercises.hueber.de/media/36/Starten_wir_A2_Loesungen_AB.pdf"},
        ),
    ),
    "scene": (
        "در مطب و داروخانه",
        """
die Sprechstunde,Arzt|Die Sprechstunde ist von 14 bis 18 Uhr.|ساعت پذیرش از ۱۴ تا ۱۸ است.
der Schmerz,Arzt|Wo ist der Schmerz? — Hier, am Arm.|درد کجاست؟ — اینجا، روی بازو.
die Grippe,krank|Ich habe Grippe und bleibe im Bett.|آنفلوانزا دارم و در تخت می‌مانم.
der Unfall,verletzt|Ein Unfall. Ich bin mit dem Fahrrad gefallen.|یک تصادف. با دوچرخه زمین خوردم.
verletzt,Arm|Mein Arm ist verletzt und tut weh.|بازویم زخمی است و درد می‌کند.
die Apotheke,Rezept|Ich gehe mit dem Rezept in die Apotheke.|با نسخه به داروخانه می‌روم.
untersuchen,Arzt|Dr. Brinkmann untersucht den Patienten.|دکتر برینکمان بیمار را معاینه می‌کند.
überweisen,Orthopäde|Der Arzt überweist mich an einen Orthopäden.|دکتر مرا به یک متخصص ارتوپدی ارجاع می‌دهد.
glücklich,Gesundheit|Ich bin glücklich, wenn ich gesund bin.|اگر سالم باشم خوشحالم.
zufrieden,Gesundheit|Sie ist mit ihrer Gesundheit zufrieden.|او از سلامتی‌اش راضی است.
optimistisch,Glück|Optimistische Menschen lachen mehr.|افراد خوش‌بین بیشتر می‌خندند.
gestresst,Stress|Nach der Arbeit bin ich oft gestresst.|بعد از کار اغلب پراسترس‌ام.
Spaß am Leben haben,Glück|Sie hat Spaß am Leben und kennt keinen Stress.|او از زندگی لذت می‌برد و استرس نمی‌شناسد.
""",
    ),
    "recap": (
        "Nila ist drei Tage krank. Sie hat Husten und Kopfschmerzen. Dr. Brinkmann untersucht sie und schreibt ein Rezept. "
        "Die Sprechstunde ist von 14 bis 18 Uhr. Nila geht in die Apotheke und bezahlt fünf Euro Rezeptgebühr. "
        "Zwei Wochen später ist sie wieder gesund und sagt: \"Ich bin glücklich, wenn ich gesund bin.\"",
        (
            ("نیلا چه مشکلی دارد؟", "سرفه و سردرد/دل‌درد و تب/زخم بازو/شکستگی پا", "متن می‌گوید: Husten und Kopfschmerzen."),
            ("هزینهٔ نسخه چند یوروست؟", "پنج یورو/سه یورو/ده یورو/هیچ", "در متن آمده: fünf Euro Rezeptgebühr."),
        ),
    ),
    "more_examples": """
Was fehlt Ihnen denn?,Arzt|Was fehlt Ihnen denn? — Ich habe Fieber.|چه مشکلی دارید؟ — تب دارم.
Was ist los?,krank|Was ist los? Du siehst müde aus.|چه شده؟ خسته به نظر می‌رسی.
Bis morgen!,Termin|Dann bis morgen! — Bis morgen, Frau Kraus!|پس تا فردا! — تا فردا خانم کراوس.
am glücklichsten,Vergleich|Wo sind die Menschen am glücklichsten?|مردم کجا شادترین‌اند؟
genauso,gleich|Die Spanier sind genauso glücklich wie die Iren.|اسپانیایی‌ها دقیقاً به‌اندازهٔ ایرلندی‌ها شادند.
wäre,Glück|Ich wäre jetzt gerne am Meer.|الان دوست داشتم کنار دریا باشم.
ledig,verheiratet|Bist du ledig oder verheiratet?|مجردی یا متأهل؟
offen sein,Kulturschock|Man sollte offen sein und die Chancen sehen.|آدم باید روشن‌فکر باشد و فرصت‌ها را ببیند.
""",
}
