"""Grammar-hub topics for Lektion 9 — Freie Zeit."""

from .a2_topic_spec import topic

DRILLS = {
    "dann-sequence": """
Um acht kommt ein Krimi. _ kommt eine Talkshow.|Dann/Denn/Danach/Weil|ساعت هشت یک فیلم جنایی می‌آید. بعد یک تاک‌شو پخش می‌شود.|dann ترتیب را نشان می‌دهد و فعل جای دوم می‌آید.
Zuerst esse ich etwas, _ sehe ich die Nachrichten.|dann/denn/wenn/weil|اول چیزی می‌خورم، بعد اخبار را می‌بینم.|dann در جملهٔ دوم جایگاه اول را گرفته و فعل sehe پیش از ich آمده است.
_ kommt eine Serie, dann kommt ein Film.|Zuerst/Dann/Danach/Denn|اول یک سریال می‌آید، بعد یک فیلم.|zuerst آغاز ترتیب را نشان می‌دهد.
Ich komme spät nach Hause, _ schaue ich die Nachrichten.|dann/denn/dass/ob|دیر به خانه می‌آیم، بعد اخبار را می‌بینم.|بعد از dann فعل schaue پیش از فاعل ich می‌آید.
Um zehn läuft eine Show, _ gehen wir ins Bett.|dann/denn/wenn/weil|ساعت ده یک برنامه پخش می‌شود، بعد می‌خوابیم.|ترتیب: dann + فعل gehen + فاعل wir.
""",
    "adjective-accusative": """
Ich sehe einen _ Krimi.|spannenden/spannend/spannendes/spannende|دوست دارم یک فیلم جنایی هیجان‌انگیز ببینم.|Krimi مذکر است و در Akkusativ صفت -en می‌گیرد.
Sie liest ein _ Buch.|interessantes/interessant/interessante/interessanten|او یک کتاب جالب می‌خواند.|Buch خنثی است و صفت -es می‌گیرد.
Wir schauen eine _ Show.|lustige/lustig/lustiges/lustigen|ما یک برنامهٔ کمدی بامزه می‌بینیم.|Show مؤنث است و صفت -e می‌گیرد.
Am Wochenende sehe ich _ Krimis.|spannende/spannend/spannenden/spannendes|آخر هفته فیلم‌های جنایی هیجان‌انگیز می‌بینم.|جمع بدون حرف تعریف صفت -e می‌گیرد.
Er kauft einen extra _ Laptop.|leichten/leicht/leichtes/leichte|او یک لپ‌تاپ فوق‌سبک می‌خرد.|Laptop مذکر و مفعول مستقیم است: einen leichten.
""",
    "adjective-dative": """
Wie wär's mit einem _ Handy?|neuen/neue/neues/neuem|یک گوشی نو چطور؟|بعد از mit در Dativ صفت پایان -en دارد.
Wie wär's mit einer _ Kamera?|guten/gute/gutes/gutem|یک دوربین خوب چطور؟|Kamera مؤنث است: einer guten.
Wie wär's mit einem _ Espresso?|kleinen/klein/kleines/kleinem|یک اسپرسوی کوچک چطور؟|Espresso مذکر است: einem kleinen.
Wie wär's mit _ Schuhen?|neuen/neue/neuem/neuer|کفش‌های نو چطور؟|جمع در Dativ: neuen Schuhen.
Es kommt mit einem _ Smartphone.|tollen/tolle/tolles/tollem|با یک گوشی عالی می‌آید.|Dativ مذکر: einem tollen Smartphone.
""",
    "dative-accusative-gift": """
Ich schenke _ Opa ein Buch.|meinem/meinen/mein/meiner|برای پدربزرگم یک کتاب هدیه می‌گیرم.|شخص در Dativ: meinem Opa.
Ich kaufe _ Mutter ein Kleid.|meiner/meinem/meinen/meine|برای مادرم یک پیراهن می‌خرم.|Mutter مؤنث است: meiner Mutter.
Er zeigt _ Eltern eine App.|seinen/seine/seinem/seiner|او به والدینش یک اپلیکیشن نشان می‌دهد.|Eltern جمع است: seinen Eltern.
Ich gebe _ Kindern die Karten.|den/die/dem/der|من بلیت‌ها را به بچه‌ها می‌دهم.|جمع در Dativ: den Kindern.
Wir schenken _ eine Reise.|ihr/sie/ihm/ihnen|ما به او یک سفر هدیه می‌دهیم.|meiner Mutter → ihr.
""",
}

REFERENCE_TABLES = {
    "dann-sequence": {
        "headers": ["موقعیت", "جملهٔ اول", "جملهٔ دوم با dann"],
        "rows": [
            ["برنامهٔ تلویزیون", "Um acht kommt ein Krimi.", "Dann kommt eine Talkshow."],
            ["کار روزانه", "Zuerst esse ich etwas.", "Dann sehe ich die Nachrichten."],
            ["آخر شب", "Wir sehen den Krimi.", "Dann gehen wir ins Bett."],
        ],
        "note_fa": "پس از dann فعل جای دوم است و فاعل پس از فعل می‌آید.",
    },
    "adjective-accusative": {
        "headers": ["جنس", "حرف تعریف", "پایان صفت"],
        "rows": [
            ["مذکر · den Krimi", "einen", "-en"],
            ["خنثی · das Buch", "ein", "-es"],
            ["مؤنث · die Show", "eine", "-e"],
            ["جمع · die Filme", "—", "-e"],
        ],
        "note_fa": "صفت پیش از اسم مفعول مستقیم پایان می‌گیرد؛ پس از sein بدون پایان است.",
    },
    "adjective-dative": {
        "headers": ["جنس", "mit + Dativ", "مثال"],
        "rows": [
            ["مذکر", "einem + -en", "mit einem neuen Handy"],
            ["خنثی", "einem + -en", "mit einem kleinen Espresso"],
            ["مؤنث", "einer + -en", "mit einer guten Kamera"],
            ["جمع", "— + -en", "mit neuen Schuhen"],
        ],
        "note_fa": "در Dativ پایان صفت همیشه -en است.",
    },
    "dative-accusative-gift": {
        "headers": ["Wem? (Dativ)", "Was? (Akkusativ)", "ضمیر Dativ"],
        "rows": [
            ["meinem Opa", "ein Buch", "ihm"],
            ["meiner Mutter", "ein Kleid", "ihr"],
            ["meinen Kindern", "die Karten", "ihnen"],
            ["seinen Eltern", "eine App", "ihnen"],
        ],
        "note_fa": "ترتیب: شخص در Dativ پیش از چیز در Akkusativ.",
    },
}

TOPICS = {
    9: (
        topic(
            "dann-sequence",
            "ترتیب رویدادها با dann",
            "نیلا و لئو برنامهٔ تلویزیون امشب را مرور می‌کنند: ساعت هشت فیلم، بعد تاک‌شو و آخر شب اخبار.",
            "برای گفتن اینکه بعد از یک برنامه چه چیزی می‌آید از dann استفاده کن: Um acht kommt ein Krimi. Dann kommt eine Talkshow.\n"
            "dann جایگاه اول جملهٔ دوم است؛ پس فعل صرف‌شده جای دوم می‌آید و فاعل بعد از فعل قرار می‌گیرد: Dann kommt eine Talkshow. / Dann sehe ich die Nachrichten.\n"
            "برای شروع ترتیب از zuerst استفاده کن: Zuerst esse ich etwas, dann sehe ich die Nachrichten. «Dann eine Talkshow kommt» غلط است.",
            """
Um acht kommt ein Krimi. _ kommt eine Talkshow.|Dann/Denn/Danach/Weil|ساعت هشت یک فیلم جنایی می‌آید. بعد یک تاک‌شو پخش می‌شود.
Zuerst esse ich etwas, _ sehe ich die Nachrichten.|dann/denn/wenn/weil|اول چیزی می‌خورم، بعد اخبار را می‌بینم.
_ kommt eine Serie, dann kommt ein Film.|Zuerst/Dann/Danach/Denn|اول یک سریال می‌آید، بعد یک فیلم.
Ich komme spät nach Hause, _ schaue ich die Nachrichten.|dann/denn/dass/ob|دیر به خانه می‌آیم، بعد اخبار را می‌بینم.
Um zehn läuft eine Show, _ gehen wir ins Bett.|dann/denn/wenn/weil|ساعت ده یک برنامه پخش می‌شود، بعد می‌خوابیم.
""",
            supplement=(9, 1), drills=DRILLS, tables=REFERENCE_TABLES,
        ),
        topic(
            "adjective-accusative",
            "صفت پیش از اسم در Akkusativ",
            "دو دوست می‌گویند دیشب چه دیده‌اند: یک فیلم جنایی هیجان‌انگیز، یک کتاب جالب یا یک برنامهٔ کمدی بامزه.",
            "وقتی اسم مفعول مستقیم است، حرف تعریف نامعین ein/eine و صفت پیش از اسم می‌آید: einen spannenden Krimi، ein spannendes Buch، eine lustige Show.\n"
            "پایان صفت از جنس اسم پیروی می‌کند: مذکر -en، خنثی -es، مؤنث -e. جمع بدون حرف تعریف -e می‌گیرد: interessante Filme.\n"
            "اگر صفت پس از sein بیاید، بدون پایان است: Der Krimi ist spannend. اشتباه رایج، حذف پایان پیش از اسم است: «einen spannend Krimi» غلط است.",
            """
Ich sehe einen _ Krimi.|spannenden/spannend/spannendes/spannende|دوست دارم یک فیلم جنایی هیجان‌انگیز ببینم.
Sie liest ein _ Buch.|interessantes/interessant/interessante/interessanten|او یک کتاب جالب می‌خواند.
Wir schauen eine _ Show.|lustige/lustig/lustiges/lustigen|ما یک برنامهٔ کمدی بامزه می‌بینیم.
Am Wochenende sehe ich _ Krimis.|spannende/spannend/spannenden/spannendes|آخر هفته فیلم‌های جنایی هیجان‌انگیز می‌بینم.
Er kauft einen extra _ Laptop.|leichten/leicht/leichtes/leichte|او یک لپ‌تاپ فوق‌سبک می‌خرد.
""",
            supplement=(9, 2), drills=DRILLS, tables=REFERENCE_TABLES,
        ),
        topic(
            "adjective-dative",
            "پیشنهاد با Wie wär's mit …؟ و Dativ",
            "لئو برای مهمانش پیشنهاد می‌دهد: قهوه، آب‌پرتقال تازه یا یک بستنی؛ و در فروشگاه یک گوشی نو.",
            "برای پیشنهاد مؤدبانه از Wie wär's mit …? استفاده کن؛ اسم بعد از mit در Dativ است: Wie wär's mit einem neuen Handy?\n"
            "صفت در Dativ همیشه -en می‌گیرد: einem kleinen Espresso، einer guten Kamera، neuen Schuhen. فقط حرف تعریف با جنس هماهنگ می‌شود: einem/einer.\n"
            "پاسخ‌های مؤدبانه: Einen Espresso hätte ich gerne. / Ein Eis wäre nicht schlecht. / Nein, danke, im Moment nicht.",
            """
Wie wär's mit einem _ Handy?|neuen/neue/neues/neuem|یک گوشی نو چطور؟
Wie wär's mit einer _ Kamera?|guten/gute/gutes/gutem|یک دوربین خوب چطور؟
Wie wär's mit einem _ Espresso?|kleinen/klein/kleines/kleinem|یک اسپرسوی کوچک چطور؟
Wie wär's mit _ Schuhen?|neuen/neue/neuem/neuer|کفش‌های نو چطور؟
Es kommt mit einem _ Smartphone.|tollen/tolle/tolles/tollem|با یک گوشی عالی می‌آید.
""",
            supplement=(9, 3), drills=DRILLS, tables=REFERENCE_TABLES,
        ),
        topic(
            "dative-accusative-gift",
            "هدیه: Dativ + Akkusativ",
            "کریسمس نزدیک است و خانواده برای هم هدیه می‌خرند: برای پدربزرگ کتاب، برای مادر پیراهن و برای بچه‌ها بلیت.",
            "فعل‌هایی مثل schenken، kaufen، geben، zeigen و empfehlen دو مفعول می‌گیرند: شخص در Dativ (Wem?) و چیز در Akkusativ (Was?).\n"
            "پایان Dativ: meinem Opa، meiner Mutter، meinen Kindern. اگر شخص تکرار شود، ضمیر Dativ می‌آید: ihm، ihr، ihnen.\n"
            "ترتیب ثابت است: Ich schenke meinem Opa ein Buch. اگر هر دو مفعول ضمیر باشند، Akkusativ پیش از Dativ می‌آید: Ich schenke es ihm.",
            """
Ich schenke _ Opa ein Buch.|meinem/meinen/mein/meiner|برای پدربزرگم یک کتاب هدیه می‌گیرم.
Ich kaufe _ Mutter ein Kleid.|meiner/meinem/meinen/meine|برای مادرم یک پیراهن می‌خرم.
Er zeigt _ Eltern eine App.|seinen/seine/seinem/seiner|او به والدینش یک اپلیکیشن نشان می‌دهد.
Ich gebe _ Kindern die Karten.|den/die/dem/der|من بلیت‌ها را به بچه‌ها می‌دهم.
Wir schenken _ eine Reise.|ihr/sie/ihm/ihnen|ما به او یک سفر هدیه می‌دهیم.
""",
            supplement=(9, 4), drills=DRILLS, tables=REFERENCE_TABLES,
        ),
    ),
}
