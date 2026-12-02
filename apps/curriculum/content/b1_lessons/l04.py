"""Lektion 4 — Wetter, Sport und Extreme: inline DATA for the B1 aggregators.

The two listening tracks are Kursbuch exercises with verified book
transcripts (``B_1_3`` weather report and ``C_3_4`` emergency-doctor vlog);
the transcript selector keeps the publisher's heading plus its zero-based
occurrence in the transcript.
"""

DATA = {
    "number": 4,
    "audio": (
        (
            "B_1_3", "Aufgabe 17", 0,
            "این گزارش هواشناسی دربارهٔ چه روزی است؟",
            ("فردا جمعه", "امروز شنبه", "هفتهٔ گذشته"),
            "دمای هوا در طول روز تا چند درجه می‌رسد؟",
            ("bis auf 25 Grad", "25 Grad", "bis 13 Grad"),
        ),
        (
            "C_3_4", "Aufgabe 19", 0,
            "پاتریتسیا در وبلاگش چه چیزی را نشان می‌دهد؟",
            ("روزِ کاری‌اش به‌عنوان پزشک اورژانس", "تعطیلاتش در کوه", "دستور پخت غذا"),
            "چرا زنگ ساعت دو بار به صدا درمی‌آید؟",
            ("damit sie nicht zu spät aufwacht", "weil sie früh frühstückt", "damit Martin sie weckt"),
        ),
    ),
    "lesson": (
        "دربارهٔ هدف تمرین با «um … zu» حرف بزنم، با «damit» هدفی با فاعل متفاوت بگویم، "
        "مدت را با «über» بیان کنم، جملهٔ مجهول با عامل بسازم و از اسم و فعل صفت بسازم.",
        "Training bei jedem Wetter",
        "Seit über drei Monaten bereitet sich Sara auf einen Stadtlauf vor. "
        "Am Samstagmorgen regnet es in Hamburg, und die Wege sind glatt. "
        "Trotzdem steht sie um sechs Uhr auf, um mit ihrer Laufgruppe zu trainieren. "
        "«Wir laufen heute langsam, um uns nicht zu verletzen», sagt der Trainer. "
        "Er hat den Plan geschrieben, damit alle Läufer gleichmäßig stärker werden. "
        "Die Gruppe wird von zwei Trainerinnen begleitet. "
        "Nach acht Kilometern hört der Regen auf, und der Himmel wird wolkenlos. "
        "Sara lacht: «Sonnig ist schöner, aber Regen hält uns nicht auf.» "
        "Nach dem Training gibt es Tee und Kuchen im Vereinsheim.",
        (
            "این متن دربارهٔ چیست؟",
            "تمرین سارا با گروه دویدن",
            "سفر سارا به هامبورگ",
            "خرید کفش ورزشی",
        ),
        (
            "چرا مربی برنامه را نوشته است؟",
            "damit alle Läufer gleichmäßig stärker werden",
            "damit alle gleichmäßig stärker werden",
            "damit alle Läufer stärker werden",
        ),
        "Laufgruppe Elbe e.V. · Sommerprogramm",
        "Laufgruppe Elbe e.V. · Sommerprogramm\n"
        "Treffpunkt: Vereinsheim an der Elbe, Weg 12\n"
        "Training: Dienstag und Donnerstag, 18:00–19:30 Uhr\n"
        "Samstag: 8:00–9:30 Uhr (lange Strecke)\n"
        "Kosten: 12 Euro pro Monat · Studierende 6 Euro\n"
        "Ausrüstung: gute Schuhe, Regenjacke, Wasser\n"
        "Anmeldung: info@laufgruppe-elbe.de oder im Vereinsheim\n"
        "Kontakt: 040 / 55 44 33",
        (
            "این برگه چه اطلاعاتی می‌دهد؟",
            "زمان، مکان و هزینهٔ تمرین گروه دویدن",
            "قیمت بلیت هواپیما",
            "برنامهٔ حرکت قطار",
        ),
        (
            "هزینهٔ ماهانه برای دانشجویان چند یورو است؟ به آلمانی بنویس.",
            "6 Euro",
            "sechs Euro",
            "6",
        ),
        "Ich heiße Sara und trainiere seit über drei Monaten für einen Stadtlauf. "
        "Ich stehe auch bei Regen früh auf, um mit meiner Gruppe zu laufen. "
        "Der Trainer sagt, wir sollen langsam starten, damit niemand sich verletzt. "
        "Sonnige Tage sind schöner, aber nach dem Training fühle ich mich bei jedem Wetter gut.",
        (
            "Machst du auch draußen Sport?",
            "Was machst du, wenn es regnet?",
            "Warum trainierst du jeden Tag?",
        ),
    ),
    "translation": (
        "سارا بیش از سه ماه است برای یک مسابقهٔ شهری آماده می‌شود. صبح شنبه در هامبورگ باران می‌بارد و راه‌ها لغزنده‌اند. "
        "با این حال او ساعت شش بیدار می‌شود تا با گروه دویدنش تمرین کند. مربی می‌گوید: «امروز آهسته می‌دویم تا آسیب نبینیم.» "
        "او برنامه را نوشته است تا همهٔ دوندگان به‌طور یکنواخت قوی‌تر شوند. گروه از سوی دو مربی زن همراهی می‌شود. "
        "بعد از هشت کیلومتر باران بند می‌آید و آسمان صاف می‌شود. سارا می‌خندد: «آفتابی زیباتر است، ولی باران ما را متوقف نمی‌کند.» "
        "بعد از تمرین در باشگاه چای و کیک هست.",
        "گروه دویدن البه · برنامهٔ تابستان. محل دیدار: باشگاه کنار البه، خیابان ۱۲. "
        "تمرین: سه‌شنبه و پنجشنبه، ۱۸:۰۰ تا ۱۹:۳۰. شنبه: ۸:۰۰ تا ۹:۳۰ (مسیر بلند). "
        "هزینه: ماهی ۱۲ یورو · دانشجویان ۶ یورو. تجهیزات: کفش خوب، بارانی، آب. "
        "ثبت‌نام: info@laufgruppe-elbe.de یا در باشگاه. تماس: 040 / 55 44 33",
    ),
    "spoken_models": (
        "Ich heiße Sara und trainiere seit über drei Monaten für einen Stadtlauf. Ich stehe auch bei Regen "
        "früh auf, um mit meiner Gruppe zu laufen. Der Trainer sagt, wir sollen langsam starten, damit niemand "
        "sich verletzt. Sonnige Tage sind schöner, aber nach dem Training fühle ich mich bei jedem Wetter gut.",
        "Ich möchte gern wissen, ob du auch draußen Sport machst. Man braucht gute Schuhe, um sicher zu laufen. "
        "Bei Regen ist der Weg glatt, deshalb trainiere ich dann lieber in der Halle, damit ich mich nicht verletze. "
        "Und wie ist das bei dir?",
    ),
    "sounds": (
        "پایانهٔ -ig و -ich",
        "نمونه‌ها را بلند بخوان؛ در پایان واژه، -ig و -ich هر دو تقریباً مثل «ich» تلفظ می‌شوند، نه با صدای «گ».",
        ("täglich", "sonnig", "windig", "neblig", "herrlich"),
    ),
    "grammar_refs": (None, None, None, None),
    "workbook": (
        (59, "Infinitiv mit um … zu", "تمرین B9 و B10: مصدر را با um … zu کامل کن و جمله‌های ورزشی را به هم وصل کن."),
        (62, "damit und um … zu", "تمرین C4a: جمله‌های پزشک اورژانس را با damit کامل کن و فعل را در پایان بگذار."),
        (66, "Passiv mit von + Dativ", "تمرین D7a و D8b: جمله‌های مجهول را با werden + Partizip II و عامل با von + Dativ بنویس."),
        (56, "Adjektive aus Nomen und Verben", "تمرین A10b و A11: پسوند -ig/-lich و -los را تمرین کن و اسم پایه را بنویس."),
    ),
    "scene": (
        "در باشگاه دویدن",
        """
das Wetter,Wetter|Bei jedem Wetter trainieren wir draußen.|در هر هوایی بیرون تمرین می‌کنیم.
der Regen,Regen|Der Regen macht die Wege glatt.|باران راه‌ها را لغزنده می‌کند.
es hagelt,hageln|Im April hagelt es oft plötzlich.|در آوریل اغلب ناگهان تگرگ می‌بارد.
es friert,frieren|Auf der Brücke friert es am Morgen.|صبح روی پل یخ می‌زند.
glatt,glatt|Bei Regen ist der Weg glatt.|در باران راه لغزنده است.
windig,windig|Heute ist es sehr windig.|امروز خیلی بادی است.
der Sturm,Sturm|Ein Sturm kommt aus dem Westen.|طوفانی از غرب می‌آید.
die Temperatur,Temperatur|Die Temperatur steigt bis auf 25 Grad.|دما تا ۲۵ درجه بالا می‌رود.
der Wetterbericht,Wetterbericht|Der Wetterbericht meldet Sonne.|گزارش هوا آفتاب را اعلام می‌کند.
der Extremsport,Extremsport|Extremsport ist nicht ungefährlich.|ورزش پرخطر بی‌خطر نیست.
sich verletzen,verletzen|Man sollte sich beim Training nicht verletzen.|آدم نباید هنگام تمرین آسیب ببیند.
abrutschen,abrutschen|Auf nassen Steinen kann man leicht abrutschen.|روی سنگ‌های خیس آدم راحت سُر می‌خورد.
die Kondition,Kondition|Lauftraining ist gut für die Kondition.|تمرین دویدن برای آمادگی جسمانی خوب است.
trainieren,trainieren|Wir trainieren dreimal pro Woche.|هفته‌ای سه بار تمرین می‌کنیم.
""",
    ),
    "recap": (
        "Am Samstag trainiert Sara mit ihrer Laufgruppe im Regen. Sie bereitet sich seit über drei Monaten "
        "auf einen Stadtlauf vor. Der Trainer hat den Plan geschrieben, damit alle langsam stärker werden. "
        "Die Gruppe wird von zwei Trainerinnen begleitet. Nach dem Training gibt es Tee im Vereinsheim.",
        (
            ("سارا برای چه تمرین می‌کند؟", "برای یک مسابقهٔ شهری/برای المپیک/برای شنا", "در متن آمده: Sie bereitet sich auf einen Stadtlauf vor."),
            ("چه کسی گروه را همراهی می‌کند؟", "دو مربی زن/یک پزشک/خود سارا", "Die Gruppe wird von zwei Trainerinnen begleitet."),
        ),
    ),
    "more_examples": """
die Wolke,Wolke|Ohne Wolken ist der Himmel wolkenlos.|بدون ابر آسمان صاف است.
der Nebel,Nebel|Bei Nebel ist es neblig und kühl.|با مه هوا مه‌آلود و خنک است.
die Sorge,Sorge|Ohne Sorgen ist das Leben sorgenlos.|بدون نگرانی زندگی بی‌نگرانی است.
der Beruf,Beruf|Was macht man beruflich?|شغل آدم چیست؟
der Tag,Tag|Ich trainiere täglich eine Stunde.|من روزانه یک ساعت تمرین می‌کنم.
die Kosten,Kosten|Der Eintritt ins Stadion ist kostenlos.|ورود به ورزشگاه رایگان است.
""",
}
