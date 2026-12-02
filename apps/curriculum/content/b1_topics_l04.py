"""Grammar-hub topics for Starten wir B1, Lektion 4 — Wetter, Sport und Extreme."""

from .b1_topic_spec import topic

DRILLS = {
    "b1-l04-um-zu-ueber": """
Wir sind in einen Parkour-Club eingetreten, _ zu klettern und zu springen.|um/damit/zu/über|ما در یک باشگاه پارکور عضو شدیم تا کوهنوردی و پرش کنیم.|um + ... + zu + مصدر هدف را نشان می‌دهد.
Sie steht früh auf, _ fünf Kilometer zu joggen.|um/damit/zu/über|او زود بیدار می‌شود تا پنج کیلومتر بدود.|پس از ویرگول um و در پایان zu + مصدر می‌آید.
Man muss regelmäßig trainieren, _ sich nicht zu verletzen.|um/damit/zu/über|آدم باید منظم تمرین کند تا آسیب نبیند.|nicht پیش از عبارت بازتابی می‌آید: um sich nicht zu verletzen.
Ich warte _ zwei Stunden auf den Bus.|über/um/zu/damit|بیش از دو ساعت است که منتظر اتوبوس هستم.|über به معنی «بیش از» مدت: über zwei Stunden.
""",
    "b1-l04-damit": """
Sie macht Notizen, _ der Arzt im Krankenhaus informiert ist.|damit/um/zu/dass|او یادداشت می‌نویسد تا پزشک بیمارستان در جریان باشد.|فعل ist در پایان جملهٔ damit می‌آید.
Die Kleidung sollte locker sein, _ du dich gut bewegen kannst.|damit/um/zu/über|لباس باید گشاد باشد تا بتوانی خوب حرکت کنی.|damit + فاعل + ... + فعل صرف‌شده در پایان.
Der Wecker klingelt zweimal, _ Patrizia nicht zu spät aufwacht.|damit/um/zu/über|ساعت دو بار زنگ می‌زند تا پاتریتسیا دیر بیدار نشود.|هدف با فاعل متفاوت: damit Patrizia ... aufwacht.
Ich gehe leise in die Wache, _ ich die Kollegen nicht wecke.|damit/um/zu/über|آرام وارد بخش می‌شوم تا همکاران را بیدار نکنم.|damit + ich + ... + wecke در پایان.
""",
    "b1-l04-passiv-von": """
Das Auto wird von Martin regelmäßig _.|überprüft/überprüfen/überprüfte/überprüftet|خودرو به‌طور منظم از سوی مارتین بررسی می‌شود.|Partizip II در پایان جملهٔ مجهول: überprüft.
Wir werden von einer Kollegin zum Abendessen _.|eingeladen/einladen/einladet/einlud|ما از سوی یک همکار به شام دعوت می‌شویم.|Partizip II فعل جداشدنی: eingeladen.
Die Patienten werden von der Notärztin _.|untersucht/untersuchen/untersuchst/untersuchtet|بیماران از سوی پزشک اورژانس معاینه می‌شوند.|جمع werden و Partizip untersucht در پایان.
Die Wettbewerbe werden von den Organisatoren ernst _.|genommen/nehmen/nahm/nehmt|مسابقه‌ها از سوی برگزارکنندگان جدی گرفته می‌شوند.|Partizip II nehmen برابر genommen است.
""",
    "b1-l04-wortbildung-adjektiv": """
Im Herbst ist es oft _.|neblig/neblisch/neblos/nebelbar|در پاییز اغلب هوا مه‌آلود است.|Nebel + -ig → neblig.
Die Suppe ist _, man kann sie essen.|essbar/esslich/esslos/essigkeit|سوپ قابل خوردن است.|essen + -bar → essbar یعنی قابل خوردن.
Sie grüßt immer _.|freundlich/freundig/freundlos/freundbar|او همیشه مهربان سلام می‌کند.|Freund + -lich → freundlich.
Ohne Arbeit ist er _.|arbeitslos/arbeitsbar/arbeitslich/arbeitsig|او بدون کار است.|Arbeit + -los → arbeitslos یعنی بدون کار.
""",
}

REFERENCE_TABLES = {
    "b1-l04-um-zu-ueber": {
        "headers": ["جملهٔ اصلی", "um … zu + مصدر", "هدف"],
        "rows": [
            ["Ich trainiere jeden Tag,", "um fit zu bleiben.", "آماده ماندن"],
            ["Wir sind in den Club eingetreten,", "um zu klettern und zu springen.", "کوهنوردی و پرش"],
            ["Man braucht gute Schuhe,", "um nicht abzurutschen.", "آسیب ندیدن"],
            ["Lauftraining ist sinnvoll,", "um eine gute Kondition zu bekommen.", "بهبود آمادگی"],
            ["Sie steht früh auf,", "um fünf Kilometer zu joggen.", "دویدن پنج کیلومتر"],
        ],
        "note_fa": "فاعل در جملهٔ um … zu تکرار نمی‌شود؛ مصدر با zu همیشه در پایان جمله می‌آید. über به معنی «بیش از» است: über drei Stunden.",
    },
    "b1-l04-damit": {
        "headers": ["جملهٔ اصلی", "damit + فاعل", "فعل در پایان"],
        "rows": [
            ["Der Wecker klingelt zweimal,", "damit Patrizia", "nicht zu spät aufwacht."],
            ["Sie geht leise in die Wache,", "damit sie", "die Kollegen nicht weckt."],
            ["Die Sirene ist laut,", "damit die Autofahrer", "uns hören."],
            ["Ich rufe den Notruf an,", "damit ein Notarzt", "kommt."],
            ["Sie macht Notizen,", "damit der Arzt", "informiert ist."],
        ],
        "note_fa": "در جملهٔ damit فاعل ذکر می‌شود و فعل صرف‌شده در پایان می‌آید؛ برای فاعل‌های متفاوت فقط damit درست است.",
    },
    "b1-l04-passiv-von": {
        "headers": ["جملهٔ فعال", "جملهٔ مجهول", "عامل"],
        "rows": [
            ["Der Trainer fordert das Team.", "Das Team wird von dem Trainer gefordert.", "von dem Trainer"],
            ["Die Organisatoren laden das Team ein.", "Das Team wird von den Organisatoren eingeladen.", "von den Organisatoren"],
            ["Die Familie sieht ihn komisch an.", "Er wird von seiner Familie komisch angesehen.", "von seiner Familie"],
            ["Die Notärztin untersucht den Patienten.", "Der Patient wird von der Notärztin untersucht.", "von der Notärztin"],
            ["Wir vergessen den Kontakt oft.", "Der Kontakt wird von uns oft vergessen.", "von uns"],
        ],
        "note_fa": "در Passiv werden صرف می‌شود و Partizip II در پایان می‌آید؛ عامل با von + Dativ می‌آید: von dem Trainer / vom Trainer.",
    },
    "b1-l04-wortbildung-adjektiv": {
        "headers": ["پایه", "پسوند", "صفت", "معنی"],
        "rows": [
            ["die Sonne", "-ig", "sonnig", "آفتابی"],
            ["der Wind", "-ig", "windig", "بادی"],
            ["der Nebel", "-ig", "neblig", "مه‌آلود"],
            ["der Freund", "-lich", "freundlich", "مهربان"],
            ["der Tag", "-lich", "täglich", "روزانه"],
            ["essen", "-bar", "essbar", "قابل خوردن"],
            ["trinken", "-bar", "trinkbar", "قابل نوشیدن"],
            ["die Kosten", "-los", "kostenlos", "رایگان"],
        ],
        "note_fa": "پسوند معنی صفت را می‌سازد: -ig/-lich ویژگی، -bar توانایی («قابل …»)، -los نبودن («بدون …»).",
    },
}

TOPICS = {
    4: (
        topic(
            "b1-l04-um-zu-ueber",
            "هدف با um … zu و قید über",
            "در وبلاگ یک ورزشکار پارکور، او از تمرین‌هایش می‌گوید: برای آمادگی، تعادل و انعطاف تمرین می‌کند و برای اینکه آسیب نبیند احتیاط می‌کند. همهٔ این هدف‌ها با «um … zu» بیان می‌شوند و مدت تمرین با über گفته می‌شود.",
            "«um … zu» هدف یا قصد را بیان می‌کند و به پرسش Wozu? پاسخ می‌دهد. جملهٔ اصلی کامل می‌آید، سپس ویرگول و um + اطلاعات + zu + مصدر در پایان: Ich trainiere jeden Tag, um fit zu bleiben. فاعل جملهٔ هدف تکرار نمی‌شود، چون با فاعل جملهٔ اصلی یکی است.\n"
            "در فعل جداشدنی zu بین پیشوند و ریشه می‌نشیند: aufstehen → aufzustehen، mitmachen → mitzumachen. فعل بازتابی پیش از zu می‌آید: um sich zu entspannen. nicht معمولاً پیش از عبارت بازتابی یا پیش از zu + مصدر می‌آید: um sich nicht zu verletzen.\n"
            "عبارت um … zu می‌تواند ابتدای جمله بیاید؛ در این حالت بعد از ویرگول فعل صرف‌شدهٔ جملهٔ اصلی می‌آید: Um fit zu bleiben, trainiere ich jeden Tag. اگر فاعل دو جمله متفاوت باشد um … zu ممکن نیست و باید damit بیاید.\n"
            "قید über به معنی «بیش از» برای مدت و مقدار به کار می‌رود و مترادف mehr als است: Profis trainieren täglich über drei Stunden. / Ich liege seit über drei Tagen im Bett. این über را با حرف اضافهٔ مکانی über («روی، بالای») اشتباه نگیر.",
            """
Ich fahre mit dem Rad, _ fit zu bleiben.|um/zu/damit/über|با دوچرخه می‌روم تا آماده بمانم.|هدف با um + ... + zu + مصدر: um fit zu bleiben.
Wir treten in den Club ein, _ mitzumachen.|um/damit/zu/über|ما در باشگاه عضو می‌شویم تا شرکت کنیم.|در فعل جداشدنی zu بین پیشوند و ریشه می‌آید: mitzumachen.
Ich mache Yoga, _ mich zu entspannen.|um/damit/zu/über|یوگا می‌کنم تا آرام شوم.|فعل بازتابی پیش از zu می‌آید: um mich zu entspannen.
Ich liege seit _ drei Tagen im Bett.|über/um/zu/damit|بیش از سه روز است که در تخت هستم.|über به معنی «بیش از»: seit über drei Tagen.
            """,
            supplement=(4, 1),
            drills=DRILLS,
            tables=REFERENCE_TABLES,
        ),
        topic(
            "b1-l04-damit",
            "هدف با damit — جملهٔ وابسته",
            "پاتریتسیا، پزشک اورژانس، در وبلاگش روزِ کاری‌اش را تعریف می‌کند: ساعت را دو بار تنظیم می‌کند تا دیر بیدار نشود، آرام وارد بخش می‌شود تا همکاران شیفت شب را بیدار نکند و با آژیر می‌رود تا رانندگان راه بدهند. همهٔ این هدف‌ها با damit بیان می‌شوند.",
            "damit نیز هدف یا قصد را بیان می‌کند، اما یک جملهٔ وابسته می‌سازد: damit + فاعل + بقیهٔ جمله + فعل صرف‌شده در پایان. برخلاف um … zu فاعل ذکر می‌شود: Ich rufe den Notruf an, damit ein Notarzt kommt.\n"
            "وقتی فاعل جملهٔ اصلی و جملهٔ هدف یکی است، هم damit و هم um … zu درست است: Ich lerne jeden Tag, damit ich die Prüfung schaffe. = Ich lerne jeden Tag, um die Prüfung zu schaffen. وقتی فاعل‌ها متفاوت‌اند فقط damit ممکن است: Ich spreche langsam, damit du mich verstehst.\n"
            "در جملهٔ damit فعل صرف‌شده همیشه در پایان است. فعل جداشدنی پیشوند را نگه می‌دارد و در پایان صرف می‌شود: damit sie die Kollegen nicht weckt. اگر جملهٔ damit اول بیاید، جملهٔ اصلی بعد از ویرگول با فعل شروع می‌شود: Damit ich nicht zu spät komme, stehe ich früh auf.\n"
            "damit را با dass اشتباه نگیر: dass جملهٔ خبری می‌سازد، ولی damit هدف و قصد را نشان می‌دهد. برای هدف با فاعل متفاوت هرگز um … zu به کار نبر: نه «um dich zu verstehen»، بلکه damit du mich verstehst.",
            """
Ich lerne jeden Tag, _ ich die Prüfung schaffe.|damit/um/zu/über|هر روز یاد می‌گیرم تا امتحان را قبول شوم.|هدف با فاعل یکسان: damit ich ... schaffe.
Sie geht leise in die Wache, _ die Kollegen nicht zu wecken.|um/damit/zu/über|آرام وارد بخش می‌شود تا همکاران را بیدار نکند.|فعل و پیشوند در پایان جملهٔ وابسته می‌مانند: um ... zu wecken.
Er klingelt zweimal, _ ich nicht zu spät aufwache.|damit/um/zu/über|او دو بار زنگ می‌زند تا من دیر بیدار نشوم.|فاعل‌ها متفاوت‌اند؛ فقط damit: damit ich ... aufwache.
Wir sparen, _ wir uns neue Sportschuhe kaufen können.|damit/um/zu/weil|پول پس‌انداز می‌کنیم تا بتوانیم کفش ورزشی نو بخریم.|فعل صرف‌شده können در پایان جملهٔ damit.
            """,
            supplement=(4, 2),
            drills=DRILLS,
            tables=REFERENCE_TABLES,
        ),
        topic(
            "b1-l04-passiv-von",
            "مجهول با عامل — Passiv mit Agens",
            "در متنی دربارهٔ مارتین، بسکتبالیست ویلچری، می‌خوانیم که تیمش را برگزارکنندگان دعوت می‌کنند، تمرین را مربی طلب می‌کند و او را خانواده و دوستان عجیب نگاه می‌کنند. جمله‌ها مجهول‌اند و عامل با von + Dativ نام برده می‌شود.",
            "در جملهٔ مجهول (Passiv) اهمیت روی کار است، نه روی شخص. ساخت آن werden + Partizip II در پایان جمله است: Das Team wird trainiert. در Präsens: ich werde، du wirst، er/sie/es wird، wir werden، ihr werdet، sie/Sie werden.\n"
            "برای نام بردن عامل از von + Dativ استفاده می‌کنیم: von dem Trainer، von der Notärztin، von den Organisatoren. در گفتار von dem اغلب به vom تبدیل می‌شود: vom Mechaniker. در جمع Dativ اسم -n هم می‌گیرد: von den Organisatoren.\n"
            "در تبدیل جملهٔ فعال به مجهول، مفعول Akkusativ فاعل جملهٔ مجهول می‌شود و فاعل قبلی با von + Dativ می‌آید: Der Trainer fordert das Team. → Das Team wird von dem Trainer gefordert. اگر عامل مهم نباشد، حذف می‌شود: Das Team wird regelmäßig trainiert.\n"
            "برای ابزار یا وسیله گاهی durch + Akkusativ می‌آید: Die Lebensqualität wird durch das Training verbessert. بعد از von هرگز Nominativ یا Akkusativ نیاور: نه «von der Trainer»، بلکه von dem Trainer. Partizip II فعل جداشدنی پیشوند را نگه می‌دارد: eingeladen، angesehen.",
            """
Das Team _ von dem Trainer gefordert.|wird/werden/wirst/werdet|تیم از سوی مربی به چالش کشیده می‌شود.|فاعل مفرد Das Team فعل wird می‌گیرد.
Die Wettbewerbe werden von _ Organisatoren ernst genommen.|den/dem/der/die|مسابقه‌ها از سوی برگزارکنندگان جدی گرفته می‌شوند.|جمع در Dativ: von den Organisatoren.
Die Pizza wird von _ Pizzabäcker gebacken.|einem/ein/einen/einer|پیتزا از سوی یک پیتزاپز پخته می‌شود.|بعد از von حالت Dativ: einem Pizzabäcker.
Der Patient wird von der Notärztin _.|untersucht/untersuchen/untersuchte/geuntersucht|بیمار از سوی پزشک اورژانس معاینه می‌شود.|Partizip II در پایان جملهٔ مجهول: untersucht.
            """,
            supplement=(4, 3),
            drills=DRILLS,
            tables=REFERENCE_TABLES,
        ),
        topic(
            "b1-l04-wortbildung-adjektiv",
            "صفت‌سازی از اسم و فعل — -ig، -lich، -bar، -los",
            "در درس هوا و ورزش، صفت‌های زیادی می‌بینیم: sonnig، windig، neblig، freundlich، essbar، trinkbar، kostenlos. همهٔ این صفت‌ها از اسم یا فعل ساخته شده‌اند و پسوند آن‌ها معنی صفت را می‌سازد.",
            "-ig از اسم صفت می‌سازد و ویژگی یا وضعیت را می‌گوید: die Sonne → sonnig، der Wind → windig، der Nebel → neblig، der Stress → stressig. Bei Sonne ist es sonnig. / Im Herbst ist es oft neblig.\n"
            "-lich نیز از اسم صفت می‌سازد: der Freund → freundlich، der Tag → täglich، der Beruf → beruflich، die Gefahr → gefährlich. گاهی حرف صدادار تغییر می‌کند: der Tag → täglich، der Mann → männlich.\n"
            "-bar از فعل صفت «قابل …» می‌سازد: essen → essbar، trinken → trinkbar، lesen → lesbar، reparieren → reparierbar. Der Saft ist trinkbar. / Der Text ist gut lesbar. نبود امکان با nicht پیش از صفت گفته می‌شود: Die Suppe ist nicht essbar.\n"
            "-los از اسم صفت «بدون …» می‌سازد: die Kosten → kostenlos، die Arbeit → arbeitslos، die Wolke → wolkenlos، die Sorge → sorgenlos. Der Eintritt ist kostenlos. / Ohne Wolken ist der Himmel wolkenlos. این پسوند متضاد -voll است: problemlos یعنی بدون مشکل.",
            """
Bei Sonne ist es _.|sonnig/sonnisch/sonnen/sonnlich|با آفتاب هوا آفتابی است.|Sonne + -ig → sonnig.
Der Saft ist _, man kann ihn trinken.|trinkbar/trinklich/trinken/trinklos|آبمیوه قابل نوشیدن است.|trinken + -bar → trinkbar یعنی قابل نوشیدن.
Der Eintritt ist _.|kostenlos/kostenbar/kostenlich/kostenreich|ورود رایگان است.|Kosten + -los → kostenlos یعنی بدون هزینه.
Ohne Wolken ist der Himmel _.|wolkenlos/wolkenbar/wolkenlich/wolkenreich|بدون ابر آسمان صاف است.|Wolke + -los → wolkenlos یعنی بدون ابر.
            """,
            supplement=(4, 4),
            drills=DRILLS,
            tables=REFERENCE_TABLES,
        ),
    ),
}

