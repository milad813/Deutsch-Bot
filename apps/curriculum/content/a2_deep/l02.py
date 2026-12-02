"""Lektion 2 — Gut aussehen (KB S.19–30): Kleidung, Farben, Komparativ, Akkusativ."""

G1 = {
    "title_fa": "رنگ‌ها و لباس — Wie sieht das aus?",
    "title_de": "Farben und Kleidung",
    "situation_fa": "در کلاس همه از لباس امروزشان می‌گویند. یکی می‌گوید پیراهن آبی دارد، دیگری چکمه‌های مشکی؛ و هر کس رنگ محبوبش را هم می‌گوید.",
    "body_fa": "برای توصیف ظاهر، رنگ را پس از فعل sein می‌آوریم: Das Hemd ist blau. / Die Hose ist schwarz. در این حالت رنگ تغییر نمی‌کند و همیشه یک شکل دارد. برای پوشیدن از tragen استفاده می‌کنیم: Ich trage heute einen Pullover. و برای پرسیدن از رنگ: Welche Farbe hat …?",
    "sections": [
        {"title_fa": "رنگ‌ها", "body_fa": "rot (قرمز)، blau (آبی)، grün (سبز)، gelb (زرد)، schwarz (مشکی)، weiß (سفید)، grau (خاکستری)، braun (قهوه‌ای)، rosa (صورتی)، lila (بنفش).\nرنگ پس از sein بدون هیچ پایانی می‌آید: Das Kleid ist rot."},
        {"title_fa": "tragen و لباس‌ها", "body_fa": "Ich trage eine Jeans. / Er trägt einen Mantel.\nلباس‌های پرکاربرد: das Hemd (پیراهن مردانه)، die Hose (شلوار)، der Rock (دامن)، das Kleid (پیراهن زنانه)، der Pullover، der Mantel، die Jacke، der Anzug، die Krawatte، der Stiefel، die Mütze."},
        {"title_fa": "پرسش از ظاهر", "body_fa": "Welche Farbe hat dein Pullover? — Er ist grau.\nWie findest du mein Outfit? — Super! Die Farben passen zusammen.\nدر گفتار روزمره «Der Pullover ist grau» طبیعی‌تر از تکرار اسم است؛ با ضمیر er/sie/es جنس اسم را نگه می‌داریم."},
    ],
    "table": {
        "headers": ["اسم", "رنگ", "جمله"],
        "rows": [
            ["das Hemd", "blau", "Das Hemd ist blau."],
            ["die Hose", "schwarz", "Die Hose ist schwarz."],
            ["der Mantel", "grau", "Der Mantel ist grau."],
            ["der Rock", "rot", "Der Rock ist rot."],
            ["die Mütze", "grün", "Die Mütze ist grün."],
        ],
        "note_fa": "رنگ پس از sein همیشه بدون پایان می‌آید: ist blau، ist rot.",
    },
    "examples": [
        ("Ich trage heute einen blauen Pullover.", "امروز پلی‌ور آبی پوشیده‌ام."),
        ("Das Hemd ist weiß und die Krawatte ist rot.", "پیراهن سفید است و کراوات قرمز."),
        ("Welche Farbe hat dein Mantel? — Er ist grau.", "پالتوی تو چه رنگی است؟ — خاکستری."),
        ("Meine Stiefel sind schwarz.", "چکمه‌های من مشکی هستند."),
        ("Das Kleid ist rosa, aber die Mütze ist lila.", "پیراهن صورتی است، ولی کلاه بافتنی بنفش است."),
        ("Die Farben passen zusammen.", "رنگ‌ها با هم هماهنگ‌اند."),
    ],
    "pitfalls": [
        ("Das Hemd ist blaues.", "Das Hemd ist blau.", "پس از sein رنگ بدون پایان می‌آید."),
        ("Ich trage ein Pullover.", "Ich trage einen Pullover.", "Pullover مذکر است؛ در Akkusativ می‌شود einen Pullover."),
        ("Die Hose ist schwarze.", "Die Hose ist schwarz.", "رنگ پس از sein تغییر نمی‌کند."),
    ],
    "worked": {
        "task_fa": "بگو امروز چه می‌پوشی و رنگش چیست.",
        "de": "Ich trage eine schwarze Hose und ein weißes Hemd.",
        "why_fa": "tragen + لباس با آرتیکل نکره؛ رنگ در این الگو پیش از اسم می‌آید و پایان می‌گیرد.",
    },
    "tip_fa": "هر روز صبح لباس‌هایت را به آلمانی با رنگ نام ببر؛ سه جمله کافی است.",
    "common_error_fa": "رنگ پس از sein بدون پایان است، اما پیش از اسم پایانی می‌گیرد: ist blau — ein blaues Hemd.",
    "words": [
        ("die Kleidung", "پوشاک", "core"),
        ("der Pullover", "پلی‌ور", "core"),
        ("tragen", "پوشیدن؛ حمل کردن", "core"),
        ("das Hemd", "پیراهن مردانه", "core"),
        ("die Hose", "شلوار", "core"),
        ("der Mantel", "پالتو", "core"),
        ("die Mütze", "کلاه بافتنی", "core"),
        ("der Stiefel", "چکمه", "recognition"),
    ],
    "practice": {
        "match": ("Das Hemd ist blau.", "پیراهن آبی است.", ("پیراهن قرمز است.", "شلوار آبی است."), "blau یعنی آبی."),
        "word": ("der Pullover", "پلی‌ور", ("پالتو", "پیراهن"), "der Pullover یعنی پلی‌ور."),
        "choice": ("Die Hose ___ schwarz.", "ist", ("sind", "hat"), "Hose مفرد است: die Hose ist schwarz."),
        "build": ("Ich trage einen Mantel.", "من پالتو می‌پوشم.", "tragen با Akkusativ می‌آید: einen Mantel."),
        "build2": ("Die Mütze ist grün.", "کلاه بافتنی سبز است.", "رنگ پس از sein بدون پایان."),
        "fix": ("Das Hemd ist blaues.", "Das Hemd ist blau.", ("Das Hemd ist ein blaues.", "Das Hemd ist blauen."), "پس از sein رنگ بدون پایان است."),
        "word2": ("شلوار", "die Hose", ("der Rock", "das Kleid"), "die Hose یعنی شلوار."),
        "recall": ("بگو «چکمه‌های من مشکی هستند».", "Meine Stiefel ___ schwarz.", ("sind",), "Stiefel جمع است: sind."),
        "extra_build": ("Welche Farbe hat dein Rock?", "دامن تو چه رنگی است؟", "Welche Farbe hat …? پرسش رنگ است."),
        "transfer": ("Der Anzug ist schwarz.", "کت‌وشلوار مشکی است.", "Anzug مذکر است و با er جایگزین می‌شود."),
    },
    "tts": ("Ich trage heute eine rote Mütze und einen grauen Mantel.", "کلاه و پالتو چه رنگی هستند؟", "کلاه قرمز، پالتو خاکستری", ("کلاه خاکستری، پالتو قرمز", "هر دو مشکی"), "rot یعنی قرمز و grau یعنی خاکستری."),
}

G2 = {
    "title_fa": "مقایسه — teurer، schöner، besser",
    "title_de": "Komparativ: billiger, teurer, besser",
    "situation_fa": "دو دوست در فروشگاه دو شال را مقایسه می‌کنند: کدام ارزان‌تر است، کدام رنگ به‌تری دارد و کدام را بیشتر دوست دارند.",
    "body_fa": "برای مقایسه صفت را با -er به شکل مقایسه‌ای تبدیل می‌کنیم: billig → billiger، schön → schöner، teuer → teurer. مقایسه با als می‌آید: Der Rock ist billiger als die Jacke. چند صفت شکل بی‌قاعده دارند: gut → besser، gern → lieber، viel → mehr. برای «بهترین» از am + -sten استفاده کن: am billigsten.",
    "sections": [
        {"title_fa": "ساخت مقایسه‌ای", "body_fa": "صفت + er + als:\nDer Pullover ist wärmer als das Hemd.\nDie Jacke ist teurer als der Mantel.\nصفت‌هایی که با -e تمام می‌شوند فقط -r می‌گیرند: teuer → teurer، dunkel → dunkler."},
        {"title_fa": "شکل‌های بی‌قاعده", "body_fa": "gut → besser → am besten\ngern → lieber → am liebsten\nviel → mehr → am meisten\nاین سه را جدا حفظ کن؛ قاعدهٔ -er برایشان کار نمی‌کند."},
        {"title_fa": "lieber و am liebsten", "body_fa": "Ich trage lieber Jeans als Röcke. = شلوار جین را بیشتر از دامن می‌پوشم.\nAm liebsten trage ich Schwarz. = از همه بیشتر مشکی می‌پوشم.\nlieber ترجیح است، نه «زیباتر»؛ برای زیبایی از schöner استفاده کن."},
    ],
    "table": {
        "headers": ["صفت", "مقایسه‌ای", "عالی"],
        "rows": [
            ["billig", "billiger", "am billigsten"],
            ["schön", "schöner", "am schönsten"],
            ["gut", "besser", "am besten"],
            ["gern", "lieber", "am liebsten"],
            ["viel", "mehr", "am meisten"],
        ],
        "note_fa": "مقایسه با als می‌آید: besser als، billiger als.",
    },
    "examples": [
        ("Der Rock ist billiger als die Jacke.", "دامن از ژاکت ارزان‌تر است."),
        ("Diese Stiefel sind teurer, aber schöner.", "این چکمه‌ها گران‌ترند، ولی قشنگ‌ترند."),
        ("Ich finde die blaue Mütze besser als die rote.", "کلاه آبی را بهتر از قرمز می‌دانم."),
        ("Mein Bruder trägt lieber Anzüge.", "برادرم کت‌وشلوار را بیشتر ترجیح می‌دهد."),
        ("Am liebsten trage ich Bequemes.", "از همه بیشتر لباس راحت می‌پوشم."),
        ("Im Outlet-Center ist alles am billigsten.", "در اوتلت همه چیز از همه ارزان‌تر است."),
    ],
    "pitfalls": [
        ("Der Rock ist billig als die Jacke.", "Der Rock ist billiger als die Jacke.", "در مقایسه صفت -er می‌گیرد."),
        ("Ich trage lieber als Jeans.", "Ich trage lieber Jeans.", "lieber به تنهایی ترجیح است؛ als فقط در مقایسهٔ صفت می‌آید."),
        ("Das ist mehr gut.", "Das ist besser.", "gut شکل مقایسه‌ای بی‌قاعده دارد: besser."),
    ],
    "worked": {
        "task_fa": "دو شال را مقایسه کن: یکی ارزان‌تر، ولی دیگری قشنگ‌تر است.",
        "de": "Der graue Schal ist billiger, aber der rote ist schöner.",
        "why_fa": "billiger و schöner شکل مقایسه‌ای‌اند؛ وقتی als حذف می‌شود، مقایسه از بافت جمله فهمیده می‌شود.",
    },
    "tip_fa": "برای هر خرید، دو گزینه را با -er و als مقایسه کن؛ این تمرین سه ثانیه‌ای است.",
    "common_error_fa": "als را با wie اشتباه نگیر: besser als = بهتر از؛ so gut wie = به‌خوبیِ.",
    "words": [
        ("billig", "ارزان", "core"),
        ("teuer", "گران", "core"),
        ("schön", "زیبا", "core"),
        ("besser", "بهتر", "core"),
        ("lieber", "بیشتر ترجیح دادن", "core"),
        ("am liebsten", "از همه بیشتر", "core"),
        ("am besten", "از همه بهتر", "recognition"),
        ("bequem", "راحت", "recognition"),
    ],
    "practice": {
        "match": ("Der Rock ist billiger als die Jacke.", "دامن از ژاکت ارزان‌تر است.", ("دامن گران‌تر است.", "ژاکت ارزان‌تر است."), "billiger = ارزان‌تر."),
        "word": ("lieber", "بیشتر ترجیح دادن", ("گران", "زیبا"), "lieber شکل مقایسه‌ای gern است."),
        "choice": ("Der Pullover ist ___ als das Hemd.", "wärmer", ("warm", "wärmste"), "در مقایسه صفت -er می‌گیرد."),
        "build": ("Diese Stiefel sind teurer.", "این چکمه‌ها گران‌ترند.", "teurer شکل مقایسه‌ای teuer است."),
        "build2": ("Ich trage lieber Jeans.", "شلوار جین را بیشتر می‌پوشم.", "lieber ترجیح را نشان می‌دهد."),
        "fix": ("Das ist mehr gut.", "Das ist besser.", ("Das ist guter.", "Das ist am besten als."), "gut → besser."),
        "word2": ("بهتر", "besser", ("lieber", "teuer"), "besser شکل مقایسه‌ای gut است."),
        "recall": ("بگو «از همه بیشتر مشکی می‌پوشم».", "Am liebsten trage ich ___.", ("Schwarz",), "am liebsten + رنگ."),
        "extra_build": ("Die Mütze ist schöner als die Kappe.", "کلاه بافتنی از کلاه لبه‌دار قشنگ‌تر است.", "schöner + als الگوی مقایسه."),
        "transfer": ("Im Outlet ist alles am billigsten.", "در اوتلت همه چیز از همه ارزان‌تر است.", "am billigsten شکل عالی است."),
    },
    "tts": ("Der graue Mantel ist billiger als der schwarze, aber der schwarze ist schöner.", "کدام پالتو ارزان‌تر و کدام قشنگ‌تر است؟", "خاکستری ارزان‌تر، مشکی قشنگ‌تر", ("مشکی ارزان‌تر، خاکستری قشنگ‌تر", "هر دو یکسان"), "billiger و schöner را با هم مقایسه کن."),
}

G3 = {
    "title_fa": "خرید — Welchen Rock nimmst du?",
    "title_de": "Akkusativ: welchen, diesen, einen",
    "situation_fa": "در بوتیک، فروشنده چند دامن نشان می‌دهد. مشتری می‌پرسد کدام را بردارد و در پایان یکی را انتخاب می‌کند و می‌پوشد.",
    "body_fa": "برای پرسیدن «کدام؟» از welch- استفاده می‌کنیم و برای «این» از dies-. وقتی اسم مفعول جمله باشد (Akkusativ)، این واژه‌ها پایان -en می‌گیرند برای مذکر: Welchen Rock nimmst du? — Ich nehme diesen Rock. برای مؤنث welchen/diese و برای خنثی welches/dieses می‌آید. آرتیکل نکرهٔ مذکر هم در Akkusativ به einen تبدیل می‌شود.",
    "sections": [
        {"title_fa": "Akkusativ در سه جنس", "body_fa": "مذکر: den Rock / einen Rock / keinen Rock / welchen Rock / diesen Rock\nمؤنث: die Jacke / eine Jacke / keine Jacke / welche Jacke / diese Jacke\nخنثی: das Kleid / ein Kleid / kein Kleid / welches Kleid / dieses Kleid\nفقط مذکر تغییر می‌کند: der → den."},
        {"title_fa": "Welchen … nimmst du?", "body_fa": "Welchen Pullover nimmst du? — Ich nehme den grauen.\nWelche Hose passt dir? — Diese hier.\nWelches Hemd gefällt dir? — Das weiße.\nدر پاسخ کوتاه، صفت پس از آرتیکل پایانی می‌گیرد: den grauen، das weiße."},
        {"title_fa": "فعل‌های خرید", "body_fa": "nehmen (برداشتن)، kaufen (خریدن)، anprobieren (پرو کردن)، passen (اندازه بودن)، gefallen (خوش آمدن)، kosten (قیمت داشتن).\nWie viel kostet der Rock? — 40 Euro. / Das ist zu teuer. / Ich nehme ihn."},
    ],
    "table": {
        "headers": ["جنس", "Nominativ", "Akkusativ"],
        "rows": [
            ["مذکر", "der Rock", "den Rock"],
            ["مؤنث", "die Jacke", "die Jacke"],
            ["خنثی", "das Kleid", "das Kleid"],
            ["جمع", "die Schuhe", "die Schuhe"],
        ],
        "note_fa": "فقط مذکر مفرد در Akkusativ از der به den تغییر می‌کند.",
    },
    "examples": [
        ("Welchen Rock nimmst du? — Ich nehme diesen.", "کدام دامن را برمی‌داری؟ — این یکی را."),
        ("Ich nehme den grauen Mantel.", "من پالتوی خاکستری را برمی‌دارم."),
        ("Wie viel kostet diese Kette? — 35 Euro.", "این گردنبند چند است؟ — ۳۵ یورو."),
        ("Die Jacke passt mir nicht. Ich brauche eine größere.", "ژاکت اندازه‌ام نیست. بزرگ‌تر لازم دارم."),
        ("Ich probiere das Kleid an.", "پیراهن را پرو می‌کنم."),
        ("Das ist zu teuer. Haben Sie etwas Billigeres?", "این خیلی گران است. چیز ارزان‌تری دارید؟"),
    ],
    "pitfalls": [
        ("Ich nehme der Rock.", "Ich nehme den Rock.", "مفعول مذکر با den می‌آید."),
        ("Welche Rock nimmst du?", "Welchen Rock nimmst du?", "Rock مذکر است و در Akkusativ welchen می‌گیرد."),
        ("Ich nehme ein Rock.", "Ich nehme einen Rock.", "نکرهٔ مذکر در Akkusativ einen است."),
    ],
    "worked": {
        "task_fa": "بگو کدام ژاکت را برمی‌داری (مذکر: Mantel).",
        "de": "Ich nehme den grauen Mantel.",
        "why_fa": "Mantel مفعول مذکر است؛ den + صفت با پایان -en.",
    },
    "tip_fa": "در فروشگاه با انگشت به لباس اشاره کن و بگو: «Ich nehme den/die/das …»؛ جنس را با همان لحظه حفظ کن.",
    "common_error_fa": "فقط مذکر در Akkusativ تغییر می‌کند؛ مؤنث و خنثی همان die/das را نگه می‌دارند.",
    "words": [
        ("nehmen", "برداشتن", "core"),
        ("kaufen", "خریدن", "core"),
        ("einkaufen", "خرید کردن", "core"),
        ("die Boutique", "بوتیک", "core"),
        ("der Laden", "مغازه", "core"),
        ("anprobieren", "پرو کردن", "core"),
        ("passen", "اندازه بودن", "recognition"),
        ("gefallen", "خوش آمدن", "recognition"),
    ],
    "practice": {
        "match": ("Ich nehme den Mantel.", "من پالتو را برمی‌دارم.", ("پالتو را نمی‌خواهم.", "پالتو گران است."), "den نشانهٔ مفعول مذکر است."),
        "word": ("die Boutique", "بوتیک", ("der Laden", "das Kaufhaus"), "die Boutique یعنی بوتیک."),
        "choice": ("Welchen ___ nimmst du?", "Rock", ("Jacke", "Kleid"), "Welchen با اسم مذکر می‌آید."),
        "build": ("Ich nehme einen Rock.", "من یک دامن برمی‌دارم.", "نکرهٔ مذکر در Akkusativ: einen."),
        "build2": ("Wie viel kostet die Kette?", "گردنبند چند است؟", "kosten برای قیمت است."),
        "fix": ("Ich nehme der Rock.", "Ich nehme den Rock.", ("Ich nehme dem Rock.", "Ich nehme die Rock."), "مفعول مذکر den می‌گیرد."),
        "word2": ("مغازه", "der Laden", ("بوتیک", "بازار"), "der Laden یعنی مغازه."),
        "recall": ("بگو «ژاکت اندازه‌ام نیست».", "Die Jacke ___ mir nicht.", ("passt",), "passen mit Dativ: passt mir."),
        "extra_build": ("Ich probiere das Kleid an.", "پیراهن را پرو می‌کنم.", "anprobieren فعل جداشدنی است: probiere … an."),
        "transfer": ("Haben Sie etwas Billigeres?", "چیز ارزان‌تری دارید؟", "صفت مقایسه‌ای با -es پس از etwas."),
    },
    "tts": ("Guten Tag, wie viel kostet der graue Mantel? — 90 Euro. — Das ist zu teuer. Ich nehme den blauen.", "مشتری کدام پالتو را می‌خرد؟", "آبی", ("خاکستری", "هیچ‌کدام"), "در پایان den blauen می‌گوید."),
}

G4 = {
    "title_fa": "در بوتیک — گفت‌وگوی خرید",
    "title_de": "Im Geschäft: Größe, Farbe, Preis",
    "situation_fa": "گردشگر وارد یک بوتیک کوچک می‌شود: سلام می‌کند، اندازه می‌پرسد، یک چیز را پرو می‌کند و در پایان می‌پردازد. فروشنده هم کمک می‌کند.",
    "body_fa": "در فروشگاه سه پرسش کلیدی داری: Wie viel kostet das? (قیمت)، Welche Größe haben Sie? (اندازه)، Haben Sie das in Blau? (رنگ). فروشنده می‌گوید: Das macht 45 Euro. / Die Kasse ist dort. با تشکر و خداحافظی خرید را تمام کن: Ich nehme es. Danke, auf Wiedersehen!",
    "sections": [
        {"title_fa": "اندازه و رنگ", "body_fa": "Welche Größe haben Sie? — Größe 38.\nHaben Sie das in Schwarz? — Ja, hier bitte.\nHaben Sie es eine Nummer größer? — Einen Moment, bitte."},
        {"title_fa": "قیمت و پرداخت", "body_fa": "Wie viel kostet das? — Das kostet 29,95 Euro.\nDas macht zusammen 45 Euro. / Bar oder mit Karte?\nIch zahle mit Karte. / Ich nehme es."},
        {"title_fa": "پاسخ‌های مودبانه", "body_fa": "Kann ich Ihnen helfen? — Ja, gern. / Nein, danke, ich schaue nur.\nDas steht Ihnen gut! = به شما می‌آید.\nDie Kasse ist dort rechts. = صندوق آن طرف سمت راست است."},
    ],
    "table": {
        "headers": ["فروشنده", "مشتری"],
        "rows": [
            ["Kann ich Ihnen helfen?", "Ja, ich suche einen Mantel."],
            ["Welche Größe haben Sie?", "Größe 40."],
            ["Das steht Ihnen gut.", "Wirklich? Ich nehme ihn."],
            ["Das macht 45 Euro.", "Ich zahle mit Karte."],
        ],
        "note_fa": "این چهار تبادل کل خرید را می‌پوشاند: کمک، اندازه، نظر، پرداخت.",
    },
    "examples": [
        ("Kann ich Ihnen helfen? — Ja, ich suche eine Jacke.", "می‌توانم کمکتان کنم؟ — بله، دنبال ژاکت می‌گردم."),
        ("Welche Größe haben Sie? — Ich brauche Größe 40.", "چه اندازه‌ای دارید؟ — اندازهٔ ۴۰ لازم دارم."),
        ("Haben Sie die Hose auch in Grau?", "این شلوار را خاکستری هم دارید؟"),
        ("Das steht Ihnen sehr gut!", "خیلی به شما می‌آید!"),
        ("Das macht zusammen 60 Euro.", "جمعاً می‌شود ۶۰ یورو."),
        ("Ich zahle bar. Danke, auf Wiedersehen!", "نقدی پرداخت می‌کنم. ممنون، خداحافظ!"),
    ],
    "pitfalls": [
        ("Wie viel kostet das Ding?", "Wie viel kostet das?", "برای پرسش قیمت کافی است: Wie viel kostet das?"),
        ("Ich nehme es mit Karte.", "Ich zahle mit Karte.", "پرداخت با zahlen: Ich zahle mit Karte."),
        ("Das passt Ihnen gut.", "Das steht Ihnen gut.", "برای «به شما می‌آید» از stehen استفاده کن: Das steht Ihnen gut."),
    ],
    "worked": {
        "task_fa": "بپرس این ژاکت در اندازهٔ ۴۰ هست یا نه.",
        "de": "Haben Sie die Jacke in Größe 40?",
        "why_fa": "Haben Sie … in Größe …؟ الگوی استاندارد پرسش اندازه است.",
    },
    "tip_fa": "یک خرید واقعی را در سه جمله تمرین کن: اندازه، پرو، پرداخت؛ همین سه جمله در هر فروشگاهی کافی است.",
    "common_error_fa": "stehen برای «به کسی آمدن» لباس است و passen برای «اندازه بودن»؛ هر دو با Dativ می‌آیند.",
    "words": [
        ("die Größe", "اندازه", "core"),
        ("die Boutique", "بوتیک", "core"),
        ("die Farbe", "رنگ", "core"),
        ("die Kasse", "صندوق", "core"),
        ("die Karte", "کارت", "core"),
        ("bar", "نقدی", "core"),
        ("Was kostet das?", "این چند است؟", "core"),
        ("Die Kasse ist dort.", "صندوق آن طرف است.", "recognition"),
        ("Auf Wiedersehen!", "خداحافظ!", "recognition"),
    ],
    "practice": {
        "match": ("Was kostet das?", "این چند است؟", ("کجاست؟", "چه اندازه‌ای دارید؟"), "kosten یعنی قیمت داشتن."),
        "word": ("die Größe", "اندازه", ("رنگ", "قیمت"), "die Größe یعنی اندازه."),
        "choice": ("Ich zahle ___ Karte.", "mit", ("in", "an"), "پرداخت با mit Karte."),
        "build": ("Haben Sie das in Blau?", "این را آبی دارید؟", "in + رنگ الگوی پرسش رنگ است."),
        "build2": ("Das macht zusammen 45 Euro.", "جمعاً می‌شود ۴۵ یورو.", "Das macht … قیمت نهایی است."),
        "fix": ("Das passt Ihnen gut.", "Das steht Ihnen gut.", ("Das kostet Ihnen gut.", "Das hat Ihnen gut."), "برای «به شما می‌آید»: Das steht Ihnen gut."),
        "word2": ("بوتیک", "die Boutique", ("der Laden", "die Kasse"), "die Boutique یعنی بوتیک."),
        "recall": ("بگو «با کارت پرداخت می‌کنم».", "Ich zahle mit ___.", ("Karte",), "mit Karte."),
        "extra_build": ("Kann ich Ihnen helfen?", "می‌توانم کمکتان کنم؟", "پرسش مودبانهٔ فروشنده."),
        "transfer": ("Ich nehme die Hose.", "شلوار را برمی‌دارم.", "مفعول مؤنث بدون تغییر: die Hose."),
    },
    "tts": ("Guten Tag! Wie viel kostet diese Jacke? — 55 Euro. — Haben Sie sie in Größe 40? — Ja, hier. — Danke, ich nehme sie.", "مشتری چه چیزی را خرید؟", "ژاکت اندازهٔ ۴۰", ("شلوار اندازهٔ ۴۵", "پالتو اندازهٔ ۴۰"), "Jacke و Größe 40 در مکالمه آمده."),
}

SUMMARY = {
    "title_fa": "جمع‌بندی Lektion 2 — Gut aussehen",
    "title_de": "Gut aussehen — Wiederholung",
    "situation_fa": "برای مهمانی آماده می‌شوی: رنگ و لباس را توصیف می‌کنی، لباس‌های هم‌کلاسی‌ها را مقایسه می‌کنی و در بوتیک چیزی می‌خری.",
    "body_fa": "این درس چهار ابزار داد: رنگ‌ها با sein، مقایسه با -er/als و besser/lieber، Akkusativ با welch-/dies-/ein-، و گفت‌وگوی بوتیک با اندازه و پرداخت. حالا همین چهار ابزار را در یک موقعیت واقعی به هم وصل کن.",
    "sections": [
        {"title_fa": "۱) رنگ و لباس", "body_fa": "Das Hemd ist blau. Ich trage einen grauen Mantel."},
        {"title_fa": "۲) مقایسه", "body_fa": "billiger als، schöner als، besser، lieber، am liebsten."},
        {"title_fa": "۳) Akkusativ", "body_fa": "Welchen Rock nimmst du? — Den grauen. Ich nehme einen Mantel."},
        {"title_fa": "۴) خرید", "body_fa": "Welche Größe haben Sie? — Das kostet 40 Euro. — Ich zahle mit Karte."},
    ],
    "table": {
        "headers": ["موضوع", "الگو", "مثال", "اشتباه رایج"],
        "rows": [
            ["رنگ", "ist + رنگ", "Das Kleid ist rot.", "Das Kleid ist rote."],
            ["مقایسه", "صفت + er + als", "Der Rock ist billiger als die Jacke.", "Der Rock ist billig als …"],
            ["Akkusativ مذکر", "den / einen", "Ich nehme den Mantel.", "Ich nehme der Mantel."],
            ["پرسش انتخاب", "Welchen/Welche/Welches", "Welchen Rock nimmst du?", "Welche Rock nimmst du?"],
            ["خرید", "kosten / zahlen", "Das kostet 40 Euro.", "Das kostet 40 Euro?"],
        ],
    },
    "examples": [
        ("Ich trage am liebsten Jeans.", "من از همه بیشتر شلوار جین می‌پوشم."),
        ("Der graue Mantel ist teurer als der schwarze.", "پالتوی خاکستری از مشکی گران‌تر است."),
        ("Welchen Pullover nimmst du? — Ich nehme den blauen.", "کدام پلی‌ور را برمی‌داری؟ — آبی را."),
        ("Das steht Ihnen gut!", "به شما می‌آید!"),
        ("Ich zahle mit Karte. Auf Wiedersehen!", "با کارت پرداخت می‌کنم. خداحافظ!"),
    ],
    "pitfalls": [
        ("Ich nehme der Rock.", "Ich nehme den Rock.", "مفعول مذکر den می‌گیرد."),
        ("Das Hemd ist blaues.", "Das Hemd ist blau.", "رنگ پس از sein بدون پایان."),
        ("Das ist mehr gut.", "Das ist besser.", "gut شکل مقایسه‌ای بی‌قاعده دارد."),
    ],
    "tip_fa": "برای فردا یک لباس انتخاب کن و سه جمله بگو: رنگش، مقایسه‌اش با لباس دیگر و این که از کجا می‌خری.",
    "common_error_fa": "در Akkusativ فقط مذکر مفرد تغییر می‌کند؛ مؤنث و خنثی همان die/das را نگه می‌دارند.",
    "practice": [
        {"kind": "order", "de": "Der Rock ist billiger als die Jacke.", "fa": "دامن از ژاکت ارزان‌تر است.", "note": "billiger + als."},
        {"kind": "option", "question": "«Welchen Rock nimmst du?» یعنی چه؟", "answer": "کدام دامن را برمی‌داری؟", "wrong": ["دامن گران است.", "دامن کجاست؟"], "note": "Welchen برای انتخاب مفعول مذکر است."},
        {"kind": "option", "question": "جای خالی: «Ich nehme ___ Mantel.»", "answer": "den", "wrong": ["der", "dem"], "note": "مفعول مذکر den.", "template": "Ich nehme ___ Mantel."},
        {"kind": "option", "question": "«Das Kleid ist rot» چه می‌گوید؟", "answer": "پیراهن قرمز است.", "wrong": ["پیراهن نو است.", "پیراهن گران است."], "note": "rot = قرمز."},
        {"kind": "order", "de": "Ich trage lieber Jeans.", "fa": "شلوار جین را بیشتر می‌پوشم.", "note": "lieber ترجیح است."},
        {"kind": "skill", "question": "کدام جمله برای خرید درست است؟", "answer": "Wie viel kostet das?", "wrong": ["Wie viel kostet das Ding?", "Was machen Sie?"], "note": "پرسش قیمت: Wie viel kostet das?", "lang": "de"},
        {"kind": "order", "de": "Das steht Ihnen gut.", "fa": "به شما می‌آید.", "note": "stehen für Kleidung."},
        {"kind": "option", "question": "«Haben Sie das in Blau?» چه می‌پرسد؟", "answer": "این را آبی دارید؟", "wrong": ["این چند است؟", "چه اندازه‌ای دارید؟"], "note": "in + Farbe."},
    ],
}

EXTRA_READING = {
    "title_fa": "متن کوتاه: خرید آخر هفته",
    "text_de": (
        "Samstag im Outlet\n"
        "Lisa geht am Samstag ins Outlet-Center. Sie sucht eine Jacke. Die schwarze Jacke ist schön, "
        "aber zu teuer. Die graue ist billiger und sie braucht nur eine Jacke. "
        "Lisa sagt: «Ich nehme die graue in Größe 38.» Sie zahlt bar und ist glücklich. "
        "Am Abend zeigt sie die Jacke ihrer Freundin: «Das steht mir gut, oder?»"
    ),
    "text_fa": "شنبه در اوتلت — لیزا شنبه به اوتلت می‌رود. او دنبال ژاکت است. ژاکت مشکی قشنگ است، ولی خیلی گران. خاکستری ارزان‌تر است و او فقط یک ژاکت لازم دارد. لیزا می‌گوید: «خاکستری را در اندازهٔ ۳۸ برمی‌دارم.» نقدی پرداخت می‌کند و خوشحال است. شب ژاکت را به دوستش نشان می‌دهد: «به من می‌آید، نه؟»",
    "gist_question": "این متن دربارهٔ چیست؟",
    "gist_answer": "خرید ژاکت در اوتلت",
    "gist_wrong": ["سفر به برلین", "پختن شام"],
    "gist_note": "متن دربارهٔ خرید لیزا است.",
    "detail_question": "لیزا کدام ژاکت را می‌خرد؟",
    "detail_answer": "خاکستری، اندازهٔ ۳۸",
    "detail_wrong": ["مشکی، اندازهٔ ۴۰", "قرمز، اندازهٔ ۳۸"],
    "detail_note": "در متن آمده: die graue in Größe 38.",
}

LESSON = {"goals": [G1, G2, G3, G4], "summary": SUMMARY, "extra_reading": EXTRA_READING}

