"""Lektion 1 — Fremde Sprachen: inline DATA for the B1 aggregators.

The two listening tracks are the Kursbuch exercises with verified book
transcripts (``A_2_3`` and ``2A``); the transcript selector keeps the
publisher's heading plus its zero-based occurrence in the transcript.
"""

DATA = {
    "number": 1,
    "audio": (
        (
            "A_2_3", "Aufgabe 2 und 3", 0,
            "هانا در این معرفی دربارهٔ چه چیزی صحبت می‌کند؟",
            ("خودش، شغلش و علاقه‌هایش", "خانواده‌اش و برنامهٔ آخر هفته", "مسیر تحصیل و دلیل انتخاب رشته"),
            "هانا اهل کدام شهر است؟",
            ("München", "aus München", "in München"),
        ),
        (
            "2A", "Aufgabe 4", 0,
            "این برنامهٔ رادیویی دربارهٔ چیست؟",
            ("چندزبانگی و انواع آن", "روش‌های یادگیری زبان دوم در بزرگسالی", "مزایای کلاس‌های زبان در مدرسه"),
            "آقای فروم از چند نوع چندزبانگی حرف می‌زند؟",
            ("drei Arten", "drei", "3"),
        ),
    ),
    "lesson": (
        "خودم را معرفی کنم، بگویم در چه سنی چه کاری کردم، با «Infinitiv mit zu» "
        "دربارهٔ هدف‌های یادگیری زبان حرف بزنم و با صفت برترین و «trotzdem» نظر بدهم.",
        "Die erste Stunde",
        "Am Montagabend beginnt der neue Deutschkurs an der Volkshochschule. "
        "Sara ist zum ersten Mal da. Sie kommt aus dem Iran und lebt seit drei Jahren in Hamburg. "
        "Sie arbeitet als Krankenschwester in einer Klinik und möchte die B1-Prüfung machen. "
        "«Ich lerne Deutsch, weil ich hier studieren möchte», sagt sie. "
        "Der Lehrer fragt in die Runde: «Was habt ihr mit 18 gemacht?» "
        "Sara lacht: «Mit 18 wollte ich Medizin studieren, aber das war schwer. "
        "Trotzdem habe ich nicht aufgegeben.» "
        "Neben ihr sitzt Tom. Er ist in Hamburg geboren, spricht Deutsch und Englisch "
        "und hat vor, noch Spanisch zu lernen. Sara findet das spannend: "
        "«Mehrere Sprachen zu sprechen ist der beste Weg, neue Leute kennenzulernen.»",
        (
            "درس اول دربارهٔ چیست؟",
            "معرفی دانشجوها و هدف یادگیری زبان",
            "خرید بلیت قطار",
            "سفارش غذا در رستوران",
        ),
        ("سارا چند سال است در هامبورگ زندگی می‌کند؟ به آلمانی بنویس.", "seit drei Jahren", "drei Jahre", "3 Jahre"),
        "Anmeldung: Deutschkurs B1",
        "Volkshochschule Hamburg · Deutsch als Fremdsprache\n"
        "Kurs: Deutsch B1 am Abend\n"
        "Montag und Mittwoch, 18:30–20:00 Uhr\n"
        "Start: 8. September · 12 Wochen · 96 Stunden\n"
        "Preis: 240 Euro · ermäßigt 180 Euro\n"
        "Anmeldung: online oder an der Information\n"
        "Kontakt: sprachen@vhs-hamburg.de",
        (
            "این برگه چه اطلاعاتی می‌دهد؟",
            "زمان، مدت و هزینهٔ یک دورهٔ زبان",
            "قیمت بلیت هواپیما",
            "برنامهٔ حرکت قطار",
        ),
        ("دوره چند هفته طول می‌کشد؟ به آلمانی بنویس.", "zwölf Wochen", "12 Wochen", "zwölf"),
        "خودت را معرفی کن: بگو اهل کجایی، چه زبان‌هایی حرف می‌زنی و چه کاری می‌کنی. "
        "بعد بگو با ۱۸ سالگی چه می‌خواستی بکنی و چه برنامه‌ای برای آینده داری. "
        "از «zu» و «trotzdem» استفاده کن.",
        ("Woher kommst du?", "Welche Sprachen sprichst du?", "Was hast du mit 18 gemacht?"),
    ),
    "translation": (
        "دوشنبه‌شب دورهٔ جدید آلمانی در مدرسهٔ بزرگسالان شروع می‌شود. سارا اولین بار است که آمده. "
        "او اهل ایران است و سه سال است در هامبورگ زندگی می‌کند. به‌عنوان پرستار در یک بیمارستان کار می‌کند "
        "و می‌خواهد آزمون B1 بدهد. «من آلمانی یاد می‌گیرم چون می‌خواهم اینجا درس بخوانم»، می‌گوید. "
        "معلم از جمع می‌پرسد: «شما با ۱۸ سالگی چه کردید؟» سارا می‌خندد: «با ۱۸ سالگی می‌خواستم پزشکی بخوانم، "
        "ولی سخت بود. با این حال تسلیم نشدم.» کنارش تام نشسته است. او در هامبورگ به دنیا آمده، "
        "آلمانی و انگلیسی حرف می‌زند و قصد دارد اسپانیایی هم یاد بگیرد. سارا این را هیجان‌انگیز می‌داند: "
        "«چند زبان حرف زدن بهترین راه برای آشنایی با آدم‌های تازه است.»",
        "مدرسهٔ بزرگسالان هامبورگ · آلمانی به‌عنوان زبان خارجی. دوره: آلمانی B1 عصرها. "
        "دوشنبه و چهارشنبه، ۱۸:۳۰ تا ۲۰:۰۰. شروع: ۸ سپتامبر · ۱۲ هفته · ۹۶ ساعت. "
        "هزینه: ۲۴۰ یورو · با تخفیف ۱۸۰ یورو. ثبت‌نام: آنلاین یا در دفتر اطلاعات. "
        "تماس: sprachen@vhs-hamburg.de",
    ),
    "spoken_models": (
        "Ich heiße Sara und komme aus dem Iran. Ich lebe seit drei Jahren in Hamburg und arbeite "
        "als Krankenschwester. Ich spreche Persisch, Deutsch und ein bisschen Englisch. Mit 18 "
        "wollte ich Medizin studieren. Trotzdem habe ich nicht aufgegeben: Jetzt habe ich vor, "
        "die B1-Prüfung zu machen.",
        "Ich möchte gern wissen, ob du noch eine Sprache lernen möchtest. Es ist nicht leicht, "
        "jeden Tag zu üben, trotzdem lohnt es sich. Mehrsprachig zu sein ist der beste Vorteil "
        "für den Beruf.",
    ),
    "sounds": (
        "Knacklaut vor Vokal am Wortanfang",
        "نمونه‌ها را بلند بخوان؛ پیش از واکهٔ آغازین یک وقفهٔ کوتاه بساز و واکه را با "
        "«Knacklaut» شروع کن، مثل «die Ausstellung» و «ein Instrument».",
        ("die Ausstellung", "ein Instrument", "Südamerika", "der Unterricht", "geehrt"),
    ),
    "grammar_refs": (None, None, None, None),
    "workbook": (
        (6, "Verben: fahren und erfahren", "تمرین A1 و A2: شکل درست «fahren/abfahren/erfahren» را در جمله‌ها بنویس و فرم‌های «erfahren» را زیر خط بگذار."),
        (7, "Perfekt mit Lebensalter", "تمرین A7a: جمله‌های Perfekt را با «mit» و سن بنویس، مثل «Manuela ist mit vier in den Kindergarten gegangen»."),
        (11, "Infinitiv mit zu", "تمرین A9a: جمله‌های «dass» دربارهٔ مهمان‌های فضایی را با «Infinitiv mit zu» بازنویسی کن، مثل «Es wäre möglich, mit Aliens fließend Deutsch zu sprechen»."),
        (15, "Superlativ im Satz", "تمرین C9 و C10: صفت‌ها را در شکل برترین Nominativ و Akkusativ بنویس، مثل «die größte Herausforderung»."),
    ),
    "scene": (
        "در کلاس زبان",
        """
die Muttersprache,Muttersprache|Meine Muttersprache ist Persisch.|زبان مادری‌ام فارسی است.
die Fremdsprache,Fremdsprache|Deutsch ist für mich eine Fremdsprache.|آلمانی برای من یک زبان خارجی است.
mehrsprachig,Mehrsprachigkeit|Sie ist mehrsprachig und arbeitet in zwei Ländern.|او چندزبانه است و در دو کشور کار می‌کند.
der Vorteil,Vorteil|Mehrsprachigkeit hat den Vorteil, dass man viele Leute kennenlernt.|چندزبانگی این مزیت را دارد که آدم‌های زیادی را می‌شناسی.
der Nachteil,Nachteil|Der einzige Nachteil ist, dass ich oft müde bin.|تنها عیبش این است که اغلب خسته‌ام.
fließend,fließend|Tom spricht fließend Englisch.|تام روان انگلیسی حرف می‌زند.
sich unterhalten,unterhalten|Ich möchte mich mit meinen Nachbarn unterhalten.|می‌خواهم با همسایه‌هایم صحبت کنم.
die Herausforderung,Herausforderung|Die Grammatik ist für mich die größte Herausforderung.|دستور زبان برای من بزرگ‌ترین چالش است.
die Voraussetzung,Voraussetzung|Gute Sprachkenntnisse sind die Voraussetzung für den Job.|دانش زبانی خوب پیش‌نیاز این شغل است.
die Ausnahme,Ausnahme|Nur eine Sprache zu sprechen ist heute fast die Ausnahme.|امروز فقط یک زبان حرف زدن تقریباً استثناست.
der Muttersprachler,Muttersprachler|Mein Lehrer ist Muttersprachler.|معلم من خودش زبان‌مادر است.
die Anmeldung,Anmeldung|Die Anmeldung geht auch online.|ثبت‌نام آنلاین هم انجام می‌شود.
der Kurs,Kurs|Der Kurs beginnt um 18:30 Uhr.|دوره ساعت ۱۸:۳۰ شروع می‌شود.
""",
    ),
    "recap": (
        "Sara lebt seit drei Jahren in Hamburg und arbeitet als Krankenschwester. "
        "Mit 18 wollte sie Medizin studieren. Trotzdem hat sie nicht aufgegeben: "
        "Sie lernt jetzt Deutsch und möchte die B1-Prüfung machen. "
        "Der Kurs beginnt am 8. September und kostet 240 Euro.",
        (
            ("سارا چه شغلی دارد؟", "پرستار/مهندس/معلم/راننده", "در متن آمده: Sie arbeitet als Krankenschwester."),
            ("هزینهٔ دوره چند یورو است؟", "۲۴۰/۱۸۰/۹۶/۱۲", "قیمت ۲۴۰ یورو؛ ۱۸۰ یورو با تخفیف و ۱۲ هفته مدت دوره است."),
        ),
    ),
    "more_examples": """
die Sprache,Sprache|In der Schweiz spricht man mehrere Sprachen.|در سوئیس چند زبان صحبت می‌شود.
der Lernpartner,Lernpartner|Zu zweit lernt es sich besser: Such dir einen Lernpartner!|با دو نفر یادگیری بهتر است: یک هم‌یادگیر پیدا کن!
lernen,lernen|Mit 18 wollte ich Medizin studieren, deshalb lerne ich jetzt Deutsch.|با ۱۸ سالگی می‌خواستم پزشکی بخوانم، برای همین حالا آلمانی یاد می‌گیرم.
trotzdem,trotzdem|Die Grammatik ist schwer, trotzdem übe ich jeden Tag.|دستور سخت است، با این حال هر روز تمرین می‌کنم.
die Möglichkeit,Möglichkeit|Ich nutze jede Möglichkeit, um Deutsch zu sprechen.|از هر فرصتی برای حرف زدن آلمانی استفاده می‌کنم.
wecken,wecken|Das Buch weckt Lust auf eine neue Sprache.|کتاب علاقه به یک زبان تازه را بیدار می‌کند.
""",
}
