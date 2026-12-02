"""Grammar-hub topics for Starten wir B1, Lektion 9 — Ich bin dann mal weg! (KB S.105–116)."""

from .b1_topic_spec import topic

DRILLS = {
    "b1-l09-brauchen-zu": """
Ich brauche heute nicht ins Büro _ gehen.|zu/um/ohne/mit|امروز لازم نیست به اداره بروم.|brauchen + nicht + zu + مصدر؛ zu پیش از مصدر در پایان می‌آید.
Wir brauchen nicht lange zu _.|überlegen/überlegt/überlegte/überlege|لازم نیست طولانی فکر کنیم.|پس از zu مصدر بدون پایان صرف می‌آید: zu überlegen.
Die Kinder brauchen keine Angst _.|zu haben/haben/gehabt/hattest|بچه‌ها لازم نیست نگران باشند.|kein + اسم و سپس مصدر با zu: keine Angst zu haben.
Wir brauchen das Zelt nicht _.|aufzubauen/aufbauen/zu aufbauen/aufgebaut|لازم نیست چادر را برپا کنیم.|در فعل جداشدنی zu بین پیشوند و ریشه می‌نشیند: auf-zu-bauen.
""",
    "b1-l09-durch-zwischen": """
Die Pilger gehen _ das Dorf.|durch/zwischen/um/gegen|زائران از میان روستا می‌گذرند.|عبور از داخل روستا با durch + Akkusativ بیان می‌شود.
Wir fahren mit dem Rad _ den Park.|durch/zwischen/um/gegen|ما با دوچرخه از میان پارک می‌رویم.|durch + Akkusativ مسیر عبور را نشان می‌دهد.
Zwischen dem 2. April und _ 6. Oktober fährt der Kahn.|dem/der/den/das|قایق بین ۲ آوریل و ۶ اکتبر کار می‌کند.|در بازهٔ زمانی هر دو طرف بین با Dativ می‌آید: dem 6. Oktober.
Die Touristen stehen _ den Bäumen.|zwischen/unter/auf/über|گردشگران بین درخت‌ها ایستاده‌اند.|موقعیت ثابت بین دو چیز با zwischen + Dativ می‌آید.
""",
    "b1-l09-relativsaetze": """
Das ist der Mann, _ mir geholfen hat.|der/den/dem/das|این همان مردی است که به من کمک کرد.|ضمیر در جملهٔ موصولی فاعل است؛ مذکر Nominativ: der.
Das ist das Buch, _ ich gelesen habe.|das/der/den/dem|این همان کتابی است که خواندم.|Buch خنثی است و ضمیر مفعول مستقیم: das.
Das ist die Frau, _ ich das Auto gezeigt habe.|der/den/die/dem|این همان زنی است که ماشین را به او نشان دادم.|فعل zeigen مفعول Dativ می‌خواهد؛ مؤنث Dativ: der.
Das ist der Kollege, _ die Firma gehört.|dem/den/der/das|این همان همکاری است که شرکت مال اوست.|فعل gehören Dativ می‌خواهد؛ مذکر Dativ: dem.
""",
    "b1-l09-verb-adjektiv": """
Die _ Kinder spielen im Garten.|lachenden/lachende/lachender/lachendem|بچه‌های خندان در باغ بازی می‌کنند.|lachen + -d و سپس پایان صفت جمع با die: lachenden.
Das ist ein _ Buch.|spannendes/spannende/spannender/spannendem|این یک کتاب هیجان‌انگیز است.|با آرتیکل نامعین خنثی در Nominativ پایان -es می‌گیرد: ein spannendes Buch.
Die _ Frau kommt aus Berlin.|reisende/reisender/reisenden/reisendem|زن مسافر از برلین می‌آید.|مؤنث مفرد با die پایان -e دارد: die reisende Frau.
Wir begrüßen die _ Gäste.|reisenden/reisende/reisender/reisendem|ما به مهمان‌های مسافر خوش‌آمد می‌گوییم.|جمع با آرتیکل معین در Akkusativ پایان -en می‌گیرد: die reisenden Gäste.
""",
}

REFERENCE_TABLES = {
    "b1-l09-brauchen-zu": {
        "headers": ["فاعل", "brauchen", "نفی", "پایان جمله"],
        "rows": [
            ["ich", "brauche", "nicht", "zu kochen"],
            ["du", "brauchst", "keine Angst", "zu haben"],
            ["er/sie/es", "braucht", "nicht", "zu kommen"],
            ["wir", "brauchen", "kein Zelt", "einzupacken"],
            ["ihr", "braucht", "keine E-Mails", "zu schreiben"],
            ["sie/Sie", "brauchen", "nicht", "zu warten"],
        ],
        "note_fa": "brauchen در جایگاه دوم صرف می‌شود و zu + مصدر همیشه در پایان جمله می‌آید. با اسم از kein و با فعل یا صفت از nicht استفاده کن.",
    },
    "b1-l09-durch-zwischen": {
        "headers": ["حرف اضافه", "حالت", "معنی", "مثال"],
        "rows": [
            ["durch", "Akkusativ", "از میان", "Wir wandern durch den Wald."],
            ["durch", "Akkusativ", "از داخل شهر", "Der Bus fährt durch die Stadt."],
            ["zwischen", "Dativ (زمان)", "بین دو زمان", "zwischen dem 10. April und dem 6. Oktober"],
            ["zwischen", "Dativ (مکان ثابت)", "بین دو چیز", "Der Spreewald liegt zwischen Berlin und Dresden."],
            ["zwischen", "Akkusativ (حرکت)", "به بین دو چیز", "Wir stellen den Wagen zwischen die Bäume."],
        ],
        "note_fa": "durch همیشه Akkusativ است. zwischen برای زمان همیشه Dativ می‌گیرد؛ در مکان، حالت به سکون یا حرکت جمله بستگی دارد.",
    },
    "b1-l09-relativsaetze": {
        "headers": ["", "مذکر", "خنثی", "مؤنث", "جمع"],
        "rows": [
            ["Nominativ", "der", "das", "die", "die"],
            ["Akkusativ", "den", "das", "die", "die"],
            ["Dativ", "dem", "dem", "der", "denen"],
        ],
        "note_fa": "جنس و عدد ضمیر از اسم مرجع می‌آید، اما حالت آن از نقش ضمیر در جملهٔ موصولی تعیین می‌شود: فاعل Nominativ، مفعول مستقیم Akkusativ، مفعول غیرمستقیم Dativ.",
    },
    "b1-l09-verb-adjektiv": {
        "headers": ["فعل", "Partizip Präsens", "صفت + اسم", "اسم‌شده"],
        "rows": [
            ["reisen", "reisend", "der reisende Mann", "der Reisende / ein Reisender"],
            ["studieren", "studierend", "die studierende Frau", "die Studierende / eine Studierende"],
            ["teilnehmen", "teilnehmend", "die teilnehmenden Personen", "die Teilnehmenden"],
            ["arbeiten", "arbeitend", "der arbeitende Mann", "der Arbeitende"],
            ["warten", "wartend", "die wartenden Passagiere", "die Wartenden"],
        ],
        "note_fa": "Partizip Präsens از مصدر + d ساخته می‌شود؛ پیش از اسم مثل صفت پایان می‌گیرد و می‌تواند به اسم تبدیل شود: der Reisende، ein Reisender، die Teilnehmenden.",
    },
}

TOPICS = {
    9: (
        topic(
            "b1-l09-brauchen-zu",
            "لازم نیست — brauchen nicht / kein … zu + Infinitiv",
            "یوهانا و شوهرش می‌خواهند بخشی از راه یعقوب را با ماشین بروند. فروشندهٔ خودرو می‌گوید لازم نیست لاستیک‌ها را عوض کنند و در فروم مردم می‌نویسند که لازم نیست در هتل بخوابند و نباید نگران سر و صدا باشند. همه با brauchen و مصدرِ zu حرف می‌زنند.",
            "ساختار brauchen + nicht / kein … + zu + Infinitiv یعنی «لازم نیست». این ساختار جای müssen nicht را می‌گیرد و در B1 بسیار رایج است: Sie brauchen die Reifen nicht zu wechseln. = Sie müssen die Reifen nicht wechseln. فعل brauchen در جایگاه دوم صرف می‌شود و مصدر با zu به پایان جمله می‌رود.\n"
            "اگر اسم بعد از ساختار بیاید، آن را با kein نفی می‌کنیم: Ich brauche keine Getränke zu kaufen. / Wir brauchen kein Zelt einzupacken. اگر فعل یا صفت بدون اسم نفی شود، nicht می‌آید: Du brauchst nicht zu warten. / Sie brauchen nicht lange zu überlegen. ترکیب‌های ثابت را حفظ کن: keine Angst haben، keine E-Mails schreiben، keine Gedanken machen.\n"
            "در فعل جداشدنی، zu بین پیشوند و ریشه می‌آید و همه یک کلمه می‌شوند: einzupacken، anzurufen، aufzustehen، mitzunehmen، auszugeben. نمونه: Wir brauchen kein Zelt einzupacken. / Sie brauchen heute nicht aufzustehen. / Du brauchst keine E-Mail zu schreiben.\n"
            "brauchen … zu و müssen nicht هر دو «لازم نیست» هستند، اما brauchen … zu کمی مؤدبانه‌تر و خنثی‌تر است: Sie müssen nicht kommen. = Sie brauchen nicht zu kommen. در جملهٔ مثبت این ساختار را به کار نبر؛ brauchen + zu فقط با نفی یا با nur/kaum معنی «لازم نیست» می‌دهد.",
            """
Sie brauchen die Reifen nicht zu _.|wechseln/wechselt/gewechselt/wechselte|لازم نیست لاستیک‌ها را عوض کنید.|brauchen + nicht + zu + مصدر؛ فعل اصلی در پایان جمله صرف نمی‌شود.
Wir brauchen keine Getränke _.|einzukaufen/einkaufen/zu einkaufen/eingekauft|لازم نیست نوشیدنی بخریم.|در فعل جداشدنی zu بین پیشوند و ریشه می‌نشیند: ein-zu-kaufen.
Du brauchst heute nicht _ kochen.|zu/um/ohne/mit|امروز لازم نیست آشپزی کنی.|نفی با nicht می‌آید و مصدر با zu در پایان جمله قرار می‌گیرد.
Er braucht die Kunden nicht _ rufen.|anzurufen/anrufen/zu anrufen/angerufen|او لازم نیست به مشتری‌ها زنگ بزند.|anrufen جداشدنی است؛ zu در وسط فعل می‌آید: an-zu-rufen.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(9, 1),
        ),
        topic(
            "b1-l09-durch-zwischen",
            "از میان و بین — durch و zwischen",
            "در راه یعقوب، مسافران از میان منطقه‌های ناشناخته و جنگل می‌گذرند. در مقالهٔ اشپریوالد هم قایق پست بین دوم آوریل و ششم اکتبر کار می‌کند و گردشگران از میان کانال‌ها قایق‌سواری می‌کنند. اینجا دو حرف اضافهٔ مهم درس را می‌بینیم.",
            "durch یک حرف اضافهٔ مکانی است و همیشه با Akkusativ می‌آید: durch den Wald، durch die Stadt، durch das Haus. این حرف اضافه عبور از داخل چیزی را نشان می‌دهد و بیشتر با فعل‌های حرکت می‌آید: Wir wandern durch den Wald. / Der Bus fährt durch die Stadt.\n"
            "durch را با um و gegen اشتباه نگیر. durch یعنی عبور از میان چیزی: durch den Park gehen. um یعنی دور چیزی چرخیدن: um den See fahren. gegen یعنی برخورد با چیزی: gegen den Baum fahren. پس مسیر از میان جنگل می‌شود durch den Wald، نه um den Wald.\n"
            "zwischen هم مکانی و هم زمانی است. برای بازهٔ زمانی بین دو نقطه از zwischen + Dativ استفاده می‌کنیم: zwischen dem 10. April und dem 6. Oktober، zwischen dem 1. März und dem 15. Juni. اگر تاریخ بدون آرتیکل بیاید، اغلب zwischen + تاریخ بدون آرتیکل می‌ماند: zwischen März und Juni. در نوشتار B1 شکل کامل را بنویس.\n"
            "در معنای مکانی، اگر شیء بین دو چیز ثابت باشد Dativ می‌آید: Der Spreewald liegt zwischen Berlin und Dresden. / Zwischen den Bäumen ist es ruhig. اگر حرکت از یک طرف به طرف دیگر باشد Akkusativ می‌آید: Wir stellen den Wagen zwischen die Bäume. / Sie setzt sich zwischen uns. برای زمان همیشه Dativ لازم است.",
            """
Die Wanderer gehen _ den Wald.|durch/zwischen/um/gegen|پیاده‌روها از میان جنگل می‌گذرند.|عبور از داخل جنگل با durch + Akkusativ ساخته می‌شود.
Der Bus fährt _ die Altstadt.|durch/zwischen/um/gegen|اتوبوس از داخل شهر قدیمی می‌رود.|durch همیشه Akkusativ می‌گیرد: durch die Altstadt.
Der Postkahn fährt _ dem 1. Mai und dem 30. September.|zwischen/durch/um/gegen|قایق پست بین ۱ مه و ۳۰ سپتامبر کار می‌کند.|بازهٔ زمانی بین دو تاریخ با zwischen + Dativ می‌آید.
Das Dorf liegt _ zwei Seen.|zwischen/durch/um/gegen|روستا بین دو دریاچه قرار دارد.|موقعیت ثابت بین دو چیز با zwischen + Dativ بیان می‌شود.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(9, 2),
        ),
        topic(
            "b1-l09-relativsaetze",
            "جملهٔ موصولی — Relativsätze und Relativpronomen",
            "یوهانا در تماس با خدمات امداد خودرو توضیح می‌دهد چه اتفاقی افتاده است. در گزارش تصادف هم جمله‌های موصولی می‌گویند کدام ماشین، کدام شخص و کدام سند منظور است. جملهٔ موصولی اطلاعات بیشتری دربارهٔ یک اسم می‌دهد.",
            "جملهٔ موصولی اسمی را در جملهٔ اصلی توصیف می‌کند. ضمیر موصولی جنس و عددِ اسمِ مرجع (Bezugswort) را از جملهٔ اصلی می‌گیرد، اما حالتش را از نقشش در جملهٔ موصولی: Nominativ برای فاعل، Akkusativ برای مفعول مستقیم و Dativ برای مفعول غیرمستقیم. فعل صرف‌شده در جملهٔ موصولی به پایان می‌رود: der Mann, der beim Pannendienst arbeitet.\n"
            "اگر ضمیر موصولی در جملهٔ موصولی فاعل باشد، Nominativ می‌آید: der (مذکر)، das (خنثی)، die (مؤنث)، die (جمع). نمونه: Das ist der Mann, der den Wagen fährt. / Das ist das Auto, das einen Schaden hat. / Das ist die Frau, die anruft. / Das sind die Mechaniker, die kommen.\n"
            "اگر ضمیر مفعول مستقیم باشد، Akkusativ می‌آید: den (مذکر)، das (خنثی)، die (مؤنث)، die (جمع). نمونه: Das ist der Wagen, den ich gekauft habe. / Das ist das Buch, das ich gelesen habe. / Das ist die Bürgermeisterin, die ich interviewt habe. فقط مذکر تغییر می‌کند: der → den.\n"
            "اگر فعل جملهٔ موصولی Dativ بخواهد (helfen، gefallen، gehören، zustimmen، widersprechen، danken، vertrauen)، ضمیر Dativ می‌آید: dem (مذکر)، dem (خنثی)، der (مؤنث)، denen (جمع). نمونه: Das ist der Nachbar, dem ich helfe. / Das ist das Mädchen, dem das Fahrrad gehört. / Das sind die Leute, denen die Politik nicht gefällt.",
            """
Das ist der Techniker, _ den Schaden repariert.|der/den/dem/das|این همان تکنسینی است که خرابی را تعمیر می‌کند.|ضمیر در جملهٔ موصولی فاعل است؛ مذکر Nominativ: der.
Das ist das Formular, _ ich unterschrieben habe.|das/der/den/dem|این همان فرمی است که امضا کردم.|Formular خنثی است و ضمیر مفعول مستقیم: das.
Das ist die Kollegin, _ ich die Werkstatt gezeigt habe.|der/den/die/dem|این همان همکار زنی است که کارگاه را به او نشان دادم.|فعل zeigen مفعول Dativ می‌خواهد؛ مؤنث Dativ: der.
Das sind die Mechaniker, _ ich vertraue.|denen/den/die/der|این‌ها همان مکانیک‌هایی هستند که به آن‌ها اعتماد می‌کنم.|فعل vertrauen Dativ می‌خواهد؛ جمع Dativ: denen.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(9, 3),
        ),
        topic(
            "b1-l09-verb-adjektiv",
            "فعل به صفت — Verb → Adjektiv (Partizip Präsens)",
            "در دفتر مهمان اشپریوالد، صاحب‌نظران از «مسافران»، «دانشجویان» و «شرکت‌کنندگان» حرف می‌زنند. این اسم‌ها در اصل صفت ساخته‌شده از فعل هستند و مثل صفت پایان می‌گیرند: der Reisende، die Studierende، die Teilnehmenden.",
            "با Partizip Präsens (مصدر + d) می‌توان از فعل صفت ساخت: reisen → reisend، studieren → studierend، teilnehmen → teilnehmend، arbeiten → arbeitend، lachen → lachend. این شکل عمل جاری یا ویژگی فعال را نشان می‌دهد: ein lachendes Kind = کودکی که می‌خندد.\n"
            "Partizip Präsens مثل هر صفتی پیش از اسم پایان می‌گیرد: der reisende Mann، die studierende Frau، das lachende Kind، die wartenden Leute. با آرتیکل معین: der Reisende، die Studierende. با آرتیکل نامعین: ein Reisender، eine Studierende.\n"
            "Partizip Präsens می‌تواند خودش اسم شود و به شخص یا گروهی اشاره کند: der Reisende = مرد مسافر، die Reisende = زن مسافر، die Reisenden = مسافران، ein Reisender = یک مسافر، eine Studierende = یک دانشجوی دختر. این اسم‌ها مثل صفت صرف می‌شوند، نه مثل اسم‌های عادی.\n"
            "پایان‌ها در جمله: Nominativ der Reisende، ein Reisender، die Studierende، die Teilnehmenden. Akkusativ den Reisenden، einen Reisenden، die Studierende، die Teilnehmenden. Dativ dem Reisenden، einer Reisenden، den Teilnehmenden. در جمع بدون آرتیکل پایان -e است: Reisende، Studierende. با آرتیکل معین جمع: die Reisenden.",
            """
Der _ wartet auf Gleis 3.|Reisende/Reisender/Reisenden/Reisendem|مسافر در سکوی ۳ منتظر است.|reisen + -d و سپس پایان صفت مذکر Nominativ با آرتیکل معین: der Reisende.
Ein _ ohne Gepäck reist schnell.|Reisender/Reisende/Reisenden/Reisendem|مسافری بدون چمدان سریع سفر می‌کند.|مذکر با آرتیکل نامعین در Nominativ پایان -er می‌گیرد: ein Reisender.
Die _ lernt jeden Tag in der Bibliothek.|Studierende/Studierender/Studierenden/Studierendem|دانشجوی دختر هر روز در کتابخانه درس می‌خواند.|مؤنث مفرد با die پایان -e دارد: die Studierende.
Die _ haben viele Fragen zum Kurs.|Teilnehmenden/Teilnehmende/Teilnehmender/Teilnehmendem|شرکت‌کنندگان سؤال‌های زیادی دربارهٔ دوره دارند.|جمع با آرتیکل معین پایان -en می‌گیرد: die Teilnehmenden.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(9, 4),
        ),
    ),
}
