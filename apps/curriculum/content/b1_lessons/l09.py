"""Lektion 9 — Ich bin dann mal weg!: inline DATA for the B1 aggregators.

The two listening tracks are the Kursbuch exercises with verified book
transcripts (``B_2_3`` and ``B_5_6``); the transcript selector keeps the
publisher's heading plus its zero-based occurrence in the transcript.
"""

DATA = {
    "number": 9,
    "audio": (
        (
            "B_2_3", "Aufgabe 2 und 3", 0,
            "یوهانا در فروشگاه خودرو دربارهٔ چه چیزی صحبت می‌کند؟",
            ("خرید یک ماشین برای سفر", "خرید بلیت قطار", "رزرو هتل"),
            "فروشنده کدام امکانات ماشین را توضیح می‌دهد؟",
            ("صندلی و آینه‌های قابل تنظیم", "آشپزخانه و تخت", "استخر و سونا"),
        ),
        (
            "B_5_6", "Aufgabe 5 und 6", 0,
            "یوهانا چرا با امداد خودرو تماس می‌گیرد؟",
            ("چون ماشینش خراب شده است", "چون بلیت قطار می‌خواهد", "چون هتل رزرو کرده است"),
            "علت احتمالی خرابی ماشین چیست؟",
            ("موتور روغن می‌ریزد", "لاستیک پنچر است", "باتری خالی است"),
        ),
    ),
    "lesson": (
        "دربارهٔ یک سفر با ماشین حرف بزنم، بگویم چه چیزی لازم نیست انجام دهم، "
        "مسیر را با «durch» و زمان را با «zwischen» بگویم و آدم‌ها و چیزها را با جملهٔ موصولی توصیف کنم.",
        "Die Panne auf dem Weg nach Frankreich",
        "Johanna Jung und ihr Mann möchten einen Teil des Jakobswegs mit dem Auto fahren. "
        "Zuerst gehen sie zu einem Autohändler. Der Verkäufer zeigt ihnen einen grauen Wagen: "
        "«Er ist ideal für die Stadt und für längere Strecken», sagt er. "
        "Johanna fragt nach einem Elektroauto, aber für die Fahrt durch Frankreich ist das vielleicht nicht günstig. "
        "Der Verkäufer zeigt ihr den Fahrersitz, der sich automatisch auf ihre Größe einstellt, "
        "und die Spiegel, die man programmieren kann. «Die Reifen sind Ganzjahresreifen», sagt er, "
        "«Sie brauchen sie nicht zu wechseln.» Johanna denkt darüber nach. "
        "Zwei Wochen später sind Johanna und ihr Mann auf der Autobahn A8 Richtung Karlsruhe. "
        "Plötzlich macht das Auto komische Geräusche. Es brummt und dröhnt. "
        "Sie haben Angst und fahren an der Ausfahrt Heimsheim von der Autobahn ab. "
        "Unter dem Auto sehen sie viel Öl: Der Motor verliert Öl. "
        "Johanna ruft den ADAC Pannendienst an. Der Techniker, der sich das Auto anschaut, "
        "ist schon auf dem Weg und wird in den nächsten 90 Minuten bei ihnen sein. "
        "«Wir brauchen zum Glück keine Angst zu haben», sagt Johanna. «Wir warten hier und fahren später weiter.»",
        (
            "یوهانا و شوهرش چه برنامه‌ای دارند؟",
            "بخشی از راه یعقوب را با ماشین بروند",
            "با قطار به هامبورگ بروند",
            "در هتل بمانند",
        ),
        ("ماشین چه مشکلی پیدا می‌کند؟ به آلمانی بنویس.", "Der Motor verliert Öl", "Der Motor ist kaputt", "Öl"),
        "ADAC Pannenhilfe-App",
        "ADAC Pannendienst · Schadensmeldung\n"
        "Kundennummer: 54768930\n"
        "Name: Johanna Jung\n"
        "Ort: A8, Ausfahrt Heimsheim\n"
        "Fahrzeug: grauer Mercedes\n"
        "Kennzeichen: M BJ 2505\n"
        "Problem: Motor verliert Öl, komische Geräusche\n"
        "Techniker: unterwegs, Ankunft in ca. 90 Minuten\n"
        "Hinweis: Bitte bleiben Sie beim Fahrzeug und halten Sie Ihr Handy bereit.",
        (
            "این برگه چه اطلاعاتی می‌دهد؟",
            "اطلاعات یک گزارش خرابی برای امداد خودرو",
            "قیمت بلیت قطار",
            "برنامهٔ پرواز",
        ),
        ("تکنسین چه زمانی می‌رسد؟ به آلمانی بنویس.", "in 90 Minuten", "90 Minuten", "in etwa 90 Minuten"),
        "دربارهٔ سفر خودت صحبت کن: بگو کجا می‌روی، از کدام مسیر می‌گذری و چه چیزی لازم نیست همراه ببری. "
        "بعد یک مشکل کوچک در سفر را توضیح بده و بگو چه کسی کمک می‌کند. "
        "از «brauchen … zu»، «durch»، «zwischen» و یک جملهٔ موصولی استفاده کن.",
        ("Wohin fährst du?", "Was brauchst du nicht mitzunehmen?", "Wer hilft dir, wenn du eine Panne hast?"),
    ),
    "translation": (
        "یوهانا یونگ و شوهرش می‌خواهند بخشی از راه یعقوب را با ماشین بروند. اول به یک فروشندهٔ خودرو می‌روند. "
        "فروشنده یک ماشین خاکستری نشانشان می‌دهد: «برای شهر و مسیرهای طولانی عالی است.» "
        "یوهانا دربارهٔ ماشین برقی می‌پرسد، اما برای سفر از میان فرانسه شاید ارزان نباشد. "
        "فروشنده صندلی راننده را نشان می‌دهد که خودکار با قد او تنظیم می‌شود و آینه‌هایی که می‌توان برنامه‌ریزی کرد. "
        "می‌گوید: «لاستیک‌ها چهارفصله هستند؛ لازم نیست عوضشان کنید.» یوهانا دربارهٔ آن فکر می‌کند. "
        "دو هفته بعد، یوهانا و شوهرش در آزادراه A8 به سمت کارلسروهه هستند. ناگهان ماشین صدای عجیبی می‌دهد. "
        "خرخر و غرش می‌کند. می‌ترسند و در خروجی هایمزهایم از آزادراه بیرون می‌روند. "
        "زیر ماشین روغن زیادی می‌بینند: موتور روغن می‌ریزد. یوهانا با امداد خودروی ADAC تماس می‌گیرد. "
        "تکنسینی که ماشین را بررسی می‌کند در راه است و در ۹۰ دقیقهٔ آینده پیش آن‌ها خواهد بود. "
        "یوهانا می‌گوید: «خوشبختانه لازم نیست نگران باشیم. اینجا منتظر می‌مانیم و بعداً ادامه می‌دهیم.»",
        "امداد خودروی ADAC · گزارش خرابی. شمارهٔ مشتری: ۵۴۷۶۸۹۳۰. نام: یوهانا یونگ. مکان: آزادراه A8، خروجی هایمزهایم. "
        "خودرو: مرسدس خاکستری. پلاک: M BJ 2505. مشکل: موتور روغن می‌ریزد، صدای عجیب. "
        "تکنسین: در راه، رسیدن حدود ۹۰ دقیقهٔ دیگر. نکته: لطفاً کنار خودرو بمانید و گوشی‌تان را آماده نگه دارید.",
    ),
    "spoken_models": (
        "Mein Mann und ich möchten den Jakobsweg mit dem Auto fahren. Wir brauchen kein Zelt einzupacken "
        "und müssen nicht in Hotels übernachten. Wir fahren durch Frankreich und wandern zwischen dem 10. Mai "
        "und dem 20. Juni. Unterwegs hatten wir eine Panne: Der Motor, der plötzlich komische Geräusche machte, "
        "verliert Öl. Wir brauchen keine Angst zu haben, denn der Techniker ist schon auf dem Weg.",
        "Ich reise gern durch unbekannte Regionen. Zwischen März und Juni ist es dort am schönsten. "
        "Die Menschen, denen ich begegne, sind meistens freundlich, und die Orte, die ich besuche, "
        "bleiben lange in meiner Erinnerung. Ein Reisender braucht nicht viel Gepäck – nur Zeit und Neugier.",
    ),
    "sounds": (
        "مکث و تکیه در جملهٔ موصولی",
        "جمله را بلند بخوان؛ قبل از ضمیر موصولی مکث کوتاه کن، روی اسم مرجع تکیه بگذار و فعل را در پایان جملهٔ موصولی نگه دار.",
        ("der Mann, der hier arbeitet", "das Auto, das einen Schaden hat", "die Frau, die das Auto gefahren hat", "die Leute, denen die Politik nicht gefällt"),
    ),
    "grammar_refs": (None, None, None, None),
    "workbook": (
        (136, "brauchen + Infinitiv mit zu", "تمرین 6a و 7b: جمله‌ها را با «brauchen nicht / kein … zu + Infinitiv» کامل کن، مثل «Wir brauchen kein Zelt einzupacken»."),
        (135, "durch + Akkusativ", "تمرین 3c و 4d: جای خالی را با «durch» و حالت درست پر کن، مثل «durch die Stadt» و «durch den Nationalpark»."),
        (139, "Relativsätze im Nominativ", "تمرین 6: جمله‌ها را با ضمیر موصولی Nominativ وصل کن، مثل «der Mann, der beim Pannendienst arbeitet»."),
        (146, "Partizip Präsens als Nomen", "تمرین 8a و 8b: فعل‌ها را به Partizip Präsens تبدیل کن و پایان صفت را در اسم‌ها کامل کن، مثل «der Reisende, ein Reisender»."),
    ),
    "scene": (
        "در راه و در تعمیرگاه",
        """
die Reise,Reise|Wir machen eine Reise durch Frankreich.|ما سفری از میان فرانسه می‌کنیم.
unterwegs,unterwegs|Auf dem Jakobsweg sind viele Pilger unterwegs.|در راه یعقوب زائران زیادی در سفرند.
die Panne,Panne|Unser Auto hatte auf der Autobahn eine Panne.|ماشین ما در آزادراه خراب شد.
der Pannendienst,Pannendienst|Der Pannendienst schickt einen Techniker.|امداد خودرو یک تکنسین می‌فرستد.
der Motor,Motor|Der Motor verliert Öl und macht komische Geräusche.|موتور روغن می‌ریزد و صدای عجیبی می‌دهد.
die Bremse,Bremse|Die Bremsen funktionieren zum Glück noch.|خوشبختانه ترمزها هنوز کار می‌کنند.
der Reifen,Reifen|Die Reifen sind Ganzjahresreifen.|لاستیک‌ها چهارفصله هستند.
die Batterie,Batterie|Die Batterie ist leer.|باتری خالی است.
das Kennzeichen,Kennzeichen|Das Kennzeichen ist M BJ 2505.|پلاک M BJ 2505 است.
der Schaden,Schaden|Der Schaden ist nicht groß.|خرابی زیاد نیست.
die Ursache,Ursache|Was ist die Ursache für die Panne?|علت خرابی چیست؟
der Techniker,Techniker|Der Techniker ist schon auf dem Weg.|تکنسین در راه است.
die Werkstatt,Werkstatt|Wir bringen das Auto in die Werkstatt.|ما ماشین را به تعمیرگاه می‌بریم.
""",
    ),
    "recap": (
        "Johanna und ihr Mann möchten den Jakobsweg mit dem Auto fahren. "
        "Unterwegs auf der A8 verliert der Motor Öl, und Johanna ruft den ADAC an. "
        "Der Techniker ist schon auf dem Weg und kommt in etwa 90 Minuten. "
        "Sie brauchen keine Angst zu haben und warten beim Auto.",
        (
            ("ماشین چه مشکلی دارد؟", "موتور روغن می‌ریزد/لاستیک پنچر است/باتری خالی است", "در متن آمده: Der Motor verliert Öl."),
            ("تکنسین چه زمانی می‌رسد؟", "۹۰ دقیقهٔ دیگر/فردا/یک هفتهٔ دیگر", "در متن آمده: in den nächsten 90 Minuten."),
        ),
    ),
    "more_examples": """
die Strecke,Strecke|Wir fahren die Strecke durch die Berge.|ما مسیر را از میان کوه‌ها می‌رویم.
das Ziel,Ziel|Santiago de Compostela ist das Ziel der Pilger.|سانتیاگو ده کامپوستلا هدف زائران است.
der Pilger,Pilger|Viele Pilger wandern seit über 1.000 Jahren zum Jakobsweg.|زائران زیادی بیش از ۱۰۰۰ سال است به راه یعقوب می‌روند.
die Jugendherberge,Jugendherberge|Wir übernachten in einer Jugendherberge.|ما در خوابگاه جوانان می‌خوابیم.
zwischen,zwischen|Zwischen dem 1. Mai und dem 30. Juni ist die Strecke voll.|بین ۱ مه و ۳۰ ژوئن مسیر پر است.
durch,durch|Die Pilger gehen durch den Wald und über die Wiesen.|زائران از میان جنگل و روی چمنزارها می‌روند.
""",
}
