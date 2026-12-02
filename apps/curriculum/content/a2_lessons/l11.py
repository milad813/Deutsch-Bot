"""Lektion 11 — Welt im Wandel: authored slices for the A2 aggregators."""

DATA = {
    "number": 11,
    "audio": (
        ("START", "Starten wir! Aufgabe 3", 0,
         "این افراد در گفت‌وگوها دربارهٔ چه چیزی حرف می‌زنند؟",
         ("پول و رفتار مالی", "سفر به اتریش", "سفارش غذا در رستوران"),
         "خانم ماینرت چه کاری می‌خواهد انجام دهد؟",
         ("Geld wechseln", "wechseln", "einhundert Dollar")),
        ("9", "Aufgabe 9 · Interview", 0,
         "موضوع مصاحبهٔ رادیویی چیست؟",
         ("بانک گرامین و وام‌های کوچک", "قیمت بلیت هواپیما", "دستور پخت غذا"),
         "این بانک از چه سالی وجود دارد؟",
         ("seit 1983", "1983", "seit neunzehnhundertdreiundachtzig")),
    ),
    "workbook_tracks": {
        (11, 4): ("12", "Track 46 Lektion 11 D12", "46-d12.mp3"),
    },
    "lesson": (
        "با پرسش غیرمستقیم مؤدبانه بپرسم، صاحب وسایل را با Wem gehört ...? بگویم، پرسش بله/خیر را با ob نقل کنم و مجهول را با werden بسازم.",
        "Wem gehört das?",
        "Im Deutschkurs A2 legen Nila und Leo heute ihre Sachen auf den Tisch. "
        "Frau Weber fragt: „Wem gehört diese Geldbörse?“ Nila antwortet: „Das ist meine Geldbörse.“ "
        "Leo weiß nicht, ob das Handy ihm gehört, und fragt: „Kannst du mir sagen, wem das Handy gehört?“ "
        "Nila lacht: „Es gehört mir. Keine Sorge, heute wird alles zurückgegeben.“",
        ("در کلاس چه تمرینی انجام می‌شود؟", "شناسایی صاحب وسایل روی میز", "خرید بلیت قطار", "سفارش قهوه"),
        ("چند تا کلید روی میز است؟ به آلمانی بنویس.", "zwei", "2", "zwei Schlüssel"),
        "Fundbüro-Formular",
        "Fundbüro Berlin\n"
        "Fundsache: Geldbörse, schwarz\n"
        "Gefunden am: Montag, 12. Mai\n"
        "Fundort: Raum A2, Sprachschule\n"
        "Aufbewahrung: Schalter 3\n"
        "Empfängerin: Nila Rasti\n"
        "Abgegeben von: Sprachschule A2",
        ("این برگه چه چیزی را ثبت می‌کند؟", "یک شیء پیدا‌شده و مشخصات آن", "قیمت کتاب", "برنامهٔ قطار"),
        ("شیء پیدا‌شده در کجا نگهداری می‌شود؟", "Schalter 3", "Raum A2", "Sprachschule A2"),
        "بگو چه چیزی روی میز است، مال کیست و چه کسی آن را برمی‌گرداند.",
        ("Wem gehört diese Geldbörse?", "Das ist meine Geldbörse.", "Kannst du mir sagen, ob das Handy dir gehört?"),
    ),
    "translation": (
        "در دورهٔ آلمانی A2، نیلا و لئو امروز وسایلشان را روی میز می‌گذارند. "
        "خانم وبر می‌پرسد: «این کیف پول مال کیست؟» نیلا جواب می‌دهد: «این کیف پول من است.» "
        "لئو نمی‌داند آیا گوشی مال اوست و می‌پرسد: «می‌توانی بگویی این گوشی مال کیست؟» "
        "نیلا می‌خندد: «مال من است. نگران نباش، امروز همه چیز برگردانده می‌شود.»",
        "ادارهٔ اشیای پیدا‌شده برلین. شیء پیدا‌شده: کیف پول مشکی. تاریخ پیدا شدن: دوشنبه ۱۲ مه. محل پیدا شدن: اتاق A2، مدرسهٔ زبان. نگهداری: باجهٔ ۳. گیرنده: نیلا راستی. تحویل‌دهنده: مدرسهٔ زبان A2.",
    ),
    "spoken_models": (
        "Auf dem Tisch liegen eine Geldbörse und zwei Schlüssel. Die Geldbörse gehört mir. Die Schlüssel gehören Leo.",
        "Ich weiß nicht, ob das Handy mir gehört. Kannst du mir sagen, wem es gehört? Heute wird alles zurückgegeben.",
    ),
    "sounds": (
        "صدای ge- و پایان -t در Partizip",
        "نمونه‌ها را بلند بخوان؛ در geschrieben و gespeichert به بخش ge- در آغاز و -t یا -en در پایان دقت کن.",
        ("geschrieben", "gespeichert", "verteilt", "Die E-Mail wird geschickt."),
    ),
    "grammar_refs": (None, None, None, None),
    "workbook": (
        (126, "Geld-Verben und W-Fragen", "تمرین A3–A5: فعل‌های Geld verlieren/sparen/überweisen/wechseln را در جمله بگذار و پرسش‌های W را کامل کن."),
        (130, "Wem gehört das?", "تمرین B3–B7: برای هر شیء ضمیر Dativ و صفت ملکی درست را بنویس."),
        (134, "ob-Sätze", "تمرین C4–C6: پرسش‌های بله/خیر را با ob و فعل پایانی نقل کن."),
        (137, "Passiv mit werden", "تمرین D7–D12: جمله‌های فعال را مجهول کن و werden را با فاعل هماهنگ کن."),
    ),
    "scene": ("روز وسایل گم‌شده در کلاس", """
Wem gehört das?,Geldbörse|Wem gehört diese Geldbörse? — Das ist meine Geldbörse.|این کیف پول مال کیست؟ — مال من است.
gehören,Schlüssel|Die Schlüssel gehören mir.|کلیدها مال من هستند.
der Gegenstand,Tisch|Der Gegenstand gehört mir nicht.|این شیء مال من نیست.
die Geldbörse,meine|Das ist meine Geldbörse und das ist deine.|این کیف پول من است و آن مال تو.
sparen,Fahrrad|Ich spare seit einem Jahr für ein Fahrrad.|یک سال است برای یک دوچرخه پس‌انداز می‌کنم.
überweisen,Geld|Ich überweise das Geld morgen.|پول را فردا انتقال می‌دهم.
der Kredit,Bank|Die Bank gibt uns einen Kredit.|بانک به ما وام می‌دهد.
das Konto,gemeinsam|Wir führen ein gemeinsames Konto.|ما یک حساب مشترک داریم.
die Briefmarke,Briefumschlag|Auf den Briefumschlag kommt eine Briefmarke.|روی پاکت نامه یک تمبر می‌چسبد.
der Empfänger,Adresse|Der Empfänger steht unten rechts.|نام گیرنده پایین سمت راست نوشته می‌شود.
"""),
    "recap": (
        "Auf dem Tisch liegen eine Geldbörse und zwei Schlüssel. Nila weiß nicht, ob die Schlüssel Leo gehören. "
        "Sie fragt: „Kannst du mir sagen, wem die Schlüssel gehören?“ Leo antwortet: „Sie gehören mir.“ "
        "Am Ende wird alles zurückgegeben.",
        (
            ("نیلا چه چیزی را نمی‌داند؟", "آیا کلیدها مال لئو هستند/آیا کیف پول مال اوست/آیا کلاس تمام شده است",
             "جملهٔ ob die Schlüssel Leo gehören همین را می‌گوید."),
            ("در جملهٔ آخر چه چیزی برگردانده می‌شود؟", "همه چیز/فقط کیف پول/فقط کلیدها",
             "wird alles zurückgegeben یعنی همه چیز برگردانده می‌شود."),
        ),
    ),
    "more_examples": """
kosten,Preis|Kannst du mir sagen, was das kostet?|می‌توانی بگویی این چقدر هزینه دارد؟
die Idee,Grameen Bank|Weißt du, wer die Idee hatte?|می‌دانی چه کسی این ایده را داشت؟
teilen,Kosten|Ich weiß nicht, ob wir die Kosten teilen.|نمی‌دانم آیا هزینه‌ها را تقسیم می‌کنیم.
das Budget,eigenes|Jedes Paar braucht ein eigenes Budget.|هر زوج به بودجهٔ شخصی نیاز دارد.
die Regel,klar|Familien sollten klare Regeln haben.|خانواده‌ها باید قاعده‌های روشن داشته باشند.
sortieren,Briefe|Die Maschine sortiert die Briefe.|دستگاه نامه‌ها را مرتب می‌کند.
verteilen,Post|Die Briefe werden an alle verteilt.|نامه‌ها به همه توزیع می‌شوند.
weltweit,Nachrichten|Jeden Tag werden weltweit Milliarden Nachrichten gesendet.|هر روز میلیاردها پیام در سراسر جهان فرستاده می‌شود.
""",
}
