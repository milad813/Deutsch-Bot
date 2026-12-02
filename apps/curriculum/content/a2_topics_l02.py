"""Lektion 2 — Gut aussehen: grammar topics for the A2 grammar hub."""

from .a2_topic_spec import topic


DRILLS = {
    "komparativ": """
Die Jacke ist _ als der Mantel.|schöner/schön/am schönsten/schöne|ژاکت از پالتو قشنگ‌تر است.|در مقایسه صفت -er می‌گیرد.
Im Outlet ist alles _.|am billigsten/billiger/billig/billige|در اوتلت همه چیز از همه ارزان‌تر است.|شکل عالی: am + -sten.
Mein Bruder trägt _ Anzüge als Pullover.|lieber/gern/am liebsten/lieber als|برادرم کت‌وشلوار را بیشتر از پلی‌ور ترجیح می‌دهد.|lieber شکل مقایسه‌ای gern است.
Modefotos kosten viel, aber die Büros kosten _.|am meisten/mehr/viel/vieler|عکس مد گران است، ولی دفترها بیشترین هزینه را دارند.|viel → mehr → am meisten.
""",
    "welch-dies": """
_ Kleid gefällt dir?|Welches/Welchen/Welche/Welcher|کدام پیراهن را می‌پسندی؟|Kleid خنثی است: welches.
Ich probiere _ Jacke an.|diese/diesen/dieser/dieses|من این ژاکت را پرو می‌کنم.|مؤنث در Akkusativ: diese.
_ Schuhe möchtest du?|Welche/Welchen/Welches/Welcher|کدام کفش‌ها را می‌خواهی؟|جمع: welche.
Er nimmt _ Pullover.|diesen/diese/dieser/dieses|او این پلی‌ور را برمی‌دارد.|مذکر در Akkusativ: diesen.
""",
    "farben-adjektiv": """
Die Hose _ schwarz.|ist/sind/hat/haben|شلوار مشکی است.|Hose مفرد است: ist.
Meine Stiefel _ grau.|sind/ist/hat/haben|چکمه‌های من خاکستری هستند.|Stiefel جمع است: sind.
_ Farbe hat dein Pullover?|Welche/Welchen/Welches/Welcher|پلی‌ور تو چه رنگی است؟|Farbe مؤنث است: welche.
Das Kleid ist _.|rosa/rosas/rosane/rosan|پیراهن صورتی است.|رنگ پس از sein بدون پایان است.
""",
}


REFERENCE_TABLES = {
    "komparativ": {
        "headers": ["صفت", "مقایسه‌ای", "عالی"],
        "rows": [
            ["billig", "billiger", "am billigsten"],
            ["schön", "schöner", "am schönsten"],
            ["gut", "besser", "am besten"],
            ["gern", "lieber", "am liebsten"],
        ],
        "note_fa": "مقایسه با als می‌آید: billiger als، besser als.",
    },
    "welch-dies": {
        "headers": ["جنس", "Nominativ", "Akkusativ"],
        "rows": [
            ["مذکر", "welcher / dieser", "welchen / diesen"],
            ["مؤنث", "welche / diese", "welche / diese"],
            ["خنثی", "welches / dieses", "welches / dieses"],
            ["جمع", "welche / diese", "welche / diese"],
        ],
        "note_fa": "فقط مذکر مفرد در Akkusativ -en می‌گیرد.",
    },
    "farben-adjektiv": {
        "headers": ["اسم", "رنگ", "جمله"],
        "rows": [
            ["das Hemd", "blau", "Das Hemd ist blau."],
            ["die Hose", "schwarz", "Die Hose ist schwarz."],
            ["der Mantel", "grau", "Der Mantel ist grau."],
            ["die Mütze", "grün", "Die Mütze ist grün."],
        ],
        "note_fa": "رنگ پس از sein همیشه بدون پایان می‌آید: ist blau.",
    },
}


TOPICS = {
    2: (
        topic(
            "komparativ",
            "مقایسه با Komparativ",
            "در بوتیک دو لباس را مقایسه می‌کنی: کدام ارزان‌تر، کدام قشنگ‌تر و کدام را بیشتر می‌پسندی.",
            "صفت + er + als: Der Rock ist billiger als die Jacke.\n"
            "سه شکل بی‌قاعده را جدا حفظ کن: gut → besser → am besten، gern → lieber → am liebsten، viel → mehr → am meisten.\n"
            "برای «بهترین» از am + -sten استفاده کن: am billigsten.",
            """
Der Rock ist _ als die Jacke.|billiger/billig/am billigsten/billige|دامن از ژاکت ارزان‌تر است.
Ich trage _ Jeans als Röcke.|lieber/gern/am liebsten/lieber als|شلوار جین را بیشتر از دامن می‌پوشم.
Diese Stiefel sind _ als meine Schuhe.|teurer/teuer/am teuersten/teure|این چکمه‌ها از کفش‌های من گران‌ترند.
Das ist die _ Lösung.|beste/besser/gut/am besten|این بهترین راه‌حل است.
""",
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(2, 2),
        ),
        topic(
            "welch-dies",
            "Akkusativ welch- و dies-",
            "در فروشگاه بین چند لباس انتخاب می‌کنی: کدام را برمی‌داری و همین یکی را می‌خواهی.",
            "برای پرسیدن انتخاب از welch- استفاده کن و برای اشاره به «همین» از dies-.\n"
            "در Akkusativ فقط مذکر مفرد -en می‌گیرد: welchen Rock، diesen Mantel. مؤنث و خنثی و جمع بدون تغییرند: welche Bluse، dieses Kleid.",
            """
_ Rock nimmst du?|Welchen/Welche/Welches/Welcher|کدام دامن را برمی‌داری؟
Ich nehme _ Mantel.|diesen/dieser/diesem/diese|من این پالتو را برمی‌دارم.
_ Bluse gefällt dir?|Welche/Welchen/Welches/Welcher|کدام بلوز را می‌پسندی؟
Wir kaufen _ Schuhe.|diese/diesen/dieser/dieses|ما این کفش‌ها را می‌خریم.
""",
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(2, 3),
        ),
        topic(
            "farben-adjektiv",
            "رنگ‌ها و صفت خبری",
            "در کلاس هر کس لباس امروزش را توصیف می‌کند: رنگ پیراهن، شلوار و پالتو.",
            "برای توصیف رنگ، رنگ را پس از فعل sein بیاور: Das Hemd ist blau.\n"
            "در این حالت رنگ هیچ پایانی نمی‌گیرد و برای مذکر، مؤنث و جمع یک شکل است.\n"
            "برای پرسیدن رنگ بگو: Welche Farbe hat der Mantel?",
            """
Das Hemd _ blau.|ist/sind/haben/hat|پیراهن آبی است.
Die Stiefel _ schwarz.|sind/ist/hat/haben|چکمه‌ها مشکی هستند.
Welche Farbe _ der Mantel?|hat/haben/ist/sind|پالتو چه رنگی است؟
Das Kleid ist _.|rot/rote/rotes/roten|پیراهن قرمز است.
""",
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(2, 1),
        ),
    ),
}
