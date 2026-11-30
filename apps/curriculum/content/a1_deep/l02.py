"""Lektion 2 — Menschen (KB S.21–32): greetings, ein/kein, possessives, numbers."""

G1 = {
    "title_fa": "احوال‌پرسی — Wie geht's?",
    "title_de": "Wie geht's?",
    "situation_fa": "مینا در راهروی کلاس دوستش لئو را می‌بیند. اول از حالش می‌پرسد، بعد حال خودش را می‌گوید و از لئو می‌پرسد که خانواده‌اش چطورند.",
    "body_fa": "برای پرسیدن حال کسی از Wie geht's? استفاده می‌کنیم. این عبارت کوتاه‌شدهٔ Wie geht es dir? است. با دوست می‌گوییم dir و با بزرگسال ناآشنا Ihnen. پاسخ‌های رایج: Danke, gut. / Sehr gut. / Es geht. و برای برگرداندن سؤال: Und dir? یا Und Ihnen?",
    "sections": [
        {
            "title_fa": "فرم دوستانه و رسمی",
            "body_fa": "دوستانه: Wie geht's dir? — Danke, gut. Und dir?\nرسمی: Wie geht es Ihnen? — Danke, gut. Und Ihnen?\nدر گفتار روزمره Wie geht's? بدون dir هم می‌آید؛ لحن و موقعیت مشخص می‌کند رسمی است یا دوستانه.",
        },
        {
            "title_fa": "ضمیرهای Dativ در احوال‌پرسی",
            "body_fa": "es در Wie geht es … نقش فاعل دارد و شخص با ضمیر Dativ می‌آید: mir (من)، dir (تو)، ihm (او مذکر)، ihr (او مؤنث)، uns (ما)، euch (شما دوستان)، ihnen/Ihnen (آن‌ها/شما رسمی). پس «Wie geht's dich?» غلط است.",
        },
        {
            "title_fa": "پاسخ کوتاه و ادامهٔ گفتگو",
            "body_fa": "پاسخ‌های کوتاه طبیعی‌اند: Sehr gut! / Gut, danke. / Es geht. / Nicht so gut. بعد از پاسخ، سؤال را برگردان: Und dir? این کار گفتگو را زنده نگه می‌دارد.",
        },
    ],
    "table": {
        "headers": ["شخص", "ضمیر Dativ", "مثال"],
        "rows": [
            ["من", "mir", "Es geht mir gut."],
            ["تو", "dir", "Wie geht es dir?"],
            ["او (مذکر)", "ihm", "Wie geht es ihm?"],
            ["او (مؤنث)", "ihr", "Wie geht es ihr?"],
            ["ما", "uns", "Wie geht es uns?"],
            ["شما (رسمی)", "Ihnen", "Wie geht es Ihnen?"],
        ],
        "note_fa": "در احوال‌پرسی، شخص با ضمیر Dativ می‌آید: mir، dir، ihm، ihr.",
    },
    "examples": [
        ("Hallo Leo! Wie geht's?", "سلام لئو! حالت چطوره؟"),
        ("Danke, gut. Und dir?", "ممنون، خوبم. تو چطوری؟"),
        ("Guten Tag, wie geht es Ihnen? — Sehr gut, danke.", "روز بخیر، حالتان چطور است؟ — خیلی خوب، ممنون."),
        ("Es geht. Und dir?", "بد نیست. تو چطوری؟"),
        ("Mir geht es gut, danke.", "من خوبم، ممنون."),
        ("Wie geht es deinem Bruder? — Ihm geht es gut.", "برادرت چطور است؟ — او خوب است."),
    ],
    "pitfalls": [
        ("Wie geht's dich?", "Wie geht's dir?", "در احوال‌پرسی ضمیر Dativ می‌آید: dir، نه dich."),
        ("Wie geht es Sie?", "Wie geht es Ihnen?", "خطاب رسمی Ihnen است؛ Sie فاعلی است."),
        ("Mir geht gut.", "Mir geht es gut.", "اسکلت جمله Wie geht es … است؛ es را حذف نکن."),
    ],
    "worked": {
        "task_fa": "از یک هم‌کلاسی دوستانه بپرس حالش چطور است.",
        "de": "Hallo, wie geht's dir?",
        "why_fa": "برای دوست از du/dir استفاده می‌کنیم و es در ساختار Wie geht es … می‌ماند.",
    },
    "tip_fa": "پاسخ کوتاه بده و سؤال را برگردان؛ این الگو در آلمانی بسیار طبیعی است.",
    "common_error_fa": "dich و dir را اشتباه نگیر: در احوال‌پرسی dir می‌آید.",
    "words": [
        ("der Mensch", "انسان، آدم", "core"),
        ("der Freund", "دوست (مذکر)", "core"),
        ("die Freundin", "دوست (مؤنث)", "core"),
        ("Sehr gut.", "خیلی خوب", "core"),
        ("und", "و", "core"),
        ("oder", "یا", "core"),
        ("das Handy", "گوشی همراه", "core"),
        ("das Smartphone", "گوشی هوشمند", "recognition"),
    ],
    "practice": {
        "match": ("Wie geht's dir?", "حالت چطور است؟ (دوستانه)", ("اهل کجایی؟", "اسمت چیست؟"), "Wie geht's dir? برای احوال‌پرسی دوستانه است."),
        "word": ("der Freund", "دوست (مذکر)", ("دوست (مؤنث)", "انسان"), "der Freund دوست مذکر و die Freundin دوست مؤنث است."),
        "choice": ("Wie geht es ___?", "dir", ("dich", "du"), "در احوال‌پرسی ضمیر Dativ می‌آید."),
        "build": ("Danke, gut. Und dir?", "ممنون، خوبم. تو چطوری؟", "پاسخ کوتاه و برگرداندن سؤال."),
        "build2": ("Wie geht es Ihnen?", "حالتان چطور است؟", "خطاب رسمی Ihnen."),
        "fix": ("Wie geht's dich?", "Wie geht's dir?", ("Wie geht's du?", "Wie geht's Sie?"), "dich مفعول Akkusativ است؛ اینجا dir لازم است."),
        "word2": ("دوست (مؤنث)", "die Freundin", ("der Freund", "der Mensch"), "die Freundin دوست مؤنث است."),
        "recall": ("بگو «من خوبم، ممنون».", "Mir geht es ___, danke.", ("gut",), "پاسخ استاندارد: Mir geht es gut."),
        "extra_build": ("Es geht. Und dir?", "بد نیست. تو چطوری؟", "پاسخ کوتاه Es geht رایج است."),
        "transfer": ("Wie geht es deiner Mutter?", "مادرت چطور است؟", "deiner Mutter شکل Dativ مالکیت است."),
    },
    "tts": ("Hallo! Wie geht es Ihnen? — Danke, sehr gut. Und Ihnen?", "گفتگو رسمی است یا دوستانه؟", "رسمی", ("دوستانه", "خداحافظی"), "Ihnen نشانهٔ خطاب رسمی است."),
}

G2 = {
    "title_fa": "ein و kein — چیزها را معرفی و نفی کن",
    "title_de": "Das ist ein Hund. — Das ist kein Hund.",
    "situation_fa": "در کلاس عکس حیوانات را نشان می‌دهند. یک نفر می‌گوید عکس چیست و نفر بعد می‌گوید چه چیزی نیست: این یک سگ است، این یک گربه نیست.",
    "body_fa": "برای معرفی یک چیز نکره از ein/eine استفاده می‌کنیم: Das ist ein Hund. / Das ist eine Katze. برای گفتن اینکه چیزی از آن نوع نیست، ein را به kein تبدیل می‌کنیم: Das ist kein Hund. / Das ist keine Katze. kein مثل ein صرف می‌شود و فقط در مذکر و خنثی ein، و در مؤنث eine را می‌گیرد.",
    "sections": [
        {
            "title_fa": "ein و eine",
            "body_fa": "der Hund → ein Hund؛ das Pony → ein Pony؛ die Katze → eine Katze. پس جنس اسم را باید بدانی تا بین ein و eine انتخاب کنی.",
        },
        {
            "title_fa": "نفی با kein",
            "body_fa": "Das ist ein Hund. → Das ist kein Hund.\nDas ist eine Katze. → Das ist keine Katze.\nبرای نفی اسم از nicht استفاده نکن؛ nicht برای نفی فعل و صفت است: Der Hund ist nicht groß. اما اسم: Das ist kein Hund.",
        },
        {
            "title_fa": "lieben و es",
            "body_fa": "فعل lieben یعنی دوست داشتن (شدید). با اشیا و حیوانات از es استفاده می‌کنیم: Ich liebe es. برای افراد: Ich liebe dich. جنس اسم را در جمله با ضمیر es/er/sie جایگزین کن.",
        },
    ],
    "table": {
        "headers": ["جنس", "معرفه", "نکره", "نفی"],
        "rows": [
            ["مذکر", "der Hund", "ein Hund", "kein Hund"],
            ["خنثی", "das Pony", "ein Pony", "kein Pony"],
            ["مؤنث", "die Katze", "eine Katze", "keine Katze"],
        ],
        "note_fa": "kein هم مثل ein صرف می‌شود: kein/keine.",
    },
    "examples": [
        ("Das ist ein Hund.", "این یک سگ است."),
        ("Das ist kein Hund.", "این یک سگ نیست."),
        ("Das ist eine Katze.", "این یک گربه است."),
        ("Das ist keine Katze.", "این یک گربه نیست."),
        ("Ich liebe Tiere, aber ich habe keinen Hund.", "من حیوانات را دوست دارم، ولی سگ ندارم."),
        ("Ist das ein Pony? — Nein, das ist ein Hund.", "این یک پونی است؟ — نه، این یک سگ است."),
        ("Fußball ist mein Hobby.", "فوتبال سرگرمی من است."),
        ("Der Job ist cool und das Auto ist sexy.", "شغل باحال است و ماشین جذاب است."),
    ],
    "pitfalls": [
        ("Das ist nicht ein Hund.", "Das ist kein Hund.", "برای نفی اسم از kein استفاده کن، نه nicht + ein."),
        ("Das ist keine Hund.", "Das ist kein Hund.", "Hund مذکر است، پس kein."),
        ("Das ist ein Katze.", "Das ist eine Katze.", "Katze مؤنث است، پس eine."),
    ],
    "worked": {
        "task_fa": "بگو عکسی که می‌بینی گربه نیست.",
        "de": "Das ist keine Katze.",
        "why_fa": "Katze مؤنث است؛ نفی آن keine Katze می‌شود.",
    },
    "tip_fa": "برای هر اسم، سه شکل را با هم تمرین کن: der Hund — ein Hund — kein Hund.",
    "common_error_fa": "kein را برای اسم به کار ببر و nicht را برای فعل/صفت.",
    "words": [
        ("die Katze", "گربه", "core"),
        ("der Hund", "سگ", "core"),
        ("das Pony", "پونی", "core"),
        ("ein", "یک (نکره)", "core"),
        ("kein", "هیچ، نه یکی", "core"),
        ("es", "آن", "core"),
        ("lieben", "دوست داشتن", "core"),
        ("das Hobby", "سرگرمی", "recognition"),
    ],
    "practice": {
        "match": ("Das ist kein Hund.", "این یک سگ نیست.", ("این یک سگ است.", "این یک گربه است."), "kein نفی اسم است."),
        "word": ("der Hund", "سگ", ("گربه", "پونی"), "der Hund یعنی سگ."),
        "choice": ("Das ist ___ Katze.", "eine", ("ein", "kein"), "Katze مؤنث است و eine می‌گیرد."),
        "build": ("Das ist kein Hund.", "این یک سگ نیست.", "kein پیش از اسم مذکر می‌آید."),
        "build2": ("Das ist eine Katze.", "این یک گربه است.", "eine برای اسم مؤنث."),
        "fix": ("Das ist nicht ein Hund.", "Das ist kein Hund.", ("Das ist keine Hund.", "Das ist kein Katze."), "نفی اسم با kein انجام می‌شود."),
        "word2": ("گربه", "die Katze", ("der Hund", "das Pony"), "die Katze یعنی گربه."),
        "recall": ("بگو «این یک گربه است».", "Das ist ___ Katze.", ("eine",), "Katze مؤنث است."),
        "extra_build": ("Ist das ein Pony?", "این یک پونی است؟", "در پرسش بله/خیر فعا اول می‌آید."),
        "transfer": ("Das ist kein Pony.", "این یک پونی نیست.", "kein برای اسم خنثی هم بدون پایان می‌آید."),
    },
    "tts": ("Das ist keine Katze. Das ist ein Hund.", "در جمله چه چیزی نفی شده است؟", "گربه", ("سگ", "پونی"), "keine Katze یعنی گربه نیست."),
}

G3 = {
    "title_fa": "خانواده و مالکیت — mein، dein، sein، ihr",
    "title_de": "Das ist meine Familie.",
    "situation_fa": "مینا عکس خانواده‌اش را نشان می‌دهد: پدر، مادر، برادر و خواهر. لئو هم عکس خانوادهٔ خودش را نشان می‌دهد و می‌گوید هر کس چه نسبتی با او دارد.",
    "body_fa": "برای گفتن «مال من/مال تو/مال او» از ضمیرهای ملکی استفاده می‌کنیم: mein (مال من)، dein (مال تو)، sein (مال او مذکر)، ihr (مال او مؤنث). این ضمیرها پایان می‌گیرند: با اسم مذکر یا خنثی بدون پایان، با اسم مؤنث و جمع -e می‌گیرند.",
    "sections": [
        {
            "title_fa": "پایان ضمیر ملکی",
            "body_fa": "mein Vater (مذکر)، mein Kind (خنثی)، meine Mutter (مؤنث)، meine Eltern (جمع). همین الگو برای dein، sein و ihr هم صادق است: deine Schwester، sein Bruder، ihre Mutter.",
        },
        {
            "title_fa": "sein یا ihr؟",
            "body_fa": "صاحبِ مال تعیین می‌کند: پسر می‌گوید sein Bruder (برادرش) و دختر می‌گوید ihr Bruder (برادرش). برای «برادرِ او» باید بدانی صاحب مذکر است یا مؤنث. جنس اسم بعدی فقط پایان -e را تعیین می‌کند: seine Schwester، ihre Schwester.",
        },
        {
            "title_fa": "واژه‌های خانواده",
            "body_fa": "der Vater، die Mutter، die Eltern (پدر و مادر)، der Bruder، die Schwester، die Geschwister (خواهر و برادر)، der Großvater، die Großmutter، die Großeltern. توجه کن که Eltern و Geschwister و Großeltern فقط جمع‌اند.",
        },
    ],
    "table": {
        "headers": ["صاحب", "مذکر", "مؤنث", "جمع"],
        "rows": [
            ["من", "mein Vater", "meine Mutter", "meine Eltern"],
            ["تو", "dein Bruder", "deine Schwester", "deine Geschwister"],
            ["او (مذکر)", "sein Bruder", "seine Mutter", "seine Eltern"],
            ["او (مؤنث)", "ihr Bruder", "ihre Mutter", "ihre Eltern"],
        ],
        "note_fa": "جنس اسم بعدی پایان -e را تعیین می‌کند؛ صاحبِ مال انتخاب sein/ihr را.",
    },
    "examples": [
        ("Das ist mein Vater.", "این پدر من است."),
        ("Das ist meine Mutter.", "این مادر من است."),
        ("Meine Eltern wohnen in Bonn.", "پدر و مادرم در بن زندگی می‌کنند."),
        ("Ist das dein Bruder?", "این برادر توست؟"),
        ("Das ist seine Schwester.", "این خواهر اوست. (صاحب مذکر)"),
        ("Das ist ihre Schwester.", "این خواهر اوست. (صاحب مؤنث)"),
        ("Meine Großeltern sind alt, aber mein Großvater ist sehr fit.", "پدربزرگ و مادربزرگم پیر هستند، ولی پدربزرگم خیلی سرحال است."),
        ("Der Mann ist groß, aber der Junge ist klein.", "مرد قدبلند است، ولی پسر کوچک است."),
    ],
    "pitfalls": [
        ("Das ist mein Mutter.", "Das ist meine Mutter.", "Mutter مؤنث است، پس meine."),
        ("Das ist meine Vater.", "Das ist mein Vater.", "Vater مذکر است و پایان -e نمی‌گیرد."),
        ("Das sind mein Eltern.", "Das sind meine Eltern.", "Eltern جمع است و meine می‌گیرد."),
    ],
    "worked": {
        "task_fa": "بگو این خواهر توست (خطاب به دوست).",
        "de": "Das ist deine Schwester.",
        "why_fa": "Schwester مؤنث است؛ dein پایان -e می‌گیرد.",
    },
    "tip_fa": "برای هر عضو خانواده یک جمله با mein/meine بساز و بعد همان را با dein عوض کن.",
    "common_error_fa": "پایان -e را با جنس اسم هماهنگ کن، نه با جنسیت گوینده.",
    "words": [
        ("die Familie", "خانواده", "core"),
        ("der Vater", "پدر", "core"),
        ("die Mutter", "مادر", "core"),
        ("Eltern", "پدر و مادر", "core"),
        ("der Bruder", "برادر", "core"),
        ("die Schwester", "خواهر", "core"),
        ("Geschwister", "خواهر و برادر", "core"),
        ("der Großvater", "پدربزرگ", "recognition"),
        ("die Großmutter", "مادربزرگ", "recognition"),
        ("Großeltern", "پدربزرگ و مادربزرگ", "recognition"),
    ],
    "practice": {
        "match": ("Das ist meine Schwester.", "این خواهر من است.", ("این برادر من است.", "این مادر من است."), "Schwester مؤنث است و meine می‌گیرد."),
        "word": ("der Bruder", "برادر", ("خواهر", "پدر"), "der Bruder یعنی برادر."),
        "choice": ("Das ist ___ Mutter.", "meine", ("mein", "meinen"), "Mutter مؤنث است و meine می‌گیرد."),
        "build": ("Das ist mein Vater.", "این پدر من است.", "Vater مذکر است و mein بدون پایان می‌آید."),
        "build2": ("Das sind meine Eltern.", "این پدر و مادر من هستند.", "Eltern جمع است و meine می‌گیرد."),
        "fix": ("Das ist mein Mutter.", "Das ist meine Mutter.", ("Das ist meinen Mutter.", "Das ist meine Vater."), "Mutter مؤنث است، پس meine."),
        "word2": ("خواهر", "die Schwester", ("der Bruder", "die Mutter"), "die Schwester یعنی خواهر."),
        "recall": ("جمله را کامل کن: «این برادر توست.»", "Das ist ___ Bruder.", ("dein",), "Bruder مذکر است و dein بدون پایان می‌آید."),
        "extra_build": ("Ist das deine Schwester?", "این خواهر توست؟", "در پرسش بله/خیر فعل اول می‌آید."),
        "transfer": ("Das ist seine Familie.", "این خانوادهٔ اوست. (صاحب مذکر)", "sein یعنی مال او (مذکر)."),
    },
    "tts": ("Das ist meine Mutter und das ist mein Bruder.", "گوینده چه کسانی را معرفی می‌کند؟", "مادر و برادر", ("پدر و خواهر", "پدربزرگ و مادربزرگ"), "meine Mutter و mein Bruder."),
}

G4 = {
    "title_fa": "سن، عددها و مشاغل — Wie alt bist du?",
    "title_de": "Wie alt bist du? — Ich bin 24.",
    "situation_fa": "در کلاس هر کس سنش را می‌گوید و شغلش را معرفی می‌کند. مینا ۲۴ ساله است و می‌خواهد بداند دیگران چند ساله‌اند و چه کار می‌کنند.",
    "body_fa": "برای پرسیدن سن از Wie alt bist du? (دوستانه) یا Wie alt sind Sie? (رسمی) استفاده می‌کنیم. پاسخ با sein می‌آید: Ich bin 24 Jahre alt. اعداد ۱۱ تا ۱۹ با -zehn ساخته می‌شوند (elf، zwölf، dreizehn …) و دهگان‌ها با -zig (zwanzig، dreißig …). شغل زنانه با پسوند -in ساخته می‌شود: Friseur → Friseurin، Architekt → Architektin.",
    "sections": [
        {
            "title_fa": "اعداد ۱۱ تا ۱۰۰",
            "body_fa": "11 elf، 12 zwölf، 13 dreizehn، 14 vierzehn … 19 neunzehn. 20 zwanzig، 30 dreißig، 40 vierzig، 50 fünfzig، 60 sechzig، 70 siebzig، 80 achtzig، 90 neunzig، 100 hundert. عددهای بین دهگان‌ها از یکان + und + دهگان ساخته می‌شوند: 21 einundzwanzig، 24 vierundzwanzig.",
        },
        {
            "title_fa": "سن با sein",
            "body_fa": "Wie alt bist du? — Ich bin vierundzwanzig Jahre alt. / Sie ist zweiundvierzig. در گفتار روزمره Jahre alt را می‌توان کوتاه کرد، ولی در نوشتار کامل بنویس.",
        },
        {
            "title_fa": "مشاغل زنانه با -in",
            "body_fa": "der Friseur → die Friseurin، der Architekt → die Architektin، der Kollege → die Kollegin، der Chef → die Chefin. پسوند -in نشان می‌دهد شاغل زن است. برای پرسیدن شغل: Was machst du? / Was sind Sie von Beruf?",
        },
        {
            "title_fa": "خداحافظی",
            "body_fa": "Tschüss دوستانه، Auf Wiedersehen! رسمی و Bis bald! برای «به‌زودی می‌بینمت». در پایان کلاس بسته به رابطه یکی را انتخاب کن.",
        },
    ],
    "table": {
        "headers": ["عدد", "آلمانی", "عدد", "آلمانی"],
        "rows": [
            ["11", "elf", "20", "zwanzig"],
            ["12", "zwölf", "21", "einundzwanzig"],
            ["13", "dreizehn", "24", "vierundzwanzig"],
            ["14", "vierzehn", "30", "dreißig"],
            ["15", "fünfzehn", "40", "vierzig"],
            ["19", "neunzehn", "100", "hundert"],
        ],
        "note_fa": "یکان پیش از دهگان می‌آید: 24 = vier + und + zwanzig.",
    },
    "examples": [
        ("Wie alt bist du? — Ich bin vierundzwanzig.", "چند سالته؟ — بیست و چهار سال."),
        ("Wie alt sind Sie? — Ich bin zweiundvierzig Jahre alt.", "چند سالتان است؟ — چهل و دو سال."),
        ("Meine Schwester ist zwölf.", "خواهرم دوازده ساله است."),
        ("Sie ist Friseurin von Beruf.", "او شغلش آرایشگر است."),
        ("Er ist Architekt und arbeitet in Bonn.", "او معمار است و در بن کار می‌کند."),
        ("Tschüss! Bis bald!", "خداحافظ! به‌زودی می‌بینمت!"),
        ("Auf Wiedersehen, Frau Weber!", "خداحافظ، خانم وبر!"),
    ],
    "pitfalls": [
        ("Ich bin 24 Jahre.", "Ich bin 24 Jahre alt.", "در جملهٔ کامل سن، alt می‌آید."),
        ("Sie ist Friseur.", "Sie ist Friseurin.", "برای شاغل زن پسوند -in اضافه می‌شود."),
        ("Ich habe 24 Jahre.", "Ich bin 24 Jahre alt.", "سن با sein گفته می‌شود، نه haben."),
    ],
    "worked": {
        "task_fa": "بگو ۲۴ ساله هستی.",
        "de": "Ich bin vierundzwanzig Jahre alt.",
        "why_fa": "سن با sein + عدد + Jahre alt بیان می‌شود.",
    },
    "tip_fa": "عددهای ۲۱ تا ۲۹ را با صدای بلند تمرین کن؛ ترتیب یکان و دهگان برعکس فارسی است.",
    "common_error_fa": "برای سن از haben استفاده نکن؛ Ich bin … Jahre alt درست است.",
    "words": [
        ("elf", "یازده", "core"),
        ("zwölf", "دوازده", "core"),
        ("der Friseur", "آرایشگر (مذکر)", "core"),
        ("die Friseurin", "آرایشگر (مؤنث)", "core"),
        ("der Architekt", "معمار (مذکر)", "core"),
        ("die Architektin", "معمار (مؤنث)", "core"),
        ("der Job", "شغل", "core"),
        ("der Kollege", "همکار (مذکر)", "core"),
        ("die Kollegin", "همکار (مؤنث)", "recognition"),
        ("der Chef", "رئیس (مذکر)", "recognition"),
    ],
    "practice": {
        "match": ("Wie alt bist du?", "چند سالته؟", ("اهل کجایی؟", "شغلت چیست؟"), "Wie alt bist du? برای پرسیدن سن است."),
        "word": ("die Friseurin", "آرایشگر (مؤنث)", ("معمار (مؤنث)", "همکار (مؤنث)"), "die Friseurin شاغل زن آرایشگر است."),
        "choice": ("Wie alt ___ du?", "bist", ("ist", "sind"), "با du فعل sein به صورت bist می‌آید."),
        "build": ("Ich bin vierundzwanzig Jahre alt.", "من بیست و چهار ساله هستم.", "سن با sein + عدد + Jahre alt."),
        "build2": ("Sie ist Friseurin.", "او آرایشگر است. (زن)", "شغل زنانه با -in."),
        "fix": ("Ich habe 24 Jahre.", "Ich bin 24 Jahre alt.", ("Ich bin 24 Jahre.", "Ich habe 24 Jahre alt."), "سن با sein گفته می‌شود."),
        "word2": ("معمار (مذکر)", "der Architekt", ("der Friseur", "der Chef"), "der Architekt یعنی معمار."),
        "recall": ("بگو «او (مؤنث) دوازده ساله است».", "Sie ist ___ Jahre alt.", ("zwölf",), "zwölf یعنی دوازده."),
        "extra_build": ("Auf Wiedersehen!", "خداحافظ! (رسمی)", "Auf Wiedersehen خداحافظی رسمی است."),
        "transfer": ("Mein Bruder ist zwanzig.", "برادرم بیست ساله است.", "سن با sein و عدد می‌آید."),
    },
    "tts": ("Meine Schwester ist zweiundzwanzig und arbeitet als Architektin.", "خواهر گوینده چند ساله است و چه کار می‌کند؟", "بیست و دو ساله، معمار", ("بیست و چهار ساله، آرایشگر", "دوازده ساله، همکار"), "zweiundzwanzig یعنی ۲۲ و Architektin شغل زنانه است."),
}

SUMMARY = {
    "title_fa": "جمع‌بندی Lektion 2 — Menschen",
    "title_de": "Menschen — Wiederholung",
    "situation_fa": "در یک مهمانی خانوادگی، حال دوستان را می‌پرسی، عکس خانواده نشان می‌دهی و از سن و شغل افراد می‌گویی.",
    "body_fa": "این درس چهار ابزار داد: احوال‌پرسی با dir/Ihnen، نفی اسم با kein، مالکیت با mein/dein/sein/ihr، و سن/اعداد/مشاغل با -in. حالا این چهار ابزار را در یک گفتگوی کوتاه به کار ببر.",
    "sections": [
        {"title_fa": "۱) حال", "body_fa": "Wie geht's dir? — Danke, gut. Und dir? / Wie geht es Ihnen? — Sehr gut, danke."},
        {"title_fa": "۲) نفی اسم", "body_fa": "Das ist ein Hund. — Das ist kein Hund. / Das ist eine Katze. — Das ist keine Katze."},
        {"title_fa": "۳) خانواده", "body_fa": "mein Vater، meine Mutter، meine Eltern، sein Bruder، ihre Schwester."},
        {"title_fa": "۴) سن و شغل", "body_fa": "Wie alt bist du? — Ich bin 24. Sie ist Friseurin."},
    ],
    "table": {
        "headers": ["موضوع", "الگو", "مثال", "اشتباه رایج"],
        "rows": [
            ["احوال‌پرسی", "Wie geht es dir/Ihnen?", "Wie geht's dir?", "Wie geht's dich?"],
            ["نفی اسم", "kein/keine", "Das ist kein Hund.", "Das ist nicht ein Hund."],
            ["مالکیت", "mein/meine", "Das ist meine Mutter.", "Das ist mein Mutter."],
            ["سن", "Ich bin … Jahre alt.", "Ich bin 24 Jahre alt.", "Ich habe 24 Jahre."],
            ["شغل زن", "-in", "Sie ist Friseurin.", "Sie ist Friseur."],
        ],
    },
    "examples": [
        ("Hallo! Wie geht's dir?", "سلام! حالت چطوره؟"),
        ("Das ist mein Bruder und das ist meine Schwester.", "این برادرم است و این خواهرم."),
        ("Das ist kein Hund, das ist eine Katze.", "این سگ نیست، این یک گربه است."),
        ("Wie alt ist deine Schwester? — Sie ist zwölf.", "خواهرت چند ساله است؟ — دوازده ساله."),
        ("Meine Mutter ist Friseurin.", "مادرم آرایشگر است."),
        ("Auf Wiedersehen! Bis bald!", "خداحافظ! به‌زودی می‌بینمت!"),
    ],
    "pitfalls": [
        ("Wie geht's dich?", "Wie geht's dir?", "در احوال‌پرسی dir می‌آید."),
        ("Das ist nicht ein Hund.", "Das ist kein Hund.", "نفی اسم با kein است."),
        ("Das ist mein Mutter.", "Das ist meine Mutter.", "Mutter مؤنث است."),
        ("Ich habe 24 Jahre.", "Ich bin 24 Jahre alt.", "سن با sein می‌آید."),
    ],
    "tip_fa": "یک عکس خانوادگی بردار و پنج جمله با mein/meine دربارهٔ آن بگو.",
    "common_error_fa": "پایان -e ضمیر ملکی را با جنس اسم هماهنگ کن.",
    "practice": [
        {"kind": "order", "de": "Wie geht's dir?", "fa": "حالت چطوره؟", "note": "dir ضمیر Dativ است."},
        {"kind": "option", "question": "«Das ist kein Hund» چه معنایی دارد؟", "answer": "این یک سگ نیست.", "wrong": ["این یک سگ است.", "این یک گربه است."], "note": "kein نفی اسم است."},
        {"kind": "option", "question": "جای خالی: «Das ist ___ Mutter.»", "answer": "meine", "wrong": ["mein", "meinen"], "note": "Mutter مؤنث است.", "template": "Das ist ___ Mutter."},
        {"kind": "order", "de": "Das ist meine Schwester.", "fa": "این خواهر من است.", "note": "Schwester مؤنث است."},
        {"kind": "option", "question": "«Wie alt bist du?» یعنی چه؟", "answer": "چند سالته؟", "wrong": ["اهل کجایی؟", "اسمت چیست؟"], "note": "Wie alt برای سن است."},
        {"kind": "order", "de": "Ich bin vierundzwanzig Jahre alt.", "fa": "من بیست و چهار ساله هستم.", "note": "سن با sein + Jahre alt."},
        {"kind": "skill", "question": "کدام شغل برای یک زن درست است؟", "answer": "Sie ist Architektin.", "wrong": ["Sie ist Architekt.", "Sie ist Architektin von Beruf?"], "note": "شغل زنانه با -in.", "lang": "de"},
        {"kind": "order", "de": "Das ist ein Hund.", "fa": "این یک سگ است.", "note": "Hund مذکر است."},
    ],
}

EXTRA_READING = {
    "title_fa": "متن کوتاه: عکس خانواده",
    "text_de": (
        "Ein Foto\n"
        "Mina zeigt ein Foto. Das ist ihre Familie. Das ist ihr Vater und das ist ihre Mutter. "
        "Ihr Bruder heißt Amir. Er ist zwanzig. Ihre Schwester Sara ist vierundzwanzig. "
        "Mina sagt: «Das ist keine Katze, das ist ein Hund. Er heißt Bello.»"
    ),
    "text_fa": "یک عکس — مینا عکسی نشان می‌دهد. این خانوادهٔ اوست. این پدر اوست و این مادرش. برادرش امیر نام دارد. او بیست ساله است. خواهرش سارا بیست و چهار ساله است. مینا می‌گوید: «این گربه نیست، این یک سگ است. اسمش بلو است.»",
    "gist_question": "این متن دربارهٔ چیست؟",
    "gist_answer": "عکس خانوادهٔ مینا",
    "gist_wrong": ["سفر مینا", "شماره تلفن مینا"],
    "gist_note": "متن دربارهٔ عکس خانواده است.",
    "detail_question": "برادر مینا چند ساله است؟",
    "detail_answer": "بیست ساله",
    "detail_wrong": ["بیست و چهار ساله", "دوازده ساله"],
    "detail_note": "در متن آمده: Er ist zwanzig.",
}

LESSON = {"goals": [G1, G2, G3, G4], "summary": SUMMARY, "extra_reading": EXTRA_READING}
