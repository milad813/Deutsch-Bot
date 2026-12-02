"""Lektion 2 — Paare, Serien & mehr: inline DATA for the B1 aggregators.

The two listening tracks are Kursbuch exercises with published board
transcripts (``B_3_4_6`` and ``C_11``); the heading keeps the publisher's
exercise label plus its zero-based occurrence in the transcript.
"""

DATA = {
    "number": 2,
    "audio": (
        (
            "B_3_4_6", "Aufgabe 3, 4 und 6", 0,
            "این سه گفت‌وگو دربارهٔ چه چیزی هستند؟",
            ("سریال، فیلم و عادت‌های تماشا", "قیمت بلیت قطار", "دستور پخت غذا"),
            "ملیسا ترجیح می‌دهد به جای بیرون رفتن چه کار کند؟",
            ("ihre Serie weiterschauen", "die Serie weiterschauen", "weiter ihre Serie schauen"),
        ),
        (
            "C_11", "Aufgabe 11", 0,
            "این بخش از جلسه دربارهٔ چیست؟",
            ("برنامهٔ کار و وظایف هر کس", "قیمت خانه در مونیخ", "سفر به کلمبیا"),
            "آقای بیبرگر ابتدا با چه کسانی صحبت می‌کند؟",
            ("mit den Ingenieuren", "den Ingenieuren", "Ingenieuren"),
        ),
    ),
    "lesson": (
        "پیش‌بینی و برنامه را با «Futur I» بگویم، با «obwohl» تضاد و با «während + Genitiv» "
        "زمان را بیان کنم، دو تغییر را با «je … desto» مقایسه کنم و با «deshalb/darum/deswegen/daher» نتیجه بگیرم.",
        "Der Serienabend",
        "Am Freitagabend kommt Lisa müde nach Hause. Sie hat einen langen Arbeitstag hinter sich "
        "und möchte nur noch auf dem Sofa liegen. Florian hat schon Pizza bestellt, und die beiden "
        "wollen zusammen eine neue Serie anfangen. Während des Essens schauen sie nichts an, denn Lisa "
        "findet, dass man beim Fernsehen zu schnell isst. Danach sucht Florian einen Science-Fiction-Film "
        "aus, obwohl Lisa lieber eine Komödie sehen möchte. Je länger sie diskutieren, desto müder "
        "werden beide. Lisa sagt: «Je mehr wir streiten, desto weniger Zeit haben wir für die Serie.» "
        "Deshalb einigen sie sich auf eine Komödie. Während des Films schläft Florian nach zwanzig "
        "Minuten ein. Lisa lacht: «Du wirst die nächste Folge wohl allein schauen.» Florian antwortet: "
        "«Nein, ich werde sie morgen mit dir noch einmal sehen.»",
        (
            "این متن دربارهٔ چیست؟",
            "یک شب سریال‌دیدن یک زوج",
            "خرید بلیت قطار",
            "سفارش غذا در رستوران",
        ),
        ("چرا لیزا و فلوریان در طول غذا چیزی نگاه نمی‌کنند؟ به آلمانی بنویس.", "weil man beim Fernsehen zu schnell isst", "weil man zu schnell isst", "Lisa findet das ungesund"),
        "TV-Club Nostradamus · Forum der Zukunft",
        "TV-Club Nostradamus · Forum der Zukunft\n"
        "Thema: Wie wird das Fernsehen in zehn Jahren aussehen?\n"
        "Das Fernsehen wird sich stark verändern. Viele Menschen werden nur noch streamen, "
        "und das klassische Programm wird verschwinden. Die Geräte werden vernetzt und interaktiv sein. "
        "Man wird Filme direkt aus dem Internet wählen. Trotzdem werden einige Zuschauer abends "
        "gemeinsam vor dem Bildschirm sitzen. Die Werbung wird kürzer, aber persönlicher. "
        "Wir werden sehen, ob diese Vorhersagen stimmen.",
        (
            "این متن چه چیزی را پیش‌بینی می‌کند؟",
            "تغییر تلویزیون در آینده",
            "قیمت بلیت هواپیما",
            "برنامهٔ حرکت قطار",
        ),
        ("متن دربارهٔ برنامهٔ کلاسیک تلویزیون چه می‌گوید؟ به آلمانی بنویس.", "das klassische Programm wird verschwinden", "Das klassische Programm wird verschwinden", "klassische Programm verschwinden"),
        "Ich heiße Lisa und wohne mit Florian zusammen. Nach der Arbeit bin ich oft müde, deshalb "
        "schauen wir abends eine Serie. Während des Essens sprechen wir über den Tag, und danach "
        "wählen wir gemeinsam eine Folge. Je länger wir diskutieren, desto später wird es. "
        "Obwohl Florian Science-Fiction liebt, sehen wir oft eine Komödie. In Zukunft werden wir "
        "wohl weniger fernsehen, denn ich werde im Sommer einen Abendkurs machen.",
        ("Was schaust du am liebsten?", "Wie oft siehst du Serien?", "Was machst du während des Essens?"),
    ),
    "translation": (
        "جمعه‌شب لیزا خسته به خانه می‌آید. او یک روز کاری طولانی پشت سر گذاشته و فقط می‌خواهد روی مبل دراز بکشد. "
        "فلوریان قبلاً پیتزا سفارش داده و هر دو می‌خواهند با هم یک سریال جدید شروع کنند. در طول غذا چیزی نگاه نمی‌کنند، "
        "چون لیزا معتقد است آدم هنگام تلویزیون دیدن خیلی تند غذا می‌خورد. بعد فلوریان یک فیلم علمی‌تخیلی انتخاب می‌کند، "
        "با اینکه لیزا ترجیح می‌دهد کمدی ببیند. هرچه بیشتر بحث می‌کنند، هر دو خسته‌تر می‌شوند. لیزا می‌گوید: "
        "«هرچه بیشتر بحث کنیم، وقت کمتری برای سریال داریم.» به همین دلیل روی یک کمدی توافق می‌کنند. "
        "در طول فیلم فلوریان بعد از بیست دقیقه خوابش می‌برد. لیزا می‌خندد: «قسمت بعدی را احتمالاً تنها خواهی دید.» "
        "فلوریان جواب می‌دهد: «نه، فردا با تو دوباره تماشایش می‌کنم.»",
        "باشگاه طرفداران تلویزیون نوستراداموس · انجمن آینده. موضوع: تلویزیون ده سال دیگر چه شکلی خواهد بود؟ "
        "تلویزیون به‌شدت تغییر خواهد کرد. مردم زیادی فقط استریم خواهند کرد و برنامهٔ کلاسیک ناپدید خواهد شد. "
        "دستگاه‌ها شبکه‌ای و تعاملی خواهند بود. آدم‌ها فیلم‌ها را مستقیم از اینترنت انتخاب خواهند کرد. "
        "با این حال بعضی بینندگان عصرها با هم جلوی صفحه خواهند نشست. تبلیغات کوتاه‌تر اما شخصی‌تر خواهد شد. "
        "خواهیم دید این پیش‌بینی‌ها درست هستند یا نه.",
    ),
    "spoken_models": (
        "Ich heiße Lisa und wohne mit Florian zusammen. Nach der Arbeit bin ich oft müde, deshalb "
        "schauen wir abends eine Serie. Während des Essens sprechen wir über den Tag, und danach "
        "wählen wir gemeinsam eine Folge. Je länger wir diskutieren, desto später wird es. Obwohl "
        "Florian Science-Fiction liebt, sehen wir oft eine Komödie. In Zukunft werden wir wohl "
        "weniger fernsehen.",
        "Ich möchte gern wissen, was du am liebsten schaust. Ich vermute, dass du auch Serien magst. "
        "Während der Arbeit habe ich keine Zeit, aber am Wochenende schaue ich mehrere Folgen. "
        "Je spannender die Serie ist, desto schneller vergeht der Abend. Deshalb plane ich immer "
        "nur eine Folge pro Abend.",
    ),
    "sounds": (
        "x und chs wie „ks“",
        "نمونه‌ها را بلند بخوان؛ در این واژه‌ها x و chs مثل «ks» تلفظ می‌شوند و تکیه روی هجای اول می‌ماند: "
        "Hexe، sechs، wechseln.",
        ("Hexe", "sechs", "wechseln", "abwechselnd", "Experte", "Taxi"),
    ),
    "grammar_refs": (None, None, None, None),
    "workbook": (
        (31, "Futur I: Vermutung oder Plan", "تمرین C11: جمله‌های Futur را به Vorhersage، Vermutung و Plan تقسیم کن و در بخش c شکل درست wird/wirst/werden را انتخاب کن."),
        (25, "während + Genitiv", "تمرین B5b: در عبارت‌های während + Genitiv آرتیکل درست را بنویس، مثل «Während des Frühstücks»."),
        (27, "je … desto", "تمرین B8b: از دو جمله یک جملهٔ je … desto بساز، مثل «Je mehr die Eltern arbeiten, desto öfter sind die Kinder allein»."),
        (34, "deshalb, darum, deswegen, daher", "تمرین D5 و D6: واژهٔ نتیجهٔ درست را انتخاب کن و در جدول هر دلیل را به یک جملهٔ کامل تبدیل کن."),
    ),
    "scene": (
        "در شب سریال",
        """
die Serie,Serie|Wir fangen heute eine neue Serie an.|امروز یک سریال جدید شروع می‌کنیم.
die Folge,Folge|Die letzte Folge war wirklich spannend.|قسمت آخر واقعاً هیجان‌انگیز بود.
der Feierabend,Feierabend|Endlich Feierabend: Ich will nur noch chillen.|بالاخره کار تمام شد؛ فقط می‌خواهم استراحت کنم.
das Genre,Genre|Welche Genres magst du, Krimi oder Fantasy?|کدام ژانرها را دوست داری، جنایی یا فانتزی؟
die Beziehung,Beziehung|Serien können gut für die Beziehung sein.|سریال‌ها می‌توانند برای رابطه خوب باشند.
der Streit,Streit|Wegen einer Serie gab es einen kleinen Streit.|سر یک سریال بحث کوچکی پیش آمد.
der Bildschirm,Bildschirm|Der Bildschirm ist zu klein für Filme.|صفحه برای فیلم‌ها خیلی کوچک است.
der Streaming-Dienst,Streaming-Dienst|Welchen Streaming-Dienst nutzt du?|از کدام سرویس استریم استفاده می‌کنی?
die Vorhersage,Vorhersage|Seine Vorhersage war wirklich richtig.|پیش‌بینی او واقعاً درست بود.
die Vermutung,Vermutung|Meine Vermutung: Die Serie endet traurig.|حدس من: سریال غمگین تمام می‌شود.
das Gerät,Gerät|Das Gerät ist vernetzt und interaktiv.|دستگاه شبکه‌ای و تعاملی است.
die Konkurrenz,Konkurrenz|Die Konkurrenz ist stark.|رقابت شدید است.
""",
    ),
    "recap": (
        "Lisa und Florian wollen am Freitag eine Serie schauen. Während des Essens sprechen sie über "
        "den Tag, und danach diskutieren sie über den Film. Obwohl Florian Science-Fiction mag, "
        "einigen sie sich auf eine Komödie. Während des Films schläft Florian ein. Lisa sagt, dass "
        "er die nächste Folge wohl allein schauen wird.",
        (
            ("لیزا و فلوریان چه زمانی چیزی نگاه نمی‌کنند؟", "در طول غذا/هنگام کار/بعد از فیلم/صبح", "در متن آمده: Während des Essens schauen sie nichts an."),
            ("در طول فیلم چه اتفاقی می‌افتد؟", "فلوریان خوابش می‌برد/لیزا گریه می‌کند/اینترنت قطع می‌شود/پیتزا می‌رسد", "در متن آمده: Während des Films schläft Florian nach zwanzig Minuten ein."),
        ),
    ),
    "more_examples": """
die Serie,Serie|Je länger ich eine Serie schaue, desto müder werde ich.|هرچه بیشتر سریال ببینم، خسته‌تر می‌شوم.
die Folge,Folge|Obwohl es schon spät ist, schaue ich noch eine Folge.|با اینکه دیر شده، یک قسمت دیگر می‌بینم.
deshalb,deshalb|Ich muss morgen früh aufstehen, deshalb schaue ich nur eine Folge.|فردا باید زود بیدار شوم، به همین دلیل فقط یک قسمت می‌بینم.
während,während|Während des Essens schauen wir nichts an.|در طول غذا چیزی نگاه نمی‌کنیم.
die Zukunft,Zukunft|In Zukunft werden wir weniger fernsehen.|در آینده کمتر تلویزیون خواهیم دید.
der Feierabend,Feierabend|Nach Feierabend schaue ich mit meinem Partner eine Serie.|بعد از کار با شریکم سریال می‌بینم.
""",
}

