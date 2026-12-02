"""Lektion 12 — Beste Freunde: inline DATA for the B1 aggregators.

The two listening tracks are the Kursbuch exercises with verified book
transcripts (``B_2_3`` and ``C_7``); the transcript selector keeps the
publisher's heading plus its zero-based occurrence in the transcript.
"""

DATA = {
    "number": 12,
    "audio": (
        (
            "B_2_3", "Aufgabe 16", 0,
            "این گفت‌وگو دربارهٔ چیست؟",
            ("نظام مدرسهٔ آلمان", "قیمت بلیت قطار", "برنامهٔ سفر به فرانسه"),
            "طبق متن، تصمیم دربارهٔ نوع مدرسه در پایان کدام دوره گرفته می‌شود؟",
            ("am Ende der Grundschule", "nach der Grundschule", "Grundschule"),
        ),
        (
            "C_7", "Aufgabe 20", 0,
            "این بخش از برنامه دربارهٔ چیست؟",
            ("معرفی یک استارت‌اپ به سرمایه‌گذاران", "نظام مدرسهٔ آلمان", "برنامهٔ یک مهمانی"),
            "شرکت Elektro-Esel چه محصولی معرفی می‌کند؟",
            ("ein Elektrofahrrad", "Elektrofahrrad", "ein Elektro-Fahrrad"),
        ),
    ),
    "lesson": (
        "با jed- دربارهٔ کارهای منظم بگویم، با derselbe/dieselbe/dasselbe اشتراک‌ها را بیان کنم، "
        "با haben/sein + zu + مصدر باید و نباید را بگویم و با wo/was و da/falls جمله‌های وابسته بسازم.",
        "Ein Wiedersehen mit Folgen",
        "Beim Umzug findet David eine Kiste mit alten Fotos. "
        "Jeden Abend sitzt er davor und erinnert sich an die Studienzeit. "
        "Damals wohnten er und Jonas in derselben WG, sie fuhren jeden Tag mit demselben Bus zur Universität "
        "und hatten dieselben Freunde. Nach dem Studium verloren sie sich aus den Augen. "
        "David schreibt Jonas eine E-Mail, da er den Kontakt wieder aufnehmen möchte. "
        "Eine Woche später treffen sich die beiden in ihrem alten Lieblingscafé. Auch Julian kommt mit. "
        "Sie sprechen über ihre Laufbahnen: Jonas ist Lehrer an einer Berufsschule, Julian arbeitet bei einem Verlag. "
        "Am Ende haben sie eine Idee: Sie wollen ein Treffen mit allen alten Freunden organisieren. "
        "Die Party soll in einer Werkstatt stattfinden, wo es viel Platz gibt. "
        "Jeden Gast bitten sie, etwas zu essen mitzubringen. "
        "Falls jemand etwas kaputt macht, wollen sie die Geräte vorher abdecken. "
        "David sagt: „Das ist etwas, was wir schon lange machen wollten.“",
        (
            "این متن دربارهٔ چیست؟",
            "دیدار دوبارهٔ دوستان قدیمی و برنامهٔ مهمانی",
            "قیمت بلیت قطار",
            "سفر به فرانسه",
        ),
        ("دیوید چرا به یوناس ایمیل می‌زند؟ به آلمانی بنویس.", "um den Kontakt wieder aufzunehmen", "den Kontakt aufnehmen", "Kontakt"),
        "Einladung zum Klassentreffen",
        "Liebe Freunde,\n"
        "wir haben uns lange nicht gesehen, da jeder von uns viel zu tun hatte. "
        "Deshalb laden wir euch zu einem Klassentreffen ein.\n"
        "Wann: Samstag, 14. Juni, ab 18 Uhr\n"
        "Wo: in der alten Werkstatt, wo wir früher Fahrräder repariert haben\n"
        "Was: jeder bringt etwas zu essen mit; Getränke übernehmen wir.\n"
        "Falls jemand keine Zeit hat, schreibt uns bitte bis zum 10. Juni Bescheid.\n"
        "Jeden Gast bitten wir um ein altes Foto aus der Schulzeit.\n"
        "Wir freuen uns auf euch!\n"
        "David, Jonas und Julian",
        (
            "این متن دربارهٔ چیست؟",
            "دعوت‌نامه به یک دورهمی مدرسه",
            "فروش دوچرخه",
            "قیمت بلیت قطار",
        ),
        ("تا چه زمانی باید برای نبودن وقت اطلاع داد؟ به آلمانی بنویس.", "bis zum 10. Juni", "10. Juni", "zehnter Juni"),
        "Ich heiße David und habe neulich beim Umzug eine Kiste mit alten Fotos gefunden. "
        "Jeden Tag habe ich ein Foto angeschaut und an unsere Studienzeit gedacht. "
        "Wir haben in derselben WG gewohnt und sind mit demselben Bus zur Uni gefahren. "
        "Da ich den Kontakt wieder aufnehmen wollte, habe ich Jonas geschrieben. "
        "Jetzt planen wir ein Klassentreffen in einer Werkstatt, wo wir früher gearbeitet haben. "
        "Ich freue mich auf alles, was wir an diesem Abend erleben werden.",
        (
            "Wann hast du das letzte Mal einen alten Freund getroffen?",
            "Was vermisst du aus deiner Schulzeit?",
            "Welche Party würdest du gern organisieren?",
        ),
    ),
    "translation": (
        "دیوید هنگام اسباب‌کشی جعبه‌ای با عکس‌های قدیمی پیدا می‌کند. هر شب جلوی آن می‌نشیند و دوران دانشگاه را به یاد می‌آورد. "
        "آن زمان او و یوناس در همان خانهٔ مشترک زندگی می‌کردند، هر روز با همان اتوبوس به دانشگاه می‌رفتند و همان دوستان را داشتند. "
        "بعد از دانشگاه از دیده‌ها خارج شدند. دیوید برای یوناس ایمیل می‌نویسد، چون می‌خواهد دوباره ارتباط بگیرد. "
        "یک هفته بعد آن دو در کافهٔ محبوب قدیمی‌شان همدیگر را می‌بینند. یولیان هم می‌آید. "
        "دربارهٔ مسیرهای شغلی‌شان حرف می‌زنند: یوناس معلم یک هنرستان است، یولیان در یک انتشاراتی کار می‌کند. "
        "در پایان ایده‌ای دارند: می‌خواهند با همهٔ دوستان قدیمی دورهمی برگزار کنند. "
        "مهمانی قرار است در کارگاهی برگزار شود که فضای زیادی دارد. "
        "از هر مهمان می‌خواهند چیزی برای خوردن بیاورد. اگر کسی چیزی را خراب کند، می‌خواهند از قبل دستگاه‌ها را بپوشانند. "
        "دیوید می‌گوید: «این همان چیزی است که مدت‌ها می‌خواستیم انجام دهیم.»",
        "دعوت به دورهمی مدرسه — دوستان عزیز، ما مدت‌ها همدیگر را ندیده‌ایم، چون هر کدام مشغول کارهایی بودیم. "
        "برای همین شما را به یک دورهمی مدرسه دعوت می‌کنیم. زمان: شنبه، ۱۴ ژوئن، از ساعت ۱۸. "
        "مکان: در کارگاه قدیمی که قبلاً دوچرخه تعمیر می‌کردیم. برنامه: هر کس چیزی برای خوردن می‌آورد؛ نوشیدنی‌ها با ما. "
        "اگر کسی وقت ندارد، لطفاً تا ۱۰ ژوئن به ما اطلاع دهد. از هر مهمان یک عکس قدیمی از دوران مدرسه می‌خواهیم. "
        "منتظر شما هستیم! دیوید، یوناس و یولیان",
    ),
    "spoken_models": (
        "Ich heiße David und habe beim Umzug eine Kiste mit alten Fotos gefunden. Jeden Abend habe ich "
        "daran gedacht, wie wir damals in derselben WG gewohnt haben. Da ich den Kontakt wieder aufnehmen "
        "wollte, habe ich Jonas geschrieben. Jetzt planen wir ein Treffen mit allen alten Freunden.",
        "Ich freue mich auf die Party, da wir uns lange nicht gesehen haben. Jeder Gast bringt etwas zu essen "
        "mit. Falls jemand kein Fleisch isst, gibt es auch Salat. Die Werkstatt ist ein Ort, wo man frei "
        "reden und lachen kann.",
    ),
    "sounds": (
        "f، p و pf در واژه‌های درس",
        "نمونه‌ها را بلند بخوان؛ f را نرم و پیوسته، p را با انفجار و pf را با هر دو صدا ادا کن.",
        ("das Pfund", "das Portal", "die Frist", "der April", "der Hafen", "schimpfen"),
    ),
    "grammar_refs": (None, None, None, None),
    "workbook": (
        (183, "Regelmäßig: jed- im Akkusativ", "تمرین D a: در متن انجمن گزینهٔ درست jed- را انتخاب کن؛ به جنس اسم زمان دقت کن."),
        (184, "derselbe, dieselbe, dasselbe", "تمرین 8 و 9: جمله‌ها را با فرم درست derselb-/dieselb-/dasselb- در Nominativ، Akkusativ و Dativ کامل کن."),
        (187, "haben/sein + zu + Infinitiv", "تمرین 10 و 11: جمله‌ها را با zu + مصدر کامل کن و قوانین را با müssen بازنویسی کن."),
        (191, "Relativsätze mit wo und was", "تمرین 6: جمله‌ها را با wo به هم وصل کن و در متن انجمن wo یا was بگذار."),
    ),
    "scene": (
        "در دورهمی دوستان قدیمی",
        """
die Erinnerung,Erinnerung|Jeden Abend denke ich an die schöne Zeit in unserer WG.|هر شب به دوران قشنگ خانهٔ مشترک‌مان فکر می‌کنم.
der Umzug,Umzug|Beim Umzug hat David eine Kiste mit alten Fotos gefunden.|دیوید هنگام اسباب‌کشی جعبه‌ای با عکس‌های قدیمی پیدا کرد.
die Klassenfahrt,Klassenfahrt|Unsere Klassenfahrt nach Berlin war unvergesslich.|اردوی مدرسه‌مان به برلین فراموش‌نشدنی بود.
der Schulabschluss,Schulabschluss|Mit 16 hatte sie schon einen Schulabschluss.|او در ۱۶ سالگی مدرک مدرسه را داشت.
die Laufbahn,Laufbahn|Jonas hat eine ungewöhnliche Laufbahn.|یوناس مسیر شغلی غیرعادی دارد.
das Studium,Studium|Wir haben dasselbe Studium angefangen.|ما همان رشته را شروع کردیم.
der Studienfreund,Studienfreund|Jeden Monat treffe ich meine alten Studienfreunde.|هر ماه دوستان قدیمی دانشگاه را می‌بینم.
die Einladung,Einladung|Julian übernimmt die Einladung für die Party.|یولیان دعوت‌نامهٔ مهمانی را به عهده می‌گیرد.
die Werkstatt,Werkstatt|Die Party findet in einer Werkstatt statt, wo viel Platz ist.|مهمانی در کارگاهی برگزار می‌شود که فضای زیادی دارد.
der Gründer,Gründer|Die drei Gründer haben die Firma im November gegründet.|سه بنیان‌گذار شرکت را در نوامبر تأسیس کردند.
die Besonderheit,Besonderheit|Das ist die Besonderheit unseres Produkts.|این ویژگی خاص محصول ماست.
regelmäßig,regelmäßig|Ich trinke jeden Morgen regelmäßig Tee.|من هر صبح مرتب چای می‌نوشم.
derselbe,derselbe|Wir sind jeden Tag mit demselben Bus gefahren.|ما هر روز با همان اتوبوس می‌رفتیم.
falls,falls|Falls jemand etwas kaputt macht, sagen wir Bescheid.|اگر کسی چیزی را خراب کند، اطلاع می‌دهیم.
die Bedingung,Bedingung|Eine Bedingung ist, dass jeder etwas mitbringt.|یک شرط این است که هر کس چیزی بیاورد.
""",
    ),
    "recap": (
        "David findet beim Umzug alte Fotos und schreibt Jonas, da er den Kontakt wieder aufnehmen möchte. "
        "Die beiden haben in derselben WG gewohnt und sind jeden Tag mit demselben Bus zur Universität gefahren. "
        "Jetzt planen sie mit Julian ein Klassentreffen in einer Werkstatt, wo sie früher gearbeitet haben. "
        "Jeder Gast bringt etwas zu essen mit, und falls jemand etwas kaputt macht, decken sie die Geräte ab.",
        (
            ("دیوید و یوناس قبلاً کجا زندگی می‌کردند؟", "در همان خانهٔ مشترک/در یک WG", "در متن آمده: sie wohnten in derselben WG."),
            ("مهمانی کجا برگزار می‌شود؟", "در کارگاه/در رستوران/در دانشگاه", "در متن آمده: Die Party soll in einer Werkstatt stattfinden."),
        ),
    ),
    "more_examples": """
die Grundschule,Grundschule|Alle Kinder gehen zuerst in die Grundschule.|همهٔ کودکان ابتدا به دبستان می‌روند.
die Realschule,Realschule|Die Realschule bereitet auf kaufmännische Berufe vor.|دبیرستان واقعی برای مشاغل تجاری آماده می‌کند.
das Gymnasium,Gymnasium|Fast die Hälfte der Schüler geht aufs Gymnasium.|تقریباً نیمی از دانش‌آموزان به دبیرستان نظری می‌روند.
die Ausbildung,Ausbildung|Nach der Schule macht er eine Ausbildung zum Mechaniker.|بعد از مدرسه دورهٔ مکانیکی می‌گذراند.
der Beruf,Beruf|Welchen Beruf möchtest du später haben?|چه شغلی را بعداً می‌خواهی داشته باشی؟
die Party,Party|Wir organisieren eine Party für alle alten Freunde.|برای همهٔ دوستان قدیمی مهمانی برگزار می‌کنیم.
vorschlagen,vorschlagen|Ich schlage vor, wir feiern in der Werkstatt.|پیشنهاد می‌کنم در کارگاه جشن بگیریم.
stattfinden,stattfinden|Wo soll das Treffen stattfinden?|دیدار کجا برگزار شود؟
sich kümmern,sich kümmern|Wer kümmert sich um die Musik?|چه کسی موسیقی را به عهده می‌گیرد؟
übernehmen,übernehmen|Julian übernimmt den Einladungstext.|یولیان متن دعوت را به عهده می‌گیرد.
""",
}
