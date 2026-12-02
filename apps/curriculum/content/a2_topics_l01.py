"""Grammar-hub topics for Starten wir A2, Lektion 1 — Deutsch global (KB S.9–18)."""

from .a2_topic_spec import REFERENCE_TABLES as _SHARED_TABLES
from .a2_topic_spec import topic

DRILLS = {
    "dative-mit-bei": """
Sie fährt mit _ Fahrrad zum Kurs.|einem/einen/eine/einer|او با یک دوچرخه به کلاس می‌رود.|آرتیکل نامعین مذکر و خنثی در Dativ یکسان است: einem.
Ich wohne bei _ Freund in Köln.|einem/einen/einer/eines|من پیش یک دوست در کلن زندگی می‌کنم.|bei همیشه Dativ می‌گیرد: bei einem Freund.
Wir sprechen mit _ Lehrerin über den Kurs.|der/die/den/dem|ما با معلم دربارهٔ دوره حرف می‌زنیم.|مؤنث معرفه در Dativ به der تبدیل می‌شود.
Juan arbeitet bei _ Firma in Berlin.|einer/eine/einen/einem|خوان در یک شرکت در برلین کار می‌کند.|Firma مؤنث است؛ bei + Dativ: einer.
""",
    "perfect-haben-sein": """
Du _ die E-Mail schon ausgedruckt.|hast/habe/haben/habt|تو ایمیل را از قبل چاپ کرده‌ای.|فاعل du فعل کمکی hast می‌گیرد.
Die Kinder _ um sieben aufgestanden.|sind/ist/haben/hat|بچه‌ها ساعت هفت از خواب بلند شدند.|aufstehen با sein می‌آید و جمع sind می‌گیرد.
Wir haben Kaffee _ und Kuchen gegessen.|getrunken/trinken/getrinkt/trinkte|ما قهوه نوشیدیم و کیک خوردیم.|Partizip فعل trinken برابر getrunken است.
Ich habe meine Mutter _.|angerufen/anrufen/gerufen an/angeruft|به مادرم زنگ زدم.|anrufen جداشدنی است: an + ge + rufen.
""",
    "seit-dative": """
Juan ist seit drei _ in Berlin.|Jahren/Jahre/Jahrs/Jahrn|خوان سه سال است در برلین است.|اسم جمع پس از seit در Dativ -n می‌گیرد: Jahren.
Ich arbeite seit _ Monat hier.|einem/einen/eine/einer|یک ماه است اینجا کار می‌کنم.|Monat مذکر است؛ Dativ: einem.
Wir lernen seit zwei _ zusammen.|Monaten/Monate/Monats/Monat|دو ماه است با هم یاد می‌گیریم.|جمع Monate در Dativ به Monaten تبدیل می‌شود.
Sie ist seit _ Tag in Rom.|einem/einen/eine/einer|یک روز است در رم است.|Tag مذکر است؛ seit einem Tag.
""",
    "weil-clause": """
Er kommt heute nicht, weil er arbeiten _.|muss/müssen/musst/müsste|او امروز نمی‌آید چون باید کار کند.|فعل muss در جملهٔ وابسته به پایان می‌رود.
Ich lerne Deutsch, weil ich die Kultur _.|mag/mögen/magst/mögt|آلمانی می‌خوانم چون فرهنگش را دوست دارم.|با فاعل ich صورت mag می‌آید و آخر جمله می‌نشیند.
Wir bleiben hier, weil es draußen kalt _.|ist/seid/sind/bist|اینجا می‌مانیم چون بیرون سرد است.|فاعل es صورت ist می‌گیرد.
Weil ich die Sprache _, gehe ich jeden Tag in den Kurs.|brauche/brauchen/gebraucht/brauchst|چون به زبان نیاز دارم، هر روز به کلاس می‌روم.|جملهٔ weil اول آمده و جملهٔ اصلی بعد از ویرگول با فعل شروع می‌شود.
""",
}

REFERENCE_TABLES = {
    "dative-mit-bei": {
        "headers": ["عبارت", "جنس اسم", "الگو"],
        "rows": [
            ["mit dem Bus", "مذکر · der Bus", "mit + dem"],
            ["mit der Bahn", "مؤنث · die Bahn", "mit + der"],
            ["mit dem Taxi", "خنثی · das Taxi", "mit + dem"],
            ["mit den Kindern", "جمع · die Kinder", "mit + den + n"],
            ["bei der Gastfamilie", "مؤنث · die Gastfamilie", "bei + der"],
        ],
        "note_fa": "mit و bei همیشه Dativ می‌گیرند؛ در جمع، اسم معمولاً یک -n پایانی هم می‌گیرد.",
    },
    "perfect-haben-sein": {
        "headers": ["مصدر", "Partizip II", "فعل کمکی"],
        "rows": [
            ["abholen", "abgeholt", "haben"],
            ["einkaufen", "eingekauft", "haben"],
            ["anrufen", "angerufen", "haben"],
            ["aufstehen", "aufgestanden", "sein"],
            ["kommen", "gekommen", "sein"],
        ],
        "note_fa": "Partizip در پایان جمله می‌آید؛ فعل حرکت و تغییر وضعیت با sein صرف می‌شود.",
    },
    "seit-dative": {
        "headers": ["مدت", "شکل در Dativ", "مثال"],
        "rows": [
            ["ein Jahr", "einem Jahr", "seit einem Jahr"],
            ["eine Woche", "einer Woche", "seit einer Woche"],
            ["ein Monat", "einem Monat", "seit einem Monat"],
            ["zwei Jahre", "zwei Jahren", "seit zwei Jahren"],
            ["drei Tage", "drei Tagen", "seit drei Tagen"],
        ],
        "note_fa": "seit مدت ادامه‌دار تا حالا را می‌سازد؛ vor همان مدت را در گذشته نشان می‌دهد.",
    },
    "weil-clause": {
        "headers": ["جملهٔ پایه", "حرف ربط", "جملهٔ وابسته"],
        "rows": [
            ["Ich lerne Deutsch,", "weil", "ich mit den Patienten sprechen muss."],
            ["Sie bleibt in Berlin,", "weil", "die Stadt interessant ist."],
            ["Er kommt nicht,", "weil", "er heute arbeiten muss."],
            ["Wir lernen zusammen,", "weil", "das mehr Spaß macht."],
        ],
        "note_fa": "در جملهٔ weil فعل صرف‌شده همیشه در پایان می‌آید.",
    },
}

# a2_topic_spec may be imported after this module (a2_topics loads first), so its
# bottom merge would see no tables. Publish them to the shared map explicitly.
_SHARED_TABLES.update(REFERENCE_TABLES)

TOPICS = {
    1: (
        topic(
            "dative-mit-bei",
            "Dativ پس از mit و bei",
            "در کافهٔ نزدیک مدرسه، نیلا از مسیر رفت‌وآمد و خانوادهٔ میزبانش می‌گوید. هر جمله پاسخ یک پرسش «با چه کسی؟» یا «پیش چه کسی؟» است.",
            "حرف اضافه‌های mit و bei همیشه اسم را به Dativ می‌برند. آرتیکل معرفه این‌گونه عوض می‌شود: der و das به dem، die به der و جمع die به den تبدیل می‌شود.\n"
            "mit برای همراهی و وسیله به‌کار می‌رود: mit dem Bus، mit der Bahn، mit einem Fahrrad. bei یعنی «پیشِ» کسی یا «نزدِ» جایی: bei der Gastfamilie، bei einem Freund. در جمع، اسم پس از den معمولاً یک -n پایانی هم می‌گیرد: mit den Kindern.",
            """
Ich fahre mit _ Bus zur Arbeit.|dem/den/der/die|با اتوبوس به سر کار می‌روم.|Bus مذکر است؛ mit + Dativ: dem.
Nila wohnt bei _ Gastfamilie.|der/die/den/dem|نیلا پیش خانوادهٔ میزبان زندگی می‌کند.|Gastfamilie مؤنث است؛ bei + Dativ: der.
Wir fahren mit _ Taxi ins Zentrum.|dem/den/der/das|با تاکسی به مرکز شهر می‌رویم.|Taxi خنثی است؛ mit + Dativ: dem.
Er spielt mit _ Kindern im Park.|den/dem/der/die|او در پارک با بچه‌ها بازی می‌کند.|جمع در Dativ: den + Kindern.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(1, 1),
        ),
        topic(
            "perfect-haben-sein",
            "گذشتهٔ نزدیک با haben و sein",
            "دو هم‌کلاس دربارهٔ دیروز حرف می‌زنند: چه کسی بچه‌ها را آورده، چه چیزی خریده و چه کسی به آفریقا رفته است.",
            "برای کار تمام‌شده در گذشته از Perfekt استفاده می‌کنیم: فعل کمکی haben یا sein در جایگاه دوم و Partizip II در پایان جمله. مثال: Ich habe die Kinder abgeholt. و Peter ist 1982 nach Afrika gefahren.\n"
            "بیشتر فعل‌ها با haben می‌آیند. فعل‌های حرکت و تغییر وضعیت مانند aufstehen، kommen، fahren و gehen با sein صرف می‌شوند. فعل جداشدنی ge را بین پیشوند و ریشه می‌گیرد: abholen → abgeholt، einkaufen → eingekauft، anrufen → angerufen.",
            """
Ich _ die Kinder um zwölf abgeholt.|habe/hast/hat/haben|من بچه‌ها را ساعت دوازده آوردم.|فاعل ich صورت habe می‌گیرد.
Gisela hat für die Familie _.|eingekauft/einkaufen/gekauft ein/geeinkauft|گیزلا برای خانواده خرید کرده است.|einkaufen جداشدنی است: eingekauft.
Peter _ 1982 nach Afrika gefahren.|ist/hat/sind/haben|پیتر در ۱۹۸۲ به آفریقا رفت.|fahren با sein می‌آید: ist gefahren.
Sie hat zwei Kinder _.|bekommen/bekam/bekommst/gebekommen|او دو فرزند به دنیا آورده است.|Partizip فعل bekommen بدون ge است: bekommen.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(1, 2),
        ),
        topic(
            "seit-dative",
            "مدت با seit و Dativ",
            "در دفتر دورهٔ زبان، مسئول ثبت‌نام از مدت اقامت و مدت کار هر زبان‌آموز می‌پرسد و هر کس با seit پاسخ می‌دهد.",
            "برای مدتی که از گذشته شروع شده و هنوز ادامه دارد از seit استفاده می‌کنیم. پرسش آن Seit wann ...? است. اسم پس از seit در حالت Dativ می‌آید: seit einem Jahr، seit einer Woche، seit zwei Jahren.\n"
            "مذکر و خنثی einem می‌گیرند و مؤنث einer. در جمع، اسم -n پایانی هم می‌گیرد: seit drei Tagen، seit zwei Monaten، seit fünf Jahren. seit را با vor اشتباه نگیر: seit drei Jahren یعنی سه سال است، ولی vor drei Jahren یعنی سه سال پیش.",
            """
Ich wohne _ drei Jahren in Berlin.|seit/vor/für/ab|سه سال است در برلین زندگی می‌کنم.|مدت ادامه‌دار با seit + Dativ می‌آید.
Seit _ Jahr besucht Juan einen Sprachkurs.|einem/einen/ein/einer|یک سال است خوان در دورهٔ زبان شرکت می‌کند.|Jahr خنثی است؛ Dativ: einem.
Fabiana arbeitet seit _ Woche in der Firma.|einer/eine/einen/einem|یک هفته است فابیانا در شرکت کار می‌کند.|Woche مؤنث است؛ Dativ: einer.
Seit wann lernst du Deutsch? — _ zwei Jahren.|Seit/Vor/Für/In|از چه زمانی آلمانی می‌خوانی؟ — دو سال است.|پاسخ به Seit wann با seit شروع می‌شود.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(1, 3),
        ),
        topic(
            "weil-clause",
            "دلیل با weil و جای فعل",
            "در کلاس هر کس می‌گوید چرا آلمانی می‌خواند یا چرا در برلین می‌ماند. دلیل‌ها همه با weil گفته می‌شوند.",
            "برای پرسیدن دلیل از Warum? استفاده می‌کنیم و برای پاسخ از weil. weil جملهٔ وابسته می‌سازد، پس فعل صرف‌شده از جایگاه دوم به پایان جمله می‌رود: Ich lerne Deutsch, weil ich mit den Patienten sprechen muss.\n"
            "ترتیب درونی جملهٔ وابسته چنین است: weil + فاعل + بقیهٔ جمله + فعل. اگر جملهٔ weil اول بیاید، جملهٔ اصلی بعد از ویرگول با فعل شروع می‌شود: Weil ich die Sprache brauche, gehe ich jeden Tag in den Kurs. حرف ربط denn دلیل را می‌گوید، ولی ترتیب عادی جمله را نگه می‌دارد.",
            """
Ich lerne Deutsch, _ ich mit den Patienten sprechen muss.|weil/denn/und/oder|آلمانی می‌خوانم چون باید با بیماران حرف بزنم.|با weil فعل muss به پایان جمله می‌رود.
Sie bleibt in Berlin, weil die Stadt interessant _.|ist/bin/bist/sind|او در برلین می‌ماند چون شهر جالب است.|فعل ist در پایان جملهٔ وابسته است.
Ich besuche den Kurs, weil ich die Sprache _.|brauche/brauchen/brauchst/gebraucht|در دوره شرکت می‌کنم چون به زبان نیاز دارم.|با فاعل ich صورت brauche می‌آید.
Warum lernst du Deutsch? — _ meine Familie in Deutschland lebt.|Weil/Denn/Dass/Ob|چرا آلمانی می‌خوانی؟ — چون خانواده‌ام در آلمان زندگی می‌کند.|پاسخ کوتاه با weil شروع می‌شود و فعل آخر می‌ماند.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(1, 4),
        ),
    ),
}
