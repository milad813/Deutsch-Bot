"""Lektion 6 — Urban und grün: inline DATA for the B1 aggregators.

Listening rows point at the verified Kursbuch transcripts (``B_6_7`` and
``D_3_4``); the transcript selector keeps the publisher's heading and its
zero-based occurrence.
"""

DATA = {
    "number": 6,
    "audio": (
        (
            "B_6_7", "Teil 2", 0,
            "در بخش دوم، پدربزرگ بیشتر دربارهٔ چه چیزی حرف می‌زند؟",
            ("کارهای خانه در گذشته و تفاوت آن با امروز", "قیمت بلیت هواپیما", "دستور پخت یک کیک"),
            "چرا پدربزرگ در کارهای خانه کمک می‌کرد؟",
            ("چون مادرش شاغل بود و خانه ربات نداشت", "چون می‌خواست آشپزی حرفه‌ای یاد بگیرد", "چون پدرش بیمار بود"),
        ),
        (
            "D_3_4", "Präsentation", 0,
            "ارائهٔ لوکا دربارهٔ چیست؟",
            ("زندگی در خانهٔ مشترک (WG)", "تاریخ شهر برلین", "سفر به ایتالیا"),
            "لوکا چه چیزی را مزیت مهم WG می‌داند؟",
            ("اینکه آدم تنها نمی‌ماند و با دیگران زندگی را یاد می‌گیرد", "اینکه اجاره در WG همیشه صفر است", "اینکه هر کس اتاق جدا و آشپزخانهٔ خصوصی دارد"),
        ),
    ),
    "lesson": (
        "دربارهٔ زندگی شهری و سبز حرف بزنم، گذشته را با Passiv Präteritum بگویم و با sodass نتیجه و با nämlich دلیل را بیان کنم.",
        "Grün wohnen in Leipzig",
        "Am Samstag besucht Jonas seine Freundin Mira in Leipzig. "
        "Mira wohnt seit zwei Jahren in einem alten Haus am Stadtrand. "
        "Früher wurde das Haus von einer Familie bewohnt, heute leben dort viele junge Leute. "
        "Die Wohnungen wurden 2021 renoviert, sodass alle Zimmer hell und modern sind. "
        "Im Innenhof wurden Bäume gepflanzt, sodass die Nachbarn draußen sitzen können. "
        "Mira sagt: „Ich wohne gerne hier. Die Mieten sind nämlich nicht so hoch wie im Zentrum.“ "
        "Jonas wohnt innerhalb der Stadt, direkt neben dem Bahnhof. "
        "Er findet die kurzen Wege gut, aber seine Wohnung ist klein. "
        "Mira lacht: „Dann besuch uns öfter. Bei uns gibt es mehr Platz und viel Grün.“",
        (
            "میرا و یوناس دربارهٔ چه چیزی حرف می‌زنند؟",
            "زندگی در شهر و یک محلهٔ سبز",
            "قیمت بلیت قطار",
            "برنامهٔ سفر به برلین",
        ),
        ("چرا میرا اجارهٔ محلهٔ خود را مناسب می‌داند؟ به آلمانی پاسخ بده.", "weil die Mieten niedriger sind", "weil die Wohnung im Zentrum liegt", "weil es keinen Innenhof gibt"),
        "Grüne Höfe Leipzig",
        "Projekt „Grüne Höfe“ · Leipzig\n"
        "Anmeldung für den Gemeinschaftsgarten\n"
        "Ort: Innenhof der alten Schule, Lindenstraße 12\n"
        "Öffnung: Montag bis Samstag, 9–19 Uhr\n"
        "Kosten: 5 Euro pro Monat\n"
        "Ein Platz innerhalb des Hofs: 12 Quadratmeter\n"
        "Außerhalb der Öffnungszeiten nur für Mitglieder\n"
        "Kontakt: gruenehoefe@leipzig.de",
        (
            "این اعلان چه چیزی را معرفی می‌کند؟",
            "یک باغ مشترک در حیاط داخلی",
            "یک دورهٔ زبان آلمانی",
            "یک آگهی فروش ماشین",
        ),
        ("هزینهٔ ماهانهٔ باغ چقدر است؟ به آلمانی بنویس.", "5 Euro", "fünf Euro", "5"),
        "از خانه یا محله‌ات بگو: داخل و بیرون آن چه چیزهایی هست؟ "
        "با Passiv Präteritum بگو چه چیزی تغییر کرد و با sodass نتیجه و با nämlich دلیل را بیان کن.",
        ("Wo wohnst du?", "Was gibt es innerhalb und außerhalb deines Hauses?", "Was hat sich in deiner Stadt verändert?"),
    ),
    "translation": (
        "شنبه یوناس دوستش میرا را در لایپزیگ ملاقات می‌کند. میرا دو سال است در خانهٔ قدیمیی در حومهٔ شهر زندگی می‌کند. "
        "قبلاً یک خانواده در این خانه زندگی می‌کرد، امروز بسیاری از جوانان آنجا هستند. "
        "آپارتمان‌ها در سال ۲۰۲۱ بازسازی شدند، به‌طوری‌که همهٔ اتاق‌ها روشن و مدرن‌اند. "
        "در حیاط داخلی درخت کاشتند تا همسایه‌ها بتوانند بیرون بنشینند. "
        "میرا می‌گوید: «اینجا با خوشی زندگی می‌کنم. اجاره‌ها آخه به اندازهٔ مرکز شهر بالا نیست.» "
        "یوناس داخل شهر، دقیقاً کنار ایستگاه قطار زندگی می‌کند. راه‌های کوتاه را خوب می‌داند، ولی آپارتمانش کوچک است. "
        "میرا می‌خندد: «پس بیشتر به ما سر بزن. اینجا جای بیشتر و سبزی زیادی هست.»",
        "پروژهٔ «حیاط‌های سبز» · لایپزیگ. ثبت‌نام برای باغ مشترک. "
        "مکان: حیاط داخلی مدرسهٔ قدیمی، Lindenstraße 12. "
        "باز: دوشنبه تا شنبه، ۹ تا ۱۹. هزینه: ماهی ۵ یورو. "
        "یک جای داخل حیاط: ۱۲ متر مربع. بیرون از ساعت کاری فقط برای اعضا. "
        "تماس: gruenehoefe@leipzig.de",
    ),
    "spoken_models": (
        "Ich wohne außerhalb der Stadt in einem alten Haus. Früher wurde das Haus von meinen Großeltern "
        "bewohnt, heute wohnen wir dort. 2021 wurde der Innenhof renoviert, sodass wir jetzt draußen "
        "sitzen können. Die Mieten sind hier niedriger. Ich wohne nämlich gerne am Stadtrand.",
        "Ich wohne innerhalb der Stadt, direkt am Bahnhof. Die Wege sind kurz, sodass ich viel Zeit spare. "
        "Meine Wohnung ist klein, aber gemütlich. Ich kümmere mich um den Haushalt und meine Nachbarn "
        "helfen mir. Ich halte viel von dieser Hausgemeinschaft.",
    ),
    "sounds": (
        "تفاوت r و l",
        "نمونه‌ها را بلند بخوان؛ در Regen و Reise صدای r را از پشت زبان و در legen و leise ل را با نوک زبان بساز.",
        ("Regen – legen", "reicht – leicht", "führen – fühlen", "Reise – leise", "Betrieb – beliebt"),
    ),
    "grammar_refs": (None, None, None, None),
    "workbook": (
        (91, "Passiv Präteritum", "تمرین ۱۱ و ۱۲: جمله‌های گذشته و آمار را با Passiv Präteritum بازنویسی کن."),
        (87, "sodass", "تمرین ۷a: جمله‌های دو بخشی را با sodass به هم وصل کن و جدول را در دفتر بنویس."),
        (94, "nämlich", "تمرین ۵: جمله‌ها را با nämlich کامل کن و جای فعل را در جملهٔ دوم درست بگذار."),
        (95, "innerhalb/außerhalb", "تمرین ۷c: جمله‌ها را با innerhalb یا außerhalb و شکل درست Genitiv کامل کن."),
    ),
    "scene": (
        "در حیاط داخلی",
        """
die Miete,Miete|Die Mieten innerhalb der Stadt sind hoch.|اجاره‌ها داخل شهر بالاست.
der Innenhof,Innenhof|Im Innenhof wurden Bäume gepflanzt.|در حیاط داخلی درخت کاشتند.
die Grünanlage,Grünanlage|Außerhalb des Hauses gibt es eine kleine Grünanlage.|بیرون خانه یک فضای سبز کوچک هست.
innerhalb,innerhalb|Innerhalb des Hauses gibt es einen Gemeinschaftsraum.|داخل ساختمان یک اتاق مشترک هست.
außerhalb,außerhalb|Wir wohnen außerhalb der Stadt.|ما بیرون شهر زندگی می‌کنیم.
das Hochhaus,Hochhaus|Das Hochhaus hat 40 Stockwerke.|این آسمان‌خراش ۴۰ طبقه دارد.
die Verdichtung,Verdichtung|Durch Verdichtung entstehen neue Wohnungen.|با تراکم، آپارتمان‌های تازه ساخته می‌شوند.
staubsaugen,staubsaugen|Die Wohnung wurde früher jeden Tag gestaubsaugt.|آپارتمان قبلاً هر روز جاروبرقی کشیده می‌شد.
nämlich,nämlich|Ich wohne gerne hier. Die Wege sind nämlich kurz.|اینجا با خوشی زندگی می‌کنم. چون راه‌ها کوتاه است.
sodass,sodass|Der Platz wird knapp, sodass wir neue Lösungen brauchen.|فضا کم می‌شود، به‌طوری‌که به راه‌حل تازه نیاز داریم.
die WG,WG|In einer WG teilt man sich die Miete.|در خانهٔ مشترک اجاره تقسیم می‌شود.
sich kümmern um,kümmern|Er kümmert sich um den Haushalt.|او به کارهای خانه رسیدگی می‌کند.
""",
    ),
    "recap": (
        "Mira wohnt außerhalb der Stadt in einem alten Haus. Die Wohnungen wurden 2021 renoviert "
        "und im Innenhof wurden Bäume gepflanzt, sodass die Nachbarn draußen sitzen können. "
        "Die Mieten sind niedriger. Jonas wohnt innerhalb der Stadt, nahe am Bahnhof.",
        (
            ("میرا کجا زندگی می‌کند؟", "در حومهٔ شهر/در مرکز شهر/در برلین/در هامبورگ", "در متن آمده: am Stadtrand."),
            ("هزینهٔ ماهانهٔ باغ چقدر است؟", "۵ یورو/۱۲ یورو/۱۹ یورو/۹ یورو", "در اعلان نوشته شده: Kosten: 5 Euro pro Monat."),
        ),
    ),
    "more_examples": """
die WG,WG|In einer WG lernt man, Aufgaben zu teilen.|در خانهٔ مشترک یاد می‌گیری کارها را تقسیم کنی.
der Innenhof,Innenhof|Die Kinder spielen im Innenhof.|بچه‌ها در حیاط داخلی بازی می‌کنند.
innerhalb,innerhalb|Innerhalb eines Jahres wurde das Haus renoviert.|خانه ظرف یک سال بازسازی شد.
außerhalb,außerhalb|Außerhalb der Arbeitszeit ist das Büro geschlossen.|بیرون از ساعت کاری دفتر بسته است.
nämlich,nämlich|Ich fahre mit dem Fahrrad. Die Straße ist nämlich frei.|با دوچرخه می‌روم. چون خیابان خلوت است.
sodass,sodass|Die Wohnung ist klein, sodass wir wenig Möbel brauchen.|آپارتمان کوچک است، به‌طوری‌که مبلمان کمی لازم داریم.
""",
}
