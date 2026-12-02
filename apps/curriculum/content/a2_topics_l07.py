"""Grammar-hub topics for Starten wir A2, Lektion 7 — Schule und Beruf (KB S.75–86)."""

from .a2_topic_spec import REFERENCE_TABLES as _SHARED_TABLES
from .a2_topic_spec import topic

DRILLS = {
    "ohne-mit-possessive": """
Er kommt nie ohne _ Koffer.|seinen/seinem/seine/seiner|او هرگز بدون چمدانش نمی‌آید.|ohne + Akkusativ؛ Koffer مذکر است: seinen.
Wir sprechen mit _ Lehrerin über den Kurs.|unserer/unsere/unseren/unserem|با معلممان دربارهٔ دوره حرف می‌زنیم.|mit + Dativ؛ Lehrerin مؤنث است: unserer.
Ohne _ Handy gehe ich nicht aus dem Haus.|mein/meinen/meinem/meine|بدون گوشی‌ام از خانه بیرون نمی‌روم.|ohne + Akkusativ؛ Handy خنثی است: mein.
Sie reist mit _ Freunden um die Welt.|ihren/ihre/ihrem/ihrer|او با دوستانش دور دنیا سفر می‌کند.|mit + Dativ جمع: ihren + Freunden.
""",
    "modal-praeteritum": """
Ich _ im Unterricht nicht singen.|durfte/darf/durftest/gedurft|من در کلاس اجازه نداشتم آواز بخوانم.|گذشتهٔ dürfen با ich: durfte.
Meine Eltern _ nicht, ich sollte studieren.|wollten/wollen/wollte/wolltest|پدر و مادرم نمی‌خواستند، من باید تحصیل می‌کردم.|فاعل جمع wollten می‌گیرد.
_ du als Kind nicht Lehrerin werden?|Wolltest/Wollte/Wollten/Wolltet|در کودکی نمی‌خواستی معلم شوی؟|با du فعل Wolltest می‌شود.
Am Anfang _ ich um sechs aufstehen.|musste/muss/musstest/mussten|اولش باید ساعت شش بلند می‌شدم.|گذشتهٔ müssen با ich: musste.
""",
    "deshalb-wenn-dass": """
Das Büro ist nicht weit, _ nehme ich das Fahrrad.|deshalb/weil/dass/wenn|دفتر دور نیست، به همین دلیل با دوچرخه می‌روم.|deshalb نتیجه را می‌آورد و فعل بعد از آن می‌آید.
Sie hat Interesse an dem Job, _ bewirbt sie sich.|deshalb/weil/dass/wenn|او به این شغل علاقه دارد، به همین دلیل درخواست می‌دهد.|بعد از deshalb: فعل + فاعل.
Kommen Sie zu uns, _ Sie im Team arbeiten möchten.|wenn/deshalb/dass/weil|اگر می‌خواهید در تیم کار کنید پیش ما بیایید.|wenn شرط را می‌آورد و فعل آخر است.
Ich glaube, _ die Arbeit Spaß macht.|dass/wenn/deshalb/weil|فکر می‌کنم کار لذت‌بخش است.|dass بعد از ich glaube می‌آید و فعل آخر است.
""",
}

REFERENCE_TABLES = {
    "ohne-mit-possessive": {
        "headers": ["حالت", "مذکر", "مؤنث", "خنثی", "جمع"],
        "rows": [
            ["ohne + Akkusativ", "ohne meinen Koffer", "ohne meine Tasche", "ohne mein Handy", "ohne meine Kinder"],
            ["mit + Dativ", "mit meinem Koffer", "mit meiner Tasche", "mit meinem Handy", "mit meinen Kindern"],
        ],
        "note_fa": "ohne همیشه Akkusativ و mit همیشه Dativ می‌گیرد؛ پایان ضمیر ملکی را با همان حالت هماهنگ کن.",
    },
    "modal-praeteritum": {
        "headers": ["ضمیر", "können", "müssen", "dürfen", "wollen", "sollen"],
        "rows": [
            ["ich / er / sie", "konnte", "musste", "durfte", "wollte", "sollte"],
            ["du", "konntest", "musstest", "durftest", "wolltest", "solltest"],
            ["wir / sie / Sie", "konnten", "mussten", "durften", "wollten", "sollten"],
            ["ihr", "konntet", "musstet", "durftet", "wolltet", "solltet"],
        ],
        "note_fa": "در Präteritum افعال وجهی، ich و er/sie/es پایانی نمی‌گیرند.",
    },
    "deshalb-wenn-dass": {
        "headers": ["جملهٔ پایه", "حرف ربط", "جملهٔ وابسته/دوم"],
        "rows": [
            ["Maria wohnt in Köln,", "deshalb", "sucht sie einen Job."],
            ["Das Büro ist nicht weit,", "deshalb", "nehme ich das Fahrrad."],
            ["Schreib uns,", "wenn", "du Interesse hast."],
            ["Ich finde es wichtig,", "dass", "meine Arbeit kreativ ist."],
        ],
        "note_fa": "بعد از deshalb فعل دوم است؛ در جملهٔ wenn و dass فعل به پایان می‌رود.",
    },
}

# a2_topic_spec may be imported after this module (a2_topics loads first), so its
# bottom merge would see no tables. Publish them to the shared map explicitly.
_SHARED_TABLES.update(REFERENCE_TABLES)

TOPICS = {
    7: (
        topic(
            "ohne-mit-possessive",
            "ohne + Akkusativ و mit + Dativ با ضمیر ملکی",
            "لنا از زندگی جدیدش می‌گوید: بدون لپ‌تاپ کار نمی‌کند، بدون خانواده به مرخصی نمی‌رود و با همکارانش در تیم کار می‌کند.",
            "حرف اضافهٔ ohne همیشه Akkusativ می‌آورد و mit همیشه Dativ. پایان ضمیر ملکی با همان حالت هماهنگ می‌شود: ohne meinen Laptop، ohne meine Familie، mit meinem Laptop، mit meiner Familie.\n"
            "مذکر در Akkusativ meinen و در Dativ meinem است؛ مؤنث meine/meiner؛ خنثی mein/meinem؛ جمع meine/meinen و اسم هم -n پایانی می‌گیرد. پس اول حرف اضافه را ببین، بعد جنس اسم و بعد پایان درست را انتخاب کن. اشتباه رایج «ohne meinem Laptop» است.",
            """
Ich reise nie ohne _ Laptop.|meinen/meinem/mein/meine|هرگز بدون لپ‌تاپم سفر نمی‌کنم.|ohne + Akkusativ؛ Laptop مذکر است: meinen.
Sie fährt mit _ Mutter nach Spanien.|ihrer/ihre/ihren/ihrem|او با مادرش به اسپانیا می‌رود.|mit + Dativ؛ Mutter مؤنث است: ihrer.
Ohne _ Familie fahre ich nicht in Urlaub.|meine/meiner/meinen/mein|بدون خانواده‌ام به مرخصی نمی‌روم.|ohne + Akkusativ؛ Familie مؤنث است: meine.
Ich arbeite mit _ Kollegen im Team.|meinen/meine/meinem/meiner|با همکارانم در تیم کار می‌کنم.|mit + Dativ جمع: meinen Kollegen.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(7, 1),
        ),
        topic(
            "modal-praeteritum",
            "گذشتهٔ افعال وجهی — konnte، musste، durfte",
            "در برنامهٔ رادیویی شنوندگان از معلم محبوبشان می‌گویند: چه کاری باید می‌کردند، چه کاری اجازه داشتند و چه چیزی می‌توانستند.",
            "برای توانایی، اجبار، اجازه، خواسته و توصیه در گذشته از Präteritum افعال وجهی استفاده می‌کنیم: konnte، musste، durfte، wollte، sollte. فعل وجهی جایگاه دوم را می‌گیرد و مصدر آخر جمله می‌آید.\n"
            "در ich و er/sie/es پایانی نمی‌آید: er konnte. با du پایانی -st می‌آید: du konntest. جمع با -en است: wir mussten. بعد از فعل وجهی هرگز Partizip یا zu نیاور: Wir mussten viel sprechen، نه «viel zu sprechen».",
            """
Wir _ viel sprechen, aber wir durften Fehler machen.|mussten/müssen/musst/musste|باید زیاد حرف می‌زدیم، ولی اجازه داشتیم اشتباه کنیم.|گذشتهٔ müssen با wir: mussten.
Wolltest du als Kind nicht Sängerin _?|werden/wirst/geworden/wurdest|در کودکی نمی‌خواستی خواننده شوی؟|پس از فعل وجهی مصدر می‌آید: werden.
Sie _ sehr gut Klavier spielen.|konnte/kann/konntest/gekonnt|او خیلی خوب می‌توانست پیانو بزند.|konnte + مصدر spielen.
Ich _ als Kind nicht in die Schule gehen.|wollte/will/wolltest/wollen|در کودکی نمی‌خواستم به مدرسه بروم.|گذشتهٔ wollen با ich: wollte.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(7, 2),
        ),
        topic(
            "deshalb-wenn-dass",
            "نتیجه با deshalb، شرط با wenn، نظر با dass",
            "ماریا آگهی استخدام را می‌خواند و برای هر تصمیمش نتیجه را می‌گوید. کیم در مصاحبه شرط‌ها و نظرهایش را بیان می‌کند.",
            "deshalb نتیجه را بیان می‌کند و دو جملهٔ اصلی را وصل می‌کند. بعد از deshalb فعل در جایگاه دوم می‌ماند و فاعل پس از فعل می‌آید: Maria wohnt in Köln, deshalb sucht sie einen Job. / Deshalb arbeite ich hier.\n"
            "wenn شرط را می‌آورد و dass بعد از عبارت‌های نظر مثل Ich finde es wichtig, dass ... می‌آید. در هر دو، فعل صرف‌شده به پایان جملهٔ وابسته می‌رود: Schreib uns, wenn du Interesse hast. / Ich finde es wichtig, dass meine Arbeit kreativ ist. اگر جملهٔ wenn اول بیاید، جملهٔ اصلی با فعل شروع می‌شود: Wenn ich Zeit habe, komme ich.",
            """
Maria wohnt in Köln, _ sucht sie einen Job.|deshalb/weil/dass/wenn|ماریا در کلن زندگی می‌کند، به همین دلیل دنبال کار می‌گردد.|deshalb + فعل + فاعل.
Ich habe Interesse, _ bewerbe ich mich.|deshalb/weil/dass/wenn|علاقه دارم، به همین دلیل درخواست می‌دهم.|deshalb نتیجه را می‌آورد.
Schreib uns, _ du Interesse hast.|wenn/deshalb/dass/weil|اگر علاقه داری برای ما بنویس.|wenn شرط و فعل پایانی.
Ich finde es wichtig, _ meine Arbeit kreativ ist.|dass/wenn/deshalb/weil|برای من مهم است که کارم خلاق باشد.|dass بعد از نظر و فعل پایانی.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(7, 4),
        ),
    ),
}
