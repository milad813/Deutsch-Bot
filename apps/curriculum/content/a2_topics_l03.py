"""Grammar hub topics for Lektion 3 — Familie und Freunde."""

from .a2_topic_spec import topic

DRILLS = {
    "possessive-family": """
Das ist _ Schwester.|meine/mein/deine/sein|این خواهر من است.|Schwester مؤنث است و ضمیر ملکی -e می‌گیرد.
Lisa und _ Bruder kommen heute.|ihr/sein/seine/ihre|لیزا و برادرش امروز می‌آیند.|مالک مؤنث است: ihr Bruder.
Das sind _ Eltern.|meine/mein/deine/sein|این‌ها والدین من هستند.|Eltern جمع است و meine می‌گیرد.
Wie heißt _ Sohn?|Ihr/Ihre/Ihren/Ihrem|پسرتان چه نام دارد؟|فرم رسمی: Ihr Sohn.
""",
    "praeteritum": """
Ich _ einen Job in Spanien.|hatte/hattest/hatten/hat|من در اسپانیا کار داشتم.|haben در گذشته با ich می‌شود hatte.
Es _ ein Samstagabend in Berlin.|war/waren/warst/wart|یک شنبه‌شب در برلین بود.|sein با es می‌شود war.
Wir _ ein bisschen über Filme.|redeten/redten/redete/redet|کمی دربارهٔ فیلم‌ها حرف زدیم.|reden → redete؛ با wir می‌شود redeten.
Tom _ Cindy von der Universität.|kannte/kennt/kannten/kanntest|تام سیندی را از دانشگاه می‌شناخت.|kennen در گذشته: kannte.
""",
    "sollte-rat": """
Du _ vorsichtig sein.|solltest/sollte/sollten/sollt|باید محتاط باشی.|برای توصیه با du از solltest استفاده کن.
Ihr _ nicht so viel posten.|solltet/sollte/sollten/sollst|نباید این‌قدر پست کنید.|با ihr فعل solltet می‌آید.
Wir kennen _ schon lange.|uns/sich/dich/euch|ما مدت‌هاست همدیگر را می‌شناسیم.|برای wir ضمیر انعکاسی uns است.
Sie lieben _ wirklich sehr.|sich/uns/euch/dich|آن‌ها واقعاً همدیگر را دوست دارند.|برای sie ضمیر انعکاسی sich است.
""",
}

REFERENCE_TABLES = {
    "possessive-family": {
        "headers": ["مالک", "مذکر / خنثی", "مؤنث / جمع"],
        "rows": [
            ["ich", "mein Vater", "meine Mutter"],
            ["du", "dein Bruder", "deine Schwester"],
            ["er / sie", "sein Sohn / ihr Sohn", "seine Tochter / ihre Tochter"],
            ["wir", "unser Kind", "unsere Eltern"],
        ],
        "note_fa": "مذکر و خنثی بدون پایان‌اند؛ مؤنث و جمع -e می‌گیرند.",
    },
    "praeteritum": {
        "headers": ["ضمیر", "sein", "haben"],
        "rows": [
            ["ich", "war", "hatte"],
            ["du", "warst", "hattest"],
            ["er / sie", "war", "hatte"],
            ["wir", "waren", "hatten"],
            ["ihr", "wart", "hattet"],
            ["sie / Sie", "waren", "hatten"],
        ],
        "note_fa": "فعل‌های باقاعده -te می‌گیرند و فعل‌های بی‌قاعده شکل خودشان را دارند.",
    },
    "sollte-rat": {
        "headers": ["ضمیر", "sollte", "ضمیر انعکاسی"],
        "rows": [
            ["ich", "sollte", "mich"],
            ["du", "solltest", "dich"],
            ["er / sie", "sollte", "sich"],
            ["wir", "sollten", "uns"],
            ["ihr", "solltet", "euch"],
            ["sie / Sie", "sollten", "sich"],
        ],
        "note_fa": "sollte برای توصیهٔ نرم است؛ uns برای ما و sich برای او/آن‌ها.",
    },
}

TOPICS = {
    3: (
        topic(
            "possessive-family",
            "ضمیر ملکی و واژه‌های خانواده",
            "در آلبوم خانوادگی، هر عکس را با نام و نسبت صاحبش معرفی می‌کنی.",
            "ضمیر ملکی جای آرتیکل می‌آید: mein، dein، sein، ihr، unser، euer، ihr/Ihr.\n"
            "پایان ضمیر با اسم بعدی هماهنگ است، نه با مالک: mein Vater، meine Mutter، meine Eltern. برای مالک مؤنث ihr و برای مالک مذکر sein می‌آید.",
            """
Das ist _ Vater.|mein/meine/meinen/meinem|این پدر من است.
Das ist _ Mutter.|meine/mein/meinen/meiner|این مادر من است.
Tim und _ Tochter kommen.|seine/sein/seinen/seiner|تیم و دخترش می‌آیند.
Lisa und _ Bruder wohnen hier.|ihr/sein/ihre/ihren|لیزا و برادرش اینجا زندگی می‌کنند.
""",
            supplement=(3, 1),
            drills=DRILLS,
            tables=REFERENCE_TABLES,
        ),
        topic(
            "praeteritum",
            "گذشتهٔ ساده: war، hatte و فعل‌های -te",
            "دو دوست خاطرهٔ یک مهمانی قدیمی را تعریف می‌کنند: آن شب چه کسی بود، چه کسی چه گفت و هوا چطور بود.",
            "sein → war و haben → hatte را جدا حفظ کن: ich war/hatte، du warst/hattest، wir waren/hatten.\n"
            "فعل باقاعده ریشه + te می‌گیرد (sagen → sagte، reden → redete) و فعل بی‌قاعده شکل خودش را دارد (kommen → kam، kennen → kannte، denken → dachte، sprechen → sprach).",
            """
Gestern _ es kalt.|war/waren/warst/hatte|دیروز هوا سرد بود.
Ich _ keine Zeit.|hatte/hatten/hattest/hat|من وقت نداشتم.
Wir _ über Filme.|sprachen/sprechen/sprach/sprecht|ما دربارهٔ فیلم‌ها صحبت کردیم.
Sie _ im Hotel.|arbeitete/arbeiteten/arbeitet/gearbeitet|او در هتل کار می‌کرد.
""",
            supplement=(3, 3),
            drills=DRILLS,
            tables=REFERENCE_TABLES,
        ),
        topic(
            "sollte-rat",
            "توصیه با sollte و فعل انعکاسی",
            "دو دوست دربارهٔ شبکه‌های اجتماعی حرف می‌زنند: یکی توصیه می‌کند و دیگری موافقت می‌کند.",
            "برای توصیه از Konjunktiv II فعل sollen استفاده کن: ich sollte، du solltest، wir sollten، ihr solltet.\n"
            "فعل‌های انعکاسی مفعول خودشان را می‌گیرند: Wir kennen uns. / Sie lieben sich. / Du solltest dich ausruhen.",
            """
Du _ deine Adresse nicht posten.|solltest/sollte/sollten/sollt|نباید نشانی‌ات را پست کنی.
Wir _ uns mal wieder treffen.|sollten/sollte/solltet/sollst|باید دوباره همدیگر را ببینیم.
Wir kennen _ seit zehn Jahren.|uns/sich/dich/euch|ما ده سال است همدیگر را می‌شناسیم.
Sie sehen _ jeden Tag.|sich/uns/euch/dich|آن‌ها هر روز همدیگر را می‌بینند.
""",
            supplement=(3, 4),
            drills=DRILLS,
            tables=REFERENCE_TABLES,
        ),
    ),
}
