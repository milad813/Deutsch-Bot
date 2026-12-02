from .a2_topic_spec import topic


DRILLS = {
    "indirect-w-questions": """
Kannst du mir sagen, was das _?|kostet/kosten/kostest/kostete|می‌توانی بگویی این چقدر هزینه دارد؟|فعل kostet در پایان جملهٔ وابسته می‌آید.
Wissen Sie, _ die Bank tut?|was/wer/wie/wann|می‌دانید بانک چه کار می‌کند؟|با was دربارهٔ «چه چیزی» می‌پرسیم.
Weißt du, wer die Idee _?|hatte/hat/haben/hattest|می‌دانی چه کسی ایده را داشت؟|فعل hatte آخر جملهٔ وابسته است.
Können Sie uns sagen, _ die Bank arbeitet?|wie/was/wer/wo|می‌توانید بگویید بانک چگونه کار می‌کند؟|wie شیوهٔ کار را می‌پرسد.
Weißt du, _ der Kurs beginnt?|wann/warum/woher/wem|می‌دانی کلاس چه زمانی شروع می‌شود؟|wann زمان را می‌پرسد و فعل آخر می‌آید.
""",
    "wem-gehoert": """
Wem _ diese Geldbörse?|gehört/gehören/gehörst/gehörte|این کیف پول مال کیست؟|Geldbörse مفرد است: gehört.
Wem gehören die _?|Schlüssel/Schlüssel gehören/Schlüsseln/Schlüsseles|کلیدها مال کیست؟|با جمع اسم، فعل gehören می‌آید.
Das Handy gehört _.|ihm/ihn/er/ihre|گوشی مال اوست.|gehören با ضمیر Dativ می‌آید: ihm.
Das ist _ Geldbörse.|meine/mein/meinen/meiner|این کیف پول من است.|Geldbörse مؤنث است: meine.
Das sind _ Schlüssel.|meine/mein/meinen/meiner|این‌ها کلیدهای من هستند.|با جمع، meine می‌آید.
""",
    "indirect-ob": """
Ich weiß nicht, _ er Zeit hat.|ob/wenn/dass/weil|نمی‌دانم آیا او وقت دارد.|پرسش بله/خیر با ob نقل می‌شود.
Sie fragt, ob wir die Kosten _.|teilen/teilt/teilst/geteilt|او می‌پرسد آیا هزینه‌ها را تقسیم می‌کنیم.|با wir فعل teilen می‌آید و آخر جمله است.
Ich wollte dich fragen, ob du ein Konto _.|hast/haben/habt/hat|می‌خواستم بپرسم آیا حساب داری.|با du فعل hast می‌آید.
Wir haben gefragt, ob das gut _.|ist/sind/seid/war|پرسیدیم آیا این خوب است.|فعل ist در پایان جملهٔ ob.
Ich bin nicht sicher, ob das eine gute Idee _.|ist/sind/bist/seid|مطمئن نیستم آیا ایدهٔ خوبی است.|جملهٔ ob با فعل ist تمام می‌شود.
""",
    "passive-werden": """
Die E-Mail _ auf dem Laptop geschrieben.|wird/werden/wirst/werdet|ایمیل روی لپ‌تاپ نوشته می‌شود.|فاعل مفرد است: wird + Partizip.
Die E-Mails _ im Postfach gespeichert.|werden/wird/werdet/wirst|ایمیل‌ها در صندوق ذخیره می‌شوند.|فاعل جمع است: werden.
Der Briefkasten wird jeden Tag _.|geleert/leeren/leert/geleeren|صندوق پست هر روز خالی می‌شود.|Partizip فعل leeren برابر geleert است.
Die Briefe werden an alle _.|verteilt/verteilen/verteilst/verteilte|نامه‌ها به همه توزیع می‌شوند.|Partizip فعل verteilen برابر verteilt است.
Die Pakete _ mit dem LKW transportiert.|werden/wird/werdet/wirst|بسته‌ها با کامیون حمل می‌شوند.|فاعل جمع: werden + Partizip.
""",
}

REFERENCE_TABLES = {
    "indirect-w-questions": {
        "headers": ["پرسش مستقیم", "پرسش غیرمستقیم"],
        "rows": [
            ["Was kostet das?", "Kannst du mir sagen, was das kostet?"],
            ["Wer hatte die Idee?", "Weißt du, wer die Idee hatte?"],
            ["Wie arbeitet die Bank?", "Können Sie uns sagen, wie die Bank arbeitet?"],
        ],
        "note_fa": "در جملهٔ وابسته واژهٔ پرسشی اول، بعد فاعل و فعل در پایان می‌آید.",
    },
    "wem-gehoert": {
        "headers": ["شخص", "ضمیر Dativ", "صفت ملکی"],
        "rows": [
            ["ich", "mir", "mein / meine"],
            ["du", "dir", "dein / deine"],
            ["er", "ihm", "sein / seine"],
            ["sie", "ihr", "ihr / ihre"],
            ["wir", "uns", "unser / unsere"],
            ["sie / Sie", "ihnen / Ihnen", "ihr / Ihre"],
        ],
        "note_fa": "بعد از gehören ضمیر Dativ و بعد از sein صفت ملکی می‌آید.",
    },
    "indirect-ob": {
        "headers": ["پرسش بله/خیر", "نقل با ob"],
        "rows": [
            ["Hat er Zeit?", "Ich weiß nicht, ob er Zeit hat."],
            ["Teilen wir die Kosten?", "Sie fragt, ob wir die Kosten teilen."],
            ["Ist das gut?", "Wir haben gefragt, ob das gut ist."],
        ],
        "note_fa": "بعد از ob فاعل و بعد فعل صرف‌شده در پایان می‌آید.",
    },
    "passive-werden": {
        "headers": ["فاعل", "werden", "مثال"],
        "rows": [
            ["ich", "werde", "Ich werde gefragt."],
            ["du", "wirst", "Du wirst gefragt."],
            ["er / sie / es", "wird", "Die E-Mail wird geschrieben."],
            ["wir / sie / Sie", "werden", "Die Briefe werden verteilt."],
            ["ihr", "werdet", "Ihr werdet gefragt."],
        ],
        "note_fa": "Partizip II همیشه در پایان جمله می‌آید و صرف نمی‌شود.",
    },
}

TOPICS = {
    11: (
        topic("indirect-w-questions", "پرسش غیرمستقیم با واژهٔ پرسشی",
              "نیلا و لئو در خیابان دربارهٔ پول حرف می‌زنند و برای پرسیدن قیمت و نظر، مؤدبانه سؤال می‌کنند.",
              "پرسش غیرمستقیم دو بخش دارد: جملهٔ آغازین مثل Können Sie uns sagen? یا Wissen Sie? و بعد جملهٔ وابسته با واژهٔ پرسشی.\nدر جملهٔ وابسته فعل صرف‌شده به پایان می‌رود: Kannst du mir sagen, was das kostet? بین دو بخش کاما می‌آید.\nاگر پاسخ را نشنیدی، اول Wie bitte? بگو و بعد پرسش غیرمستقیم را تکرار کن. در جملهٔ وابسته پرسش وارونه ممنوع است.",
              DRILLS["indirect-w-questions"], supplement=(11, 1), drills=DRILLS),
        topic("wem-gehoert", "مالکیت با Wem gehört ...?",
              "در کلاس وسایل روی میز است و هر کس می‌گوید چه چیزی مال اوست.",
              "برای پرسیدن صاحب یک چیز از Wem gehört ...? استفاده کن. پاسخ کوتاه با ضمیر Dativ می‌آید: Das gehört mir/dir/ihm/ihr/uns/euch/ihnen.\nپاسخ کامل با صفت ملکی و اسم است: Das ist meine Geldbörse. / Das sind meine Schlüssel.\nپایان صفت ملکی را با جنس و شمار اسم هماهنگ کن: mein Konto، meine Karte، meine Schlüssel.",
              DRILLS["wem-gehoert"], supplement=(11, 2), drills=DRILLS),
        topic("indirect-ob", "نقل پرسش بله/خیر با ob",
              "نیلا مطمئن نیست آیا حساب مشترک ایدهٔ خوبی است و می‌خواهد از مشاور بپرسد.",
              "برای نقل یک پرسش بله/خیر از ob استفاده کن: Ich weiß nicht, ob er Zeit hat. فعل صرف‌شده به پایان جمله می‌رود.\nجملهٔ آغازین می‌تواند Ich weiß nicht، Ich möchte wissen، Wir haben gefragt یا Ich wollte dich fragen باشد.\nob و wenn را عوض نکن: ob پرسش بله/خیر را نقل می‌کند و wenn شرط را.",
              DRILLS["indirect-ob"], supplement=(11, 3), drills=DRILLS),
        topic("passive-werden", "مجهول حال با werden + Partizip II",
              "در رادیو توضیح می‌دهند یک ایمیل چه مسیری را طی می‌کند و نامه‌ها چگونه جابه‌جا می‌شوند.",
              "در مجهول حال از werden + Partizip II استفاده کن: Die E-Mail wird geschrieben. مفعول جملهٔ فعال فاعل جملهٔ مجهول می‌شود.\nwerden را صرف کن: ich werde، du wirst، er/sie/es wird، wir werden، ihr werdet، sie/Sie werden. Partizip همیشه آخر می‌آید.\nبا فاعل مفرد wird و با فاعل جمع werden می‌آید: Die E-Mails werden gespeichert. کنشگر را می‌توان با von + Dativ آورد.",
              DRILLS["passive-werden"], supplement=(11, 4), drills=DRILLS),
    ),
}
