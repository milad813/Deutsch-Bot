"""Starten wir A2 — Lektion 8 grammar topics for the grammar hub.

Topics: comparison (Komparativ/Superlativ + als/wie), wishes with
Konjunktiv II (wäre) and adjective endings after ein- (Nominativ).
"""
from .a2_grammar_drills import DRILLS as _SHARED_DRILLS
from .a2_topic_spec import REFERENCE_TABLES as _SHARED_TABLES
from .a2_topic_spec import topic

DRILLS = {
    **_SHARED_DRILLS,
    "comparison": """
Die Australier sind _ als die Deutschen.|glücklicher/glücklich/am glücklichsten/glücklichere|استرالیایی‌ها از آلمانی‌ها شادترند.|پس از als صفت Komparativ با -er می‌آید.
Die Deutschen sind genauso _ wie die Spanier.|glücklich/glücklicher/am glücklichsten/glückliche|آلمانی‌ها دقیقاً به‌اندازهٔ اسپانیایی‌ها شادند.|برای برابری genauso … wie می‌آید و صفت ساده می‌ماند.
Wo sind die Menschen am _?|glücklichsten/glücklicher/glücklich/glücklichste|مردم کجا شادترین‌اند؟|سؤال با am + صفت + sten می‌آید.
Der Winter ist dort _ als bei uns.|wärmer/warm/am wärmsten/wärmere|زمستان آنجا از اینجا گرم‌تر است.|warm در Komparativ اوملاوت می‌گیرد: wärmer.
Mein Kopf ist heute _ als gestern.|besser/gut/am besten/gute|سرم امروز از دیروز بهتر است.|gut صفت بی‌قاعده است: besser.
Im Sommer ist es am _. |wärmsten/wärmer/warm/wärmste|در تابستان هوا گرم‌ترین است.|Superlativ با am و پایان -sten ساخته می‌شود.
Sie ist _ als ihr Bruder.|jünger/jung/am jüngsten/jüngere|او از برادرش جوان‌تر است.|jung در Komparativ اوملاوت می‌گیرد: jünger.
Die Winter sind _ und wärmer.|kürzer/kurz/am kürzesten/kürzere|زمستان‌ها کوتاه‌تر و گرم‌ترند.|kurz در Komparativ اوملاوت می‌گیرد: kürzer.
""",
    "would-wish": """
Wo _ du jetzt am liebsten?|wärst/wäre/wären/wärt|الان بیشتر از همه دوست داشتی کجا باشی؟|برای du شکل wärst می‌آید.
Ich _ jetzt gerne zu Hause.|wäre/wärst/wären/wärt|الان دوست داشتم خانه باشم.|با ich شکل wäre است.
Meine Eltern _ gerne hier.|wären/wäre/wärt/war|پدر و مادرم دوست داشتند اینجا باشند.|فاعل جمع است و شکل wären می‌گیرد.
Ihr _ gerne am Meer.|wärt/wäre/wären/warst|شما دوست داشتید کنار دریا باشید.|با ihr شکل wärt است.
Er _ gerne Arzt.|wäre/wärst/wären/wärt|او دوست داشت پزشک باشد.|با er شکل wäre است.
Wir _ gerne in Dänemark.|wären/wäre/wärt/warst|ما دوست داشتیم در دانمارک باشیم.|با wir شکل wären است.
Sie _ lieber gesund.|wäre/wären/wärt/warst|او ترجیح می‌داد سالم باشد.|برای er/sie مفرد شکل wäre است.
Am liebsten _ ich am Meer.|wäre/wärst/wären/wärt|بیش از همه دوست داشتم کنار دریا باشم.|am liebsten + wäre ترجیح را می‌گوید.
""",
    "adjective-ein": """
Das ist ein _ Tag.|schöner/schön/schönes/schöne|روز قشنگی است.|Tag مذکر است و پس از ein صفت ـer می‌گیرد.
Das ist ein _ Glück.|großes/großer/große/großen|این یک شانس بزرگ است.|Glück خنثی است و صفت ـes می‌گیرد.
Sie ist eine _ Frau.|erfolgreiche/erfolgreich/erfolgreicher/erfolgreiches|او زنی موفق است.|پس از eine صفت ـe می‌گیرد.
Das sind _ Freunde.|gute/guter/gutes/guten|این‌ها دوستان خوبی هستند.|در جمع بدون آرتیکل صفت ـe می‌گیرد.
Das war ein _ Urlaub.|langer/lang/langes/lange|تعطیلات طولانی‌ای بود.|Urlaub مذکر است: ein langer Urlaub.
Das ist ein _ Buch.|interessantes/interessant/interessante/interessanter|این کتاب جالبی است.|Buch خنثی است: ein interessantes Buch.
Ein _ Bad hilft gegen Stress.|heißes/heißer/heiße/heißen|یک حمام گرم علیه استرس کمک می‌کند.|Bad خنثی است: ein heißes Bad.
Sie ist ein _ Mensch.|glücklicher/glücklich/glückliches/glückliche|او انسان خوشحالی است.|Mensch مذکر است: ein glücklicher Mensch.
""",
}

REFERENCE_TABLES = {
    **_SHARED_TABLES,
    "comparison": {
        "headers": ["صفت", "Komparativ", "Superlativ"],
        "rows": [
            ["glücklich", "glücklicher", "am glücklichsten"],
            ["warm", "wärmer", "am wärmsten"],
            ["groß", "größer", "am größten"],
            ["gut", "besser", "am besten"],
            ["gern", "lieber", "am liebsten"],
        ],
        "note_fa": "Komparativ با -er و Superlativ با am …-sten؛ پس از als همیشه Komparativ.",
    },
    "would-wish": {
        "headers": ["ضمیر", "wäre", "آرزو"],
        "rows": [
            ["ich", "wäre", "Ich wäre gerne hier."],
            ["du", "wärst", "Wo wärst du am liebsten?"],
            ["er / sie / es", "wäre", "Er wäre gerne Arzt."],
            ["wir", "wären", "Wir wären gerne zu Hause."],
            ["ihr", "wärt", "Ihr wärt gerne am Meer."],
            ["sie / Sie", "wären", "Sie wären gerne in Spanien."],
        ],
        "note_fa": "wäre شکل Konjunktiv II فعل sein است و آرزوی خلاف واقع را می‌گوید.",
    },
    "adjective-ein": {
        "headers": ["جنس", "الگو", "مثال"],
        "rows": [
            ["مذکر", "ein + صفت + er", "ein schöner Tag"],
            ["خنثی", "ein + صفت + es", "ein großes Glück"],
            ["مؤنث", "eine + صفت + e", "eine gute Idee"],
            ["جمع", "صفت + e", "gute Freunde"],
        ],
        "note_fa": "پس از ein پایان صفت جنس اسم را نشان می‌دهد.",
    },
}

TOPICS = {
    8: (
        topic("comparison", "مقایسه با -er، am …-sten و als/wie",
              "در کلاس آمار شادی کشورها را می‌خوانید و هر کس یک کشور را با دیگری مقایسه می‌کند.",
              "برای مقایسهٔ دو چیز صفت را با -er می‌سازیم و بعد als می‌آوریم: Die Australier sind glücklicher als die Deutschen.\n"
              "برای برابری از (genau)so … wie استفاده کن: Sie sind genauso glücklich wie die Iren. اشتباه رایج، آوردن wie بعد از Komparativ است.\n"
              "برای بالاترین درجه am + صفت + sten می‌آید: am glücklichsten، am wärmsten، am besten. صفت‌های تک‌هجایی often اوملاوت می‌گیرند: warm → wärmer، groß → größer.",
              """
Die Australier sind _ als die Deutschen.|glücklicher/glücklich/am glücklichsten/glücklichere|استرالیایی‌ها از آلمانی‌ها شادترند.
Die Deutschen sind genauso _ wie die Spanier.|glücklich/glücklicher/am glücklichsten/glückliche|آلمانی‌ها دقیقاً به‌اندازهٔ اسپانیایی‌ها شادند.
Wo sind die Menschen am _?|glücklichsten/glücklicher/glücklich/glücklichste|مردم کجا شادترین‌اند؟
Der Winter ist dort _ als bei uns.|wärmer/warm/am wärmsten/wärmere|زمستان آنجا از اینجا گرم‌تر است.
              """, supplement=(8, 2), drills=DRILLS, tables=REFERENCE_TABLES),
        topic("would-wish", "آرزو با wäre (Konjunktiv II)",
              "در برنامهٔ رادیویی از مهمان می‌پرسند الان دوست داشت کجا باشد؛ او از آرزوهایش می‌گوید.",
              "برای آرزو و چیزی که واقعیت نیست از wäre استفاده کن: Ich wäre jetzt gerne in Kanada.\n"
              "صرف: ich wäre، du wärst، er/sie/es wäre، wir wären، ihr wärt، sie/Sie wären. با gerne آرزو و با lieber ترجیح را بگو.\n"
              "پرسش «Wo wärst du jetzt am liebsten?» با am liebsten + wäre جواب داده می‌شود: Am liebsten wäre ich zu Hause. wäre را با war (گذشته) اشتباه نگیر.",
              """
Wo _ du jetzt am liebsten?|wärst/wäre/wären/wärt|الان بیشتر از همه دوست داشتی کجا باشی؟
Ich _ jetzt gerne zu Hause.|wäre/wärst/wären/wärt|الان دوست داشتم خانه باشم.
Meine Eltern _ gerne hier.|wären/wäre/wärt/war|پدر و مادرم دوست داشتند اینجا باشند.
Ihr _ gerne am Meer.|wärt/wäre/wären/warst|شما دوست داشتید کنار دریا باشید.
              """, supplement=(8, 3), drills=DRILLS, tables=REFERENCE_TABLES),
        topic("adjective-ein", "پایان صفت پس از ein",
              "در مقاله‌ای دربارهٔ یک کتاب‌فروش ۹۴ ساله می‌خوانی: ein glücklicher Mensch، ein großes Glück.",
              "وقتی صفت پیش از اسم می‌آید، پایان می‌گیرد. پس از ein در Nominativ: مذکر -er (ein schöner Tag)، خنثی -es (ein großes Glück)، مؤنث -e (eine gute Idee).\n"
              "در جمع بدون آرتیکل صفت ـe می‌گیرد: gute Freunde، schöne Wochen.\n"
              "جنس اسم را از آرتیکل معین یاد بگیر: der Tag، das Glück، die Idee؛ بعد پایان صفت را انتخاب کن.",
              """
Das ist ein _ Tag.|schöner/schön/schönes/schöne|روز قشنگی است.
Das ist ein _ Glück.|großes/großer/große/großen|این یک شانس بزرگ است.
Sie ist eine _ Frau.|erfolgreiche/erfolgreich/erfolgreicher/erfolgreiches|او زنی موفق است.
Das sind _ Freunde.|gute/guter/gutes/guten|این‌ها دوستان خوبی هستند.
              """, supplement=(8, 4), drills=DRILLS, tables=REFERENCE_TABLES),
    ),
}
