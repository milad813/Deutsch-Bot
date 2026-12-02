"""Grammar-hub topics for Starten wir B1, Lektion 10 — Kommunikation und Medien (KB S.117–128)."""

from .b1_topic_spec import topic

DRILLS = {
    "b1-l10-relativsatz-praeposition": """
Das ist die App, mit _ ich jeden Tag lerne.|der/dem/den/die|این همان اپلیکیشنی است که هر روز با آن یاد می‌گیرم.|App مؤنث است و mit + Dativ ضمیر نسبی der می‌گیرد.
Das ist das Profil, mit _ du dich anmeldest.|dem/den/der/die|این همان نمایه‌ای است که با آن وارد می‌شوی.|Profil خنثی است؛ mit + Dativ: dem.
Das sind die Geräte, mit _ wir arbeiten.|denen/den/dem/der|این‌ها همان دستگاه‌هایی هستند که با آن‌ها کار می‌کنیم.|جمع در Dativ بعد از mit: denen.
Das ist der Kurs, für _ ich mich interessiere.|den/dem/der/das|این همان دوره‌ای است که به آن علاقه دارم.|sich interessieren für + Akkusativ؛ Kurs مذکر: den.
""",
    "b1-l10-passiv-modalverb": """
Die Daten _ zuerst gespeichert werden.|müssen/muss/musst/müsst|داده‌ها باید اول ذخیره شوند.|فاعل جمع die Daten؛ فعل وجهی müssen در جایگاه دوم.
Das Foto darf nicht ohne Erlaubnis _ werden.|veröffentlicht/veröffentlichen/veröffentlichst/veröffentlichte|عکس نباید بدون اجازه منتشر شود.|در مجهول با وجهی، Partizip Perfekt می‌آید: veröffentlicht.
Die App kann kostenlos _ werden.|installiert/installieren/installierst/installierte|اپلیکیشن را می‌توان به‌صورت رایگان نصب کرد.|können + Partizip II + werden؛ Partizip از installieren: installiert.
Die Regeln sollen zuerst _ werden.|erklärt/erklären/erklärst/erklärte|قوانین باید اول توضیح داده شوند.|sollen + Partizip erklärt + werden؛ werden آخر می‌ماند.
""",
    "b1-l10-ohne-zu-infinitiv": """
Ich kann arbeiten, ohne aus dem Haus _ gehen.|zu/um/mit/ohne|می‌توانم کار کنم بدون اینکه از خانه بیرون بروم.|ohne … zu + مصدر؛ zu قبل از gehen در پایان.
Er lädt Videos hoch, ohne das Haus zu _.|verlassen/verlässt/verließ/verlass|او ویدیوها را آپلود می‌کند بدون اینکه خانه را ترک کند.|بعد از ohne مصدر با zu می‌آید: zu verlassen.
Man kann die App nutzen, ohne sich _.|anzumelden/zu anmelden/anmelden zu/anmeldest|می‌توان از اپلیکیشن استفاده کرد بدون اینکه وارد شوی.|در فعل جداشدنی zu بین an و melden می‌آید: anzumelden.
Wir können nicht lernen, ohne Fehler zu _.|machen/macht/gemacht/machst|نمی‌توانیم یاد بگیریم بدون اینکه اشتباه کنیم.|بعد از ohne مصدر با zu در پایان: zu machen.
""",
    "b1-l10-ohne-dass": """
Ich kann produzieren, ohne _ ein Angestellter mir hilft.|dass/zu/ob/weil|می‌توانم تولید کنم بدون اینکه کارمندی به من کمک کند.|فاعل‌ها متفاوت‌اند؛ بدون dass جملهٔ وابسته ساخته می‌شود.
Er arbeitet, ohne dass sein Chef ihn _.|kontrolliert/kontrollieren/kontrollierst/kontrollierte|او کار می‌کند بدون اینکه رئیسش او را کنترل کند.|فعل صرف‌شده در پایان جملهٔ وابسته: kontrolliert.
Die Firma startet, ohne dass alle _ sind.|informiert/informieren/informierst/informierte|شرکت شروع می‌کند بدون اینکه همه مطلع باشند.|در مجهول حالت informiert sein: alle informiert sind.
Sie verlässt das Haus, ohne dass jemand es _.|merkt/merken/merkte/merkst|او خانه را ترک می‌کند بدون اینکه کسی متوجه شود.|فاعل jemand سوم‌شخص مفرد؛ فعل merkt در پایان.
""",
}

REFERENCE_TABLES = {
    "b1-l10-relativsatz-praeposition": {
        "headers": ["حرف اضافه", "ضمیر نسبی", "مثال"],
        "rows": [
            ["für + Akkusativ", "für den / für das / für die / für die", "Das ist der Kurs, für den ich mich interessiere."],
            ["über + Akkusativ", "über den / über das / über die / über die", "Das ist die App, über die alle reden."],
            ["um + Akkusativ", "um den / um das / um die / um die", "Das sind die Probleme, um die wir uns kümmern."],
            ["mit + Dativ", "mit dem / mit dem / mit der / mit denen", "Das ist das Profil, mit dem Sie sich anmelden."],
            ["von + Dativ", "von dem / von dem / von der / von denen", "Das sind die Geräte, von denen ich erzähle."],
            ["in + Dativ", "in dem / in dem / in der / in denen", "Das ist der Ordner, in dem die Dateien liegen."],
        ],
        "note_fa": "حرف اضافه قبل از ضمیر نسبی می‌آید؛ حالت ضمیر را حرف اضافه و فعل تعیین می‌کنند، نه اسم پیش از ویرگول.",
    },
    "b1-l10-passiv-modalverb": {
        "headers": ["فعل وجهی", "الگو", "مثال"],
        "rows": [
            ["müssen", "فاعل + müssen + ... + Partizip + werden", "Die Daten müssen zuerst gespeichert werden."],
            ["können", "فاعل + kann/können + ... + Partizip + werden", "Die App kann kostenlos installiert werden."],
            ["dürfen", "فاعل + darf/dürfen + ... + Partizip + werden", "Das Foto darf nicht veröffentlicht werden."],
            ["sollen", "فاعل + soll/sollen + ... + Partizip + werden", "Die Regeln sollen zuerst erklärt werden."],
        ],
        "note_fa": "فعل وجهی صرف می‌شود، ولی Partizip Perfekt و werden تغییر نمی‌کنند. werden همیشه آخر جمله است.",
    },
    "b1-l10-ohne-zu-infinitiv": {
        "headers": ["فاعل", "الگو", "مثال"],
        "rows": [
            ["یکی", "جمله + ohne + ... + zu + مصدر", "Ich arbeite, ohne aus dem Haus zu gehen."],
            ["یکی", "جمله + ohne + ... + zu + مصدر", "Er lädt Videos hoch, ohne das Haus zu verlassen."],
            ["یکی (جداشدنی)", "جمله + ohne + پیشوند + zu + فعل", "Man kann die App nutzen, ohne sich anzumelden."],
            ["یکی (منفی)", "نمی‌توان ... بدون اینکه ...", "Wir können nicht lernen, ohne Fehler zu machen."],
        ],
        "note_fa": "در بدون … zu هیچ فاعلی در جملهٔ دوم نمی‌آید. اگر فاعل‌ها متفاوت‌اند، از ohne dass استفاده کن.",
    },
    "b1-l10-ohne-dass": {
        "headers": ["فاعل‌ها", "ساختار", "مثال"],
        "rows": [
            ["متفاوت", "ohne dass + فاعل + ... + فعل", "Ich produziere, ohne dass ein Angestellter mir hilft."],
            ["متفاوت", "ohne dass + فاعل + ... + فعل", "Er arbeitet, ohne dass sein Chef ihn kontrolliert."],
            ["یکسان", "ohne … zu + مصدر", "Ich arbeite, ohne gestört zu werden."],
            ["یکسان", "ohne dass + فاعل + ... + فعل", "Ich arbeite, ohne dass ich gestört werde."],
        ],
        "note_fa": "برای فاعل‌های متفاوت فقط ohne dass؛ برای فاعل یکسان هر دو ممکن است، ولی ohne … zu رایج‌تر است.",
    },
}

TOPICS = {
    10: (
        topic(
            "b1-l10-relativsatz-praeposition",
            "جملهٔ وابسته با حرف اضافه — Relativsatz mit Präposition",
            "در یک برنامهٔ رسانه‌ای، بهار دربارهٔ اپلیکیشن‌ها و ابزارهایی حرف می‌زند که هر روز از آن‌ها استفاده می‌کند: اپلیکیشنی که با آن یاد می‌گیرد، نمایه‌ای که با آن وارد می‌شود و دوره‌ای که به آن علاقه دارد.",
            "در جملهٔ وابستهٔ توضیحی اگر فعل یا صفت به حرف اضافه نیاز داشته باشد، آن حرف اضافه قبل از ضمیر نسبی می‌آید: Das ist die App, mit der ich lerne. حرف اضافه هرگز تنها در پایان جمله نمی‌ماند و ضمیر نسبی بلافاصله بعد از آن قرار می‌گیرد.\n"
            "حالت ضمیر را حرف اضافه و فعل تعیین می‌کنند، نه اسمی که توضیح می‌دهیم. حرف اضافه‌های Akkusativ مثل für، über، um، auf ضمیرهای den/das/die/die می‌گیرند: der Kurs, für den ...؛ حرف اضافه‌های Dativ مثل mit، von، in، bei ضمیرهای dem/dem/der/denen می‌گیرند: das Profil, mit dem ....\n"
            "حرف اضافه را همراه فعل حفظ کن: sich interessieren für + Akkusativ، sich kümmern um + Akkusativ، sich anmelden mit + Dativ، sich ärgern über + Akkusativ. مثال: Das ist der Kurs, für den ich mich interessiere. Das sind die Apps, mit denen wir arbeiten.\n"
            "ضمیر را با حرف اضافه جابه‌جا نکن: «die App, der mit ich lerne» غلط است. حرف اضافه را هم به پایان جمله نبر: «das Profil, das ich mich mit anmelde» در آلمانی معیار نیست. شکل درست: das Profil, mit dem ich mich anmelde.",
            """
Das ist das Profil, _ dem Sie sich anmelden.|mit/für/über/um|این همان نمایه‌ای است که با آن وارد می‌شوید.|sich anmelden mit + Dativ؛ حرف اضافه قبل از ضمیر نسبی می‌آید.
Das sind die Apps, mit _ wir jeden Tag arbeiten.|denen/den/dem/der|این‌ها همان اپلیکیشن‌هایی هستند که هر روز با آن‌ها کار می‌کنیم.|Apps جمع است؛ mit + Dativ جمع: denen.
Das ist der Ordner, in _ die Dateien gespeichert sind.|dem/den/der/die|این همان پوشه‌ای است که فایل‌ها در آن ذخیره شده‌اند.|in + Dativ و Ordner مذکر: in dem.
Das sind die Probleme, um _ wir uns kümmern.|die/den/dem/der|این‌ها همان مشکلاتی هستند که به آن‌ها رسیدگی می‌کنیم.|sich kümmern um + Akkusativ؛ Probleme جمع: um die.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(10, 1),
        ),
        topic(
            "b1-l10-passiv-modalverb",
            "مجهول با فعل وجهی — Passiv mit Modalverb",
            "در پایان یک کارگاه رسانه‌ای، مسئول فنی قوانین را می‌خواند: داده‌ها باید ذخیره شوند، عکس‌ها نباید بدون اجازه منتشر شوند و اپلیکیشن می‌تواند رایگان نصب شود. همهٔ جمله‌ها مجهول‌اند و فعل وجهی دارند.",
            "در مجهول با فعل وجهی، فعل وجهی صرف می‌شود و در جایگاه دوم می‌ماند؛ در پایان جمله Partizip Perfekt و بعد از آن werden می‌آید: Die Daten müssen gespeichert werden. این ساختار باید، می‌توان، اجازه دارد یا توصیه را با مجهول ترکیب می‌کند و انجام‌دهنده را پنهان نگه می‌دارد.\n"
            "müssen + Passiv یعنی ضرورت: Die Geräte müssen ausgeschaltet werden. können + Passiv یعنی امکان: Die App kann kostenlos heruntergeladen werden. dürfen + Passiv یعنی اجازه یا ممنوعیت: Das Foto darf nicht geteilt werden. sollen + Passiv یعنی توصیه یا دستور: Die Regeln sollen erklärt werden.\n"
            "مفعول Akkusativ در جملهٔ فعال، فاعل جملهٔ مجهول می‌شود: Wir speichern die Dateien. → Die Dateien müssen gespeichert werden. انجام‌دهنده معمولاً حذف می‌شود؛ اگر لازم باشد با von + Dativ می‌آید: Die Regeln werden von der Lehrerin erklärt.\n"
            "nicht قبل از Partizip Perfekt می‌آید: Das Handy muss im Kurs nicht benutzt werden. در جملهٔ پرسشی فعل وجهی اول می‌آید: Müssen die Dateien gespeichert werden? در جملهٔ وابسته فعل وجهی به پایان می‌رود: ..., weil die Daten gespeichert werden müssen.",
            """
Die Dateien müssen vor dem Senden _ werden.|geprüft/prüfen/prüfst/prüfte|فایل‌ها باید قبل از ارسال بررسی شوند.|مجهول با وجهی: Partizip Perfekt geprüft + werden.
Das Passwort soll regelmäßig _ werden.|geändert/ändern/änderst/änderte|رمز عبور باید به‌طور منظم عوض شود.|sollen + Partizip geändert + werden.
Die Nachrichten können sofort _ werden.|beantwortet/beantworten/beantwortest/beantwortete|پیام‌ها را می‌توان فوراً پاسخ داد.|können + Partizip beantwortet + werden.
Die Geräte müssen im Unterricht _ werden.|ausgeschaltet/ausschalten/ausschaltest/ausschaltete|دستگاه‌ها باید در کلاس خاموش شوند.|فعل جداشدنی: Partizip ausgeschaltet؛ werden آخر می‌ماند.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(10, 2),
        ),
        topic(
            "b1-l10-ohne-zu-infinitiv",
            "بدون اینکه — ohne … zu + Infinitiv",
            "یک وبلاگ‌نویس ویدیویی از روز کاری خود می‌گوید: می‌تواند در خانه کار کند بدون اینکه از خانه بیرون برود، ویدیو می‌سازد بدون اینکه کارمند استخدام کند و اپلیکیشن را بدون اینکه وارد شود استفاده می‌کند.",
            "ساختار ohne … zu + Infinitiv می‌گوید کاری انجام می‌شود، بدون اینکه کار دیگری اتفاق بیفتد. فاعل جملهٔ اصلی و جملهٔ مصدری یکی است و در جملهٔ مصدری فاعل تکرار نمی‌شود: Ich kann arbeiten, ohne aus dem Haus zu gehen. zu همیشه قبل از مصدر و در پایان جمله می‌آید.\n"
            "در فعل جداشدنی، zu بین پیشوند و ریشه می‌نشیند و یک کلمه ساخته می‌شود: aussteigen → auszusteigen، herunterladen → herunterzuladen، einschalten → einzuschalten، anmelden → anzumelden. مثال: Man kann die App nutzen, ohne sich anzumelden.\n"
            "ohne … zu اغلب محدودیت یا شرط را نشان می‌دهد: Er verlässt das Haus, ohne sich zu verabschieden. Sie lernt Deutsch, ohne einen Kurs zu besuchen. اگر جملهٔ اصلی منفی باشد، معنی «نمی‌تواند بدون ...» است: Man kann nicht lernen, ohne zu üben.\n"
            "اگر فاعل هر دو جمله یکی باشد، ohne … zu طبیعی است: Ich arbeite, ohne gestört zu werden. اگر فاعل‌ها متفاوت باشند، فقط ohne dass درست است: Ich arbeite, ohne dass mein Chef mich kontrolliert. در جملهٔ دوم فاعل جدید داریم، پس ohne … zu غلط است.",
            """
Ich arbeite, ohne gestört _ werden.|zu/um/mit/dass|من کار می‌کنم بدون اینکه مزاحم شوم.|فاعل‌ها یکی هستند؛ ohne + Partizip + zu + werden.
Sie lernt Deutsch, ohne einen Kurs zu _.|besuchen/besucht/besuchte/besuchst|او آلمانی یاد می‌گیرد بدون اینکه در دوره شرکت کند.|بعد از ohne مصدر با zu در پایان: zu besuchen.
Er verlässt das Haus, ohne sich zu _.|verabschieden/verabschiedet/verabschiedest/verabschiedete|او خانه را ترک می‌کند بدون اینکه خداحافظی کند.|فعل بازتابی با zu: sich zu verabschieden.
Man kann nicht lernen, ohne zu _.|üben/übt/übte/übst|نمی‌توان بدون تمرین یاد گرفت.|جملهٔ اصلی منفی + ohne + zu + مصدر: ohne zu üben.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(10, 3),
        ),
        topic(
            "b1-l10-ohne-dass",
            "بدون اینکه (با فاعل متفاوت) — ohne dass",
            "وبلاگ‌نویس ویدیویی می‌گوید می‌تواند ویدیو تولید کند، بدون اینکه کارمندی به او کمک کند. چون فاعل جملهٔ دوم (کارمند) با فاعل جملهٔ اول (او) متفاوت است، از ohne dass استفاده می‌کند.",
            "ohne dass یک جملهٔ وابسته می‌سازد و می‌گوید کاری انجام می‌شود بدون اینکه کار دیگری رخ دهد. برخلاف ohne … zu، در این ساختار فاعل جملهٔ دوم ذکر می‌شود و فعل صرف‌شده به پایان جمله می‌رود: Ich kann produzieren, ohne dass ein Angestellter mir hilft.\n"
            "وقتی فاعل جملهٔ اصلی و جملهٔ وابسته متفاوت باشند، فقط ohne dass درست است: Ich filme, ohne dass jemand mir hilft. اگر فاعل‌ها یکی باشند، هر دو ساختار ممکن است، ولی ohne … zu کوتاه‌تر و رایج‌تر است: Ich filme, ohne zu üben. / Ich filme, ohne dass ich übe.\n"
            "فعل صرف‌شده در جملهٔ ohne dass به پایان می‌رود: ..., ohne dass die Kollegen es merken. در گذشته از hatte/hat ... استفاده می‌شود: Er hatte keinen Erfolg, ohne dass er Kontakt zu seinen Fans hielt. جملهٔ وابسته می‌تواند قبل یا بعد از جملهٔ اصلی بیاید.\n"
            "ohne … zu فاعل ندارد و فقط وقتی فاعل‌ها یکی هستند به کار می‌رود. ohne dass فاعل دارد و برای فاعل‌های متفاوت لازم است. مقایسه: Ich arbeite, ohne gestört zu werden. (فاعل من) / Ich arbeite, ohne dass mein Chef mich stört. (فاعل متفاوت).",
            """
Ich produziere Videos, ohne dass mein Team mir _.|hilft/helfen/hilfst/half|من ویدیو تولید می‌کنم بدون اینکه تیمم به من کمک کند.|فاعل متفاوت mein Team؛ فعل سوم‌شخص مفرد در پایان: hilft.
Wir treffen die Entscheidung, ohne dass die Kunden _ werden.|gefragt/fragen/fragst/fragte|ما تصمیم را می‌گیریم بدون اینکه از مشتریان پرسیده شود.|مجهول در جملهٔ وابسته: gefragt werden در پایان.
Sie kann lachen, ohne dass sie die anderen _.|stört/stören/störst/störte|او می‌تواند بخندد بدون اینکه دیگران را اذیت کند.|فاعل sie و فعل stört در پایان جملهٔ وابسته.
Er hat keinen Erfolg, ohne dass er Kontakt zu seinen Fans _.|hält/halten/hältst/hielt|او موفقیتی ندارد بدون اینکه با طرفدارانش در تماس باشد.|فعل halten با فاعل er صورت hält می‌گیرد و آخر می‌آید.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(10, 4),
        ),
    ),
}

