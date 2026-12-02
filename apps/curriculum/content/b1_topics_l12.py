"""Grammar-hub topics for Starten wir B1, Lektion 12 — Beste Freunde (KB S.141–153)."""

from .b1_topic_spec import REFERENCE_TABLES as _SHARED_TABLES
from .b1_topic_spec import topic

DRILLS = {
    "b1-l12-jed-akkusativ": """
Ich stehe _ Morgen um sechs auf.|jeden/jede/jedes/jedem|من هر صبح ساعت شش بلند می‌شوم.|Morgen مذکر است و در Akkusativ jeden می‌گیرد.
Der Zug fährt _ Stunde.|jede/jeden/jedes/jeder|قطار هر ساعت حرکت می‌کند.|Stunde مؤنث است: jede Stunde.
Wir fahren _ Wochenende zu meinen Eltern.|jedes/jeden/jede/jedem|ما هر آخر هفته پیش والدینم می‌رویم.|Wochenende خنثی است: jedes Wochenende.
Sie arbeitet _ Nacht in der Klinik.|jede/jeden/jedes/jedem|او هر شب در بیمارستان کار می‌کند.|Nacht مؤنث است: jede Nacht.
""",
    "b1-l12-derselbe": """
Wir sind mit _ Bus zur Universität gefahren.|demselben/derselben/dasselben/dieselben|ما با همان اتوبوس به دانشگاه رفتیم.|Bus مذکر و پس از mit در Dativ: demselben.
Wir haben in _ Stadt gewohnt.|derselben/demselben/dieselben/dasselben|ما در همان شهر زندگی می‌کردیم.|Stadt مؤنث و پس از in در Dativ: derselben.
Sie hatten _ Studium und dieselben Freunde.|dasselbe/denselben/derselben/demselben|آن‌ها همان رشته و همان دوستان را داشتند.|Studium خنثی و در Akkusativ: dasselbe.
Lisa und ich gehen in _ Café.|dasselbe/denselben/derselben/demselben|لیزا و من به همان کافه می‌رویم.|Café خنثی و پس از in در Akkusativ: dasselbe.
""",
    "b1-l12-haben-sein-zu": """
Ich habe noch viele Hefte _ korrigieren.|zu/um/mit/ohne|من هنوز دفترهای زیادی برای تصحیح دارم.|haben + zu + مصدر وظیفه را می‌گوید.
Die Hausaufgaben _ zu machen.|sind/ist/haben/habt|تکالیف باید انجام شوند.|Hausaufgaben جمع است: sind zu machen.
Auf dem Schulhof habt ihr nicht _ rauchen.|zu/um/mit/ohne|در حیاط مدرسه نباید سیگار بکشید.|nicht zu + مصدر ممنوعیت می‌سازد.
Das ist nicht zu _.|entschuldigen/entschuldigt/entschuldigst/entschuldige|این قابل بخشش نیست.|پس از zu مصدر می‌آید: zu entschuldigen.
""",
    "b1-l12-wo-was-da-falls": """
Da ist die Werkstatt, _ die Reparaturen günstig sind.|wo/was/da/falls|این همان کارگاهی است که تعمیراتش ارزان است.|wo به اسم مکان برمی‌گردد و فعل آخر می‌آید.
Das ist alles, _ wir brauchen.|was/wo/das/da|این همه‌چیزی است که لازم داریم.|بعد از alles ضمیر موصولی was می‌آید.
_ wir eine große Gästeliste haben, brauchen wir viel Platz.|Da/Falls/Wo/Was|چون فهرست مهمان‌ها بزرگ است، به فضای زیادی نیاز داریم.|da دلیل را می‌گوید و فعل جملهٔ وابسته آخر است.
_ jemand etwas kaputt macht, wäre das blöd.|Falls/Da/Wo/Was|اگر کسی چیزی را خراب کند، بد می‌شود.|falls شرط را بیان می‌کند.
""",
}

REFERENCE_TABLES = {
    "b1-l12-jed-akkusativ": {
        "headers": ["جنس", "فرم jed-", "با اسم زمان", "مثال"],
        "rows": [
            ["مذکر", "jeden", "jeden Tag / Morgen", "Ich stehe jeden Morgen um sechs auf."],
            ["مؤنث", "jede", "jede Woche / Stunde / Nacht", "Der Zug fährt jede Stunde."],
            ["خنثی", "jedes", "jedes Jahr / Wochenende", "Wir fahren jedes Wochenende zu meinen Eltern."],
            ["جمع", "alle", "alle zwei Wochen", "Alle zwei Wochen gibt es einen Test."],
        ],
        "note_fa": "jed- با اسم زمان مفرد و در Akkusativ می‌آید؛ برای جمع از alle استفاده می‌کنیم.",
    },
    "b1-l12-derselbe": {
        "headers": ["حالت", "مذکر", "مؤنث", "خنثی", "جمع"],
        "rows": [
            ["Nominativ", "derselbe Mann", "dieselbe Frau", "dasselbe Haus", "dieselben Leute"],
            ["Akkusativ", "denselben Mann", "dieselbe Frau", "dasselbe Haus", "dieselben Leute"],
            ["Dativ", "demselben Mann", "derselben Frau", "demselben Haus", "denselben Leuten"],
        ],
        "note_fa": "derselbe یک واژه است: بخش اول مثل آرتیکل معین و بخش دوم مثل صفت بعد از آن صرف می‌شود.",
    },
    "b1-l12-haben-sein-zu": {
        "headers": ["الگو", "معنی", "معادل", "مثال"],
        "rows": [
            ["haben + zu + مصدر", "خودم باید انجام دهم", "müssen", "Ich habe noch viel zu lernen."],
            ["sein + zu + مصدر", "باید انجام شود", "müssen + مجهول", "Die Bücher sind zu kaufen."],
            ["nicht haben + zu", "نباید", "nicht dürfen", "Ihr habt nicht zu rauchen."],
            ["nicht sein + zu", "نباید انجام شود", "nicht dürfen + مجهول", "Das ist nicht zu entschuldigen."],
        ],
        "note_fa": "مصدر با zu در پایان جمله می‌آید و nicht پیش از zu می‌ایستد.",
    },
    "b1-l12-wo-was-da-falls": {
        "headers": ["واژه", "کاربرد", "مرجع", "مثال"],
        "rows": [
            ["wo", "جملهٔ موصولی مکان", "اسم مکان", "die Werkstatt, wo wir arbeiten"],
            ["was", "جملهٔ موصولی شیء", "alles/nichts/etwas/das", "alles, was wir brauchen"],
            ["da", "دلیل (رسمی‌تر از weil)", "جملهٔ اصلی", "Da wir Platz brauchen, feiern wir hier."],
            ["falls", "شرط", "جملهٔ اصلی", "Falls es regnet, bleiben wir drinnen."],
        ],
        "note_fa": "در جملهٔ وابستهٔ wo/was/da/falls فعل صرف‌شده در پایان می‌آید؛ اگر جملهٔ وابسته اول باشد، جملهٔ اصلی با فعل شروع می‌شود.",
    },
}

TOPICS = {
    12: (
        topic(
            "b1-l12-jed-akkusativ",
            "هر روز، هر هفته — jed- در Akkusativ",
            "دیوید در ایمیلش به یوناس از دوران دانشگاه می‌گوید هر روز با همان اتوبوس می‌رفتند و هر آخر هفته بیرون می‌رفتند. در درس هم آدم‌ها از کارهای همیشگی خود می‌گویند: هر صبح، هر هفته، هر سال.",
            "jed- یعنی «هر» و با اسم زمان تکرار منظم را نشان می‌دهد: jeden Tag، jede Woche، jedes Jahr. اسم زمان بدون حرف اضافه در نقش قید زمان و در حالت Akkusativ است.\n"
            "پایان jed- با جنس اسم هماهنگ می‌شود: مذکر jeden Tag، مؤنث jede Woche، خنثی jedes Jahr. برای جمع از alle استفاده می‌کنیم: alle zwei Wochen.\n"
            "اگر حرف اضافه بیاید، حالت را حرف اضافه تعیین می‌کند: an jedem Tag، in jeder Woche، nach jedem Jahr. در این حالت پایان صفت تابع آرتیکل است.\n"
            "«jede Tag» یا «jedes Woche» غلط است؛ پایان را با جنس اسم زمان هماهنگ کن. jed- معنی «هیچ» نمی‌دهد؛ برای نفی از kein استفاده می‌شود: kein Tag، keine Woche.",
            """
Ich stehe _ Tag um sechs auf.|jeden/jede/jedes/jedem|من هر روز ساعت شش بلند می‌شوم.|Tag مذکر است: jeden Tag.
Wir fahren _ Jahr in die Berge.|jedes/jeden/jede/jedem|ما هر سال به کوه می‌رویم.|Jahr خنثی است: jedes Jahr.
Sie bekommt die Zeitschrift _ Woche.|jede/jeden/jedes/jedem|او مجله را هر هفته می‌گیرد.|Woche مؤنث است: jede Woche.
Wir haben _ zwei Wochen einen Test.|alle/jede/jedes/jeden|ما هر دو هفته یک آزمون داریم.|برای جمع از alle استفاده می‌کنیم: alle zwei Wochen.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(12, 1),
        ),
        topic(
            "b1-l12-derselbe",
            "همان و همان — derselbe, dieselbe, dasselbe",
            "دیوید می‌نویسد آن‌ها در دانشگاه همه‌چیز مشترک داشتند: denselben Alltag، dasselbe Studium، dieselben Freunde. دو دوست دیگر هم در همان شهر و همان خیابان زندگی کرده‌اند. برای «دقیقاً همان» از derselbe استفاده می‌کنیم.",
            "derselbe از دو بخش ساخته می‌شود: آرتیکل معین + selb-. بخش اول مثل der/die/das و بخش دوم مثل صفت بعد از آرتیکل معین صرف می‌شود: der + selbe، den + selben، dem + selben.\n"
            "در Nominativ: derselbe Mann، dieselbe Frau، dasselbe Haus، dieselben Leute. در Akkusativ: denselben Mann، dieselbe Frau، dasselbe Haus، dieselben Leute. در Dativ: demselben Mann، derselben Frau، demselben Haus، denselben Leuten.\n"
            "derselbe یعنی شیء واحد و مشخص، ولی der gleiche یعنی دو چیز هم‌نوع: Wir haben denselben Bus genommen یعنی یک اتوبوس، den gleichen Bus یعنی دو اتوبوس هم‌مدل.\n"
            "derselbe یک واژه است و با فاصله نوشته نمی‌شود: «in der selben Stadt» غلط است. بخش دوم را هم صرف کن: demselben، derselben، dieselben.",
            """
Wir hatten _ Alltag und dasselbe Studium.|denselben/demselben/derselben/dieselben|ما همان زندگی روزمره و همان رشته را داشتیم.|Alltag مذکر و در Akkusativ: denselben.
Sie haben in _ Straße gewohnt.|derselben/demselben/dieselben/dasselben|آن‌ها در همان خیابان زندگی می‌کردند.|Straße مؤنث و پس از in در Dativ: derselben.
Wir sind jeden Tag mit _ Bus gefahren.|demselben/derselben/denselben/dasselben|ما هر روز با همان اتوبوس می‌رفتیم.|Bus مذکر و پس از mit در Dativ: demselben.
Lisa und ich treffen immer _ Freunde.|dieselben/denselben/derselben/dasselben|لیزا و من همیشه همان دوستان را می‌بینیم.|Freunde جمع و در Akkusativ: dieselben.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(12, 2),
        ),
        topic(
            "b1-l12-haben-sein-zu",
            "باید انجام شود — haben/sein + zu + مصدر",
            "یوناس معلم است و می‌گوید هنوز دفترهای زیادی برای تصحیح دارد: Ich habe noch viele Hefte zu korrigieren. در مدرسه هم قوانینی هست: Auf dem Schulhof habt ihr nicht zu rauchen. این ساختار وظیفه، ضرورت و ممنوعیت را کوتاه بیان می‌کند.",
            "ساختار haben + zu + مصدر یعنی فاعل خودش باید کاری را انجام دهد: Ich habe noch viele Hefte zu korrigieren = ich muss noch viele Hefte korrigieren. مصدر با zu در پایان جمله می‌آید.\n"
            "ساختار sein + zu + مصدر معنای مجهول و ضرورت دارد؛ فاعل انجام‌دهندهٔ کار نیست: Die Hausaufgaben sind zu machen = die Hausaufgaben müssen gemacht werden. Der Taxifahrer hat die Bremsen zu prüfen.\n"
            "با nicht پیش از zu ممنوعیت بیان می‌شود: Auf dem Schulhof habt ihr nicht zu rauchen = ihr dürft nicht rauchen. Das ist nicht zu entschuldigen = das darf man nicht entschuldigen.\n"
            "برای بازنویسی، haben/sein + zu را با müssen و nicht zu را با nicht dürfen جایگزین کن. ترتیب جمله را نگه دار و zu را حذف نکن: «Das ist nicht entschuldigen» غلط است.",
            """
Ich habe noch zwei Prüfungen _ machen.|zu/um/mit/ohne|من هنوز دو آزمون برای انجام دادن دارم.|haben + zu + مصدر وظیفه را می‌گوید.
Die Bücher _ vor dem Kurs zu kaufen.|sind/ist/haben/habt|کتاب‌ها باید پیش از دوره خریداری شوند.|Bücher جمع است: sind zu kaufen.
Während der Tests sind Handys nicht _ benutzen.|zu/um/mit/ohne|در طول آزمون‌ها نباید از گوشی استفاده کرد.|nicht zu + مصدر ممنوعیت مجهول می‌سازد.
Du hast das nicht zu _.|entscheiden/entscheidet/entscheidest/entschieden|تو حق نداری دربارهٔ این تصمیم بگیری.|پس از zu مصدر می‌آید: zu entscheiden.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(12, 3),
        ),
        topic(
            "b1-l12-wo-was-da-falls",
            "جایی که … و چیزهایی که … — wo/was و da/falls",
            "سه دوست برای مهمانی برنامه می‌ریزند: جایی که می‌شود جشن گرفت، همه‌چیزی که لازم دارند، دلیل انتخاب مکان و شرط‌های مهمانی. جمله‌های وابسته با wo، was، da و falls این اطلاعات را به هم وصل می‌کنند.",
            "wo جملهٔ وابستهٔ مکان می‌سازد و به اسم مکان برمی‌گردد: die Werkstatt, wo die Reparaturen günstig sind. اگر مرجع مکان باشد، wo جای in dem/der/das می‌آید.\n"
            "was بعد از alles، nichts، etwas، viel، wenig و das می‌آید: alles, was wir brauchen. برای شخص از der/die استفاده می‌کنیم: der Kollege, der den Verkauf leitet.\n"
            "da مثل weil دلیل را بیان می‌کند و رسمی‌تر است: Da wir eine große Gästeliste haben, brauchen wir viel Platz. falls شرط را می‌گوید: Falls jemand etwas kaputt macht, wäre das blöd.\n"
            "در همهٔ این جمله‌های وابسته فعل صرف‌شده در پایان می‌آید. اگر جملهٔ وابسته اول بیاید، جملهٔ اصلی بعد از ویرگول با فعل شروع می‌شود: Falls es regnet, bleiben wir drinnen.",
            """
Das ist der Ort, _ wir gefeiert haben.|wo/was/da/falls|این همان جایی است که جشن گرفتیم.|wo به اسم مکان Ort برمی‌گردد.
Es gibt nichts, _ uns fehlt.|was/wo/das/da|چیزی نیست که کم داشته باشیم.|بعد از nichts از was استفاده می‌کنیم.
_ wir viel Platz brauchen, feiern wir im Hof.|Da/Falls/Wo/Was|چون به فضای زیادی نیاز داریم، در حیاط جشن می‌گیریم.|da دلیل را می‌گوید و فعل جملهٔ وابسته آخر است.
_ du Jana siehst, sag Hallo von mir.|Falls/Da/Wo/Was|اگر یانا را دیدی، سلام مرا برسان.|falls شرط را بیان می‌کند و فعل آخر می‌آید.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(12, 4),
        ),
    ),
}

# b1_topic_spec may be imported after this module, so publish tables explicitly.
_SHARED_TABLES.update(REFERENCE_TABLES)
