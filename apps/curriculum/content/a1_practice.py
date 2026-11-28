"""Original exercises for the grammar contrasts in the four teaching nights.

Each row is a task, German frame, accepted answer, and explanatory feedback.
The reference numbers are chapters in Wie Deutsch's Grammatik A1 companion.
"""

GRAMMAR_PRACTICE = (
    (
        ("از یک مشتری، رسمی، نامش را بپرس.", "Wie ___ Sie, bitte?", "heißen", "مخاطب Sie است، پس پایان فعل در این پرسش -en است."),
        ("نقطه‌چین را با آرتیکلِ خودِ اسم پر کن.", "Das ist ___ Tee.", "der", "Das ist برای معرفیِ چیز است. آرتیکل Tee همان der است."),
        ("برای گفتن محل زندگی، حرف اضافه را بنویس.", "Ich wohne ___ Hamburg.", "in", "برای محل زندگی می‌گوییم in Hamburg. با aus Hamburg مبدأ را می‌گوییم."),
        ("جملهٔ «Du wohnst hier.» را به سؤال بله‌یاخیر تبدیل کن. فقط جای خالی را پر کن.", "___ du hier?", "Wohnst", "در سؤال بله‌یاخیر فعل صرف‌شده اول و سپس فاعل می‌آید."),
    ),
    (
        ("از یک نفر رسماً بپرس حالش چطور است.", "Wie geht es ___, Frau Kaya?", "Ihnen", "Ihnen شکل رسمی خطاب است، dir شکل خودمانی است."),
        ("بگو چیزی که نشان می‌دهی گربه نیست.", "Das ist ___ Katze.", "keine", "در این نقش eine Katze با keine Katze منفی می‌شود."),
        ("به دوستت بگو «این خواهر من است».", "Das ist ___ Schwester.", "meine", "نوع مالک با mein مشخص می‌شود و برای Schwester در این نقش -e می‌گیرد."),
        ("دربارهٔ برادر یک زن حرف بزن. فقط کلمهٔ «برادرش» را کامل کن.", "Das ist ___ Bruder.", "ihr", "شخص صاحب، زن است، پس ihr. اسم Bruder در این نقش بدون -e می‌آید."),
    ),
    (
        ("شکل جمع سیب را بنویس.", "Ich kaufe zwei ___.", "Äpfel", "جمع Apfel همان Äpfel است. تغییر a به ä را همراهِ شکل جمع یاد بگیر."),
        ("شکل صرف‌شدهٔ essen را برای du بنویس.", "___ du gern Reis?", "Isst", "با du می‌گوییم du isst. در سؤال بله‌یاخیر Isst به اول می‌آید."),
        ("فقط فعل و فاعل را بنویس. جمله با زمان شروع شده است.", "Am Morgen ___ Wasser.", "trinke ich", "Am Morgen یک جایگاه است. فعل صرف‌شدهٔ trinke بلافاصله بعد از آن می‌آید."),
        ("قیمت چند قلم را بپرس. فقط فعل را بنویس.", "Was ___ zwei Brötchen?", "kosten", "دو نان جمع است. می‌گوییم ein Brötchen kostet و zwei Brötchen kosten."),
    ),
    (
        ("در جواب بگو امروز کار نمی‌کنی. جای نفی را کامل کن.", "Ich arbeite heute ___.", "nicht", "اینجا خودِ کارکردن را نفی می‌کنی. kein برای اسم می‌آید."),
        ("بگو قرار ساعت هشت است.", "Der Termin ist ___ acht.", "um", "برای زمان دقیق یک قرار um acht می‌گوییم."),
        ("بگو یک میز لازم داری. Tisch مذکر است.", "Ich brauche ___ Tisch.", "einen", "Tisch مفعول مستقیمِ brauchen و مذکر است، پس einen."),
        ("بگو چاپگر مشخصی را می‌گیری. Drucker مذکر است.", "Ich nehme ___ Drucker hier.", "den", "der برای اسم مذکر در نقش مفعول مستقیم این جمله به den تبدیل می‌شود."),
    ),
    (
        ("مقصدت را بگو: «به پارک». عبارت جای خالی را بنویس.", "Ich gehe ___ Park.", "in den", "Wohin? با in در این مثال Akkusativ می‌گیرد. Park مذکر است."),
        ("بگو شنبه می‌توانی بیایی. فقط فعلِ توانستن را بنویس.", "Am Samstag ___ ich kommen.", "kann", "kann شکلِ صرف‌شده با ich است و kommen در آخر مصدر می‌ماند."),
        ("بگو امروز باید خرید کنی. فقط کارِ لازم را بنویس.", "Heute muss ich ___.", "einkaufen", "وقتی muss صرف شده، فعل جداشدنی به‌صورت مصدرِ یک‌تکه در آخر می‌آید."),
        ("بگو عصر به سینما می‌روی. حرف اضافهٔ مناسب بخش روز را بنویس.", "___ Abend gehe ich ins Kino.", "Am", "برای بخش روز am Abend داریم و برای ساعت دقیق um acht."),
    ),
    (
        ("بگو اینجا یک ایستگاه قطار هست. Bahnhof مذکر است.", "Hier gibt es ___ Bahnhof.", "einen", "بعد از es gibt در این مثال اسم مذکرِ نکره شکل einen می‌گیرد."),
        ("بگو میز در آشپزخانه است. فقط عبارت پیش از Küche را بنویس.", "Der Tisch steht ___ Küche.", "in der", "موقعیت ثابت است و سؤال Wo? است. مؤنثِ Dativ بعد از in به شکل der می‌آید."),
        ("برخلاف فرض سؤال تأیید کن که خانه بزرگ است. یک کلمه بنویس.", "Ist die Wohnung nicht groß? – ___, sie ist groß.", "Doch", "Doch فرضِ منفی پرسش را رد می‌کند و جملهٔ مثبت را تأیید می‌کند."),
        ("فقط فعل و فاعل را بنویس. جمله با «سمت راست» شروع شده است.", "Rechts ___ Küche.", "ist die", "Rechts در جایگاه اول و ist در جایگاه دوم است. اسم فاعل بعد از فعل می‌آید."),
    ),
    (
        ("بگو باران می‌بارد. فقط فعل را بنویس.", "Es ___.", "regnet", "برای باریدن فعل regnen کافی است. صفت‌هایی مثل kalt با es ist می‌آیند."),
        ("قرار را برای دوم ماه مه بگذار. عدد ترتیبی را با حروف بنویس.", "Wir treffen uns am ___ Mai.", "zweiten", "پس از am در این تاریخ از zweiten استفاده می‌شود."),
        ("بگو دیروز سرد بود. شکل گذشتهٔ sein را بنویس.", "Gestern ___ es kalt.", "war", "برای وضعیت ساده در گذشته با es از war استفاده کن."),
        ("از یک دوست بپرس در کدام شهر متولد شده است. فقط فعل را بنویس.", "Wo ___ du geboren?", "bist", "برای du از bist geboren و برای ich از bin geboren استفاده کن."),
    ),
    (
        ("بگو با قطار می‌روی. Zug مذکر است.", "Ich fahre mit ___ Zug.", "dem", "mit همیشه Dativ می‌گیرد. برای اسم مذکر der به dem تبدیل می‌شود."),
        ("به دوستت بگو «تو را می‌بینم».", "Ich sehe ___.", "dich", "du فاعلی است. برای مفعول مستقیمِ sehen به دوستت dich می‌گویی."),
        ("یک حرف ربط بنویس که توضیح بده چرا اتوبوس را انتخاب می‌کنی.", "Ich nehme den Bus, ___ er ist günstig.", "denn", "denn دلیل می‌آورد و ترتیب er ist را حفظ می‌کند."),
        ("مسیر را رسمی بگو. فعل gehen را در دستور رسمی بنویس.", "___ Sie geradeaus.", "Gehen", "در دستور رسمی اول فعل و سپس Sie می‌آید."),
    ),
    (
        ("پیشنهاد مشترک بده: «برویم کافه؟» شکل wollen را بنویس.", "___ wir ins Café gehen?", "Wollen", "Wollen wir …? برای پیشنهاد مشترک است و gehen در پایان مصدر می‌ماند."),
        ("سالاد سفارش بده. Salat مذکر است.", "Ich nehme ___ Salat.", "einen", "Salat بعد از nehme مفعول مستقیم است. برای مذکر از einen استفاده کن."),
        ("با یک حرف ربط بین دو انتخاب فاصله بگذار.", "Wir gehen ins Kino ___ wir bleiben zu Hause.", "oder", "oder دو گزینه می‌دهد. بعد از آن wir bleiben ترتیب خبری دارد."),
        ("برای ادامهٔ گفت‌وگو از محل زندگی فعلی طرف مقابل بپرس.", "Wirklich? ___ wohnst du jetzt?", "Wo", "Wo جای فعلی را می‌پرسد. Woher برای پرسیدن مبدأ است."),
    ),
    (
        ("بگو دلت می‌خواهد به وین بروی. شکلِ würde مناسب را بنویس.", "Ich ___ gern nach Wien fahren.", "würde", "با ich از würde استفاده کن و مصدر fahren را آخر بیاور."),
        ("از هتل بپرس اتاق یک‌نفره دارد یا نه. فقط فعل پرسش را بنویس.", "___ Sie ein Einzelzimmer frei?", "Haben", "در پرسش بله‌یاخیر اول فعل Haben و بعد Sie می‌آید."),
        ("بگو به کلن رفته‌ای. فعل کمکی را بنویس.", "Ich ___ nach Köln gefahren.", "bin", "برای fahren به یک مقصد در این جمله از sein استفاده می‌شود. شکلش برای ich همان bin است."),
        ("بپرس کدام فصل را دوست دارد. Jahreszeit مؤنث است.", "___ Jahreszeit magst du?", "Welche", "اسم مؤنث Jahreszeit در این پرسش با welche می‌آید."),
    ),
    (
        ("از دوستت بپرس آیا این ورزش را دوست دارد. فقط ضمیرِ مخاطب را بنویس.", "Gefällt ___ der Sport?", "dir", "با gefallen، کسی که نظر می‌دهد در Dativ می‌آید. برای du می‌گوییم dir."),
        ("به چند دوست بگو چشم‌هایشان را باز کنند. فقط فعل را بنویس.", "___ die Augen auf!", "Macht", "در خطاب به چند دوست از شکل ihr بدون ضمیر استفاده کن. در aufmachen، پیشوند در پایان می‌آید."),
        ("بگو منتظرماندن مجاز است. فقط فعلِ اجازه را بنویس.", "Du ___ hier warten.", "darfst", "dürfen برای اجازه و müssen برای الزام است. شکلِ du در اینجا darfst است."),
        ("ممنوعیت کار کردن را رسمی بگو. فقط فعل صرف‌شده را بنویس.", "Sie ___ heute nicht arbeiten.", "dürfen", "dürfen nicht یعنی ممنوعیت. müssen nicht یعنی لازم نبودن."),
    ),
    (
        ("بعد از als حرفه را کامل کن. برای زن آشپز بنویس.", "Ich arbeite als ___.", "Köchin", "در معرفی شغل به این شکل از als Köchin استفاده می‌کنیم."),
        ("بگو بعد از کلاس وقت داری. Kurs مذکر است.", "Nach ___ Kurs habe ich Zeit.", "dem", "در بیان زمان، nach با Dativ می‌آید. برای Kurs شکل درست dem است."),
        ("یک توصیه را از قول پزشک منتقل کن. فقط فعل صرف‌شده را بنویس.", "Ich ___ mehr Wasser trinken.", "soll", "برای انتقال توصیه Ich soll می‌گویی. trinken در آخر مصدر می‌ماند."),
        ("مالکیت برای یک نام پایان‌یافته به s را بنویس. دعوت متعلق به Jens است.", "___ Einladung ist für Samstag.", "Jens’", "برای Jens به‌جای افزودن s دیگر، فقط آپاستروف می‌آید."),
    ),
)

GRAMMAR_REFERENCES = (
    (6, 3, 18, 11), (5, 2, 5, 5), (4, 6, 11, 13), (9, 13, 20, 20),
    (12, 8, 8, 15), (20, 12, 9, 11), (15, 13, 10, 6), (12, 5, 14, 16),
    (8, 20, 14, 18), (None, 11, 10, 19), (5, 16, 8, 8), (12, 12, 8, None),
)

# Small pronunciation tasks are anchored to words or chunks from the lesson.
SOUNDS = (
    ("الفبا و نام", "نامت را یک بار هجی کن. در نمونه‌ها به تفاوت صدای ei و ie گوش بده.", ("mein", "wie", "Wie heißen Sie?")),
    ("تکیهٔ سؤال", "روی واژهٔ پرسشی کمی تأکید کن. سپس سؤال را با نام دیگری تکرار کن.", ("Wie geht es Ihnen?", "Wie alt bist du?")),
    ("صدای ch", "به جای زبان در دو نمونه گوش بده و هر دو را کوتاه تکرار کن.", ("ich", "Buch", "Ich lese ein Buch.")),
    ("تکیهٔ فعل جداشدنی", "در مصدر به تکیهٔ an گوش بده. بعد جمله را با پیشوند در پایان بگو.", ("anrufen", "Ich rufe Leo an.")),
    ("sp و st آغاز واژه", "دو واژه را اول جدا و بعد در یک عبارت بلند بگو.", ("Sport", "Stadt", "in die Stadt gehen")),
    ("واکه‌های ö و ü", "با لب‌های گرد نمونه‌ها را تکرار کن. سپس ترکیب کامل را بگو.", ("schön", "Küche", "eine schöne Küche")),
    ("شنیدن یک تاریخ کامل", "پسوند عدد را هم بگو. سپس تاریخ را برای قرار خودت عوض کن.", ("am ersten Mai", "am zweiten Mai", "am dritten Mai")),
    ("گروه‌بندی اعلان", "بین زمان حرکت و شمارهٔ خط یک مکث کوتاه بگذار و دوباره جمله را بگو.", ("Der Zug fährt um zehn Uhr von Gleis drei ab.",)),
    ("آهنگِ درخواست", "به آهنگ درخواست گوش بده. بعد نوشیدنی را با انتخاب خودت جایگزین کن.", ("Für mich bitte ein Wasser.",)),
    ("تکیهٔ بخش مهم خبر", "در هر جمله فقط مقصد یا کار اصلی را برجسته‌تر بگو.", ("Ich bin nach Köln gefahren.", "Ich habe dort Fotos gemacht.")),
    ("تفاوت لحن توصیه و پرسش", "توصیه را آرام ادا کن. بعد با همان واژه‌ها یک پرسش بساز.", ("Sie müssen heute zu Hause bleiben.", "Muss ich heute zu Hause bleiben?")),
    ("مکث پیام صوتی", "بین زمان و محل یک مکث کوتاه کن. سپس زمان دعوت را عوض کن.", ("Wir treffen uns am Freitag um sechs im Café.",)),
)

# Secondary textbook topics stay available beside the relevant main contrast.
BOOK_NOTES = {
    (1, 2): "اسم را با آرتیکل و شکل جمع یاد بگیر. جنس دستوری همیشه از معنی پیدا نمی‌شود. مثلاً das Mädchen با وجود معنی «دختر» خنثی است.",
    (2, 3): "در sein Bruder و ihr Bruder، مالک تعیین می‌کند sein بگویی یا ihr. در sein Bruder و seine Schwester، جنس اسم تعیین می‌کند -e اضافه شود.",
    (3, 4): "برای درخواست خودمانی Kauf bitte … و برای درخواست رسمی Kaufen Sie bitte … می‌گویی. در درخواست رسمی Sie در جمله می‌ماند.",
    (4, 1): "با nicht کار را نفی کن: Ich arbeite heute nicht. با kein نبودن یک چیز را بگو: Ich habe keinen Drucker.",
    (4, 3): "برای پرسشی عمومی از man استفاده کن: Wie sagt man das auf Deutsch? فعلِ man مثل er صرف می‌شود. برای معرفی کار، als Köchin شغل و bei einer Firma محل کار را نشان می‌دهد.",
    (4, 4): "der Drucker در Der Drucker kostet 80 Euro فاعل است. در Ich nehme den Drucker مفعول مستقیم است. نقش را با فعل پیدا کن.",
    (5, 1): "برای گفتن سرگرمی بعضی فعل‌ها در du و er/sie عوض می‌شوند. مثال: ich lese، du liest. برای wir دوباره شکل lesen را می‌بینی.",
    (6, 2): "مقصد و جای ثابت را با یک مکان مقایسه کن: Ich gehe in den Park یعنی به پارک می‌روم. Ich bin im Park یعنی در پارک هستم. im شکل کوتاه in dem است.",
    (7, 3): "در Perfekt معمولاً فعل کمکی صرف می‌شود و شکل گذشتهٔ فعل به آخر می‌رود: Gestern hat es geregnet. برای توصیف وضعیت گذشته می‌توانی war را مستقیم صرف کنی: Gestern war es kalt.",
    (8, 1): "حرف اضافه می‌تواند نوع حالت را تعیین کند. mit dem Bus برای وسیله است و für den Bus یعنی «برای اتوبوس». mit با Dativ و für با Akkusativ می‌آید.",
    (8, 3): "möchte برای درخواست مؤدبانه مفید است: Ich möchte eine Fahrkarte. اگر کار دیگری را درخواست می‌کنی، فعل اصلی آخر می‌آید: Ich möchte nach Köln fahren.",
    (9, 2): "Ich mag Salat یعنی سالاد دوست دارم. Ich möchte einen Salat یعنی الان سالاد می‌خواهم. در واژهٔ دست‌دومی مثل die Handtasche، اسم آخر Tasche آرتیکل کل ترکیب را تعیین می‌کند.",
    (10, 1): "برای بعضی مقصدها nach به‌کار می‌رود، مثل nach Wien. برای مقصد جزیره در نمونهٔ auf die Insel از auf استفاده می‌شود. هر ترکیب مقصد را کامل یاد بگیر.",
    (10, 4): "برای ماه و فصل im می‌گوییم: im Mai، im Sommer. برای یک روز مشخص am است: am zweiten Mai.",
    (11, 1): "قاعدهٔ فعل را حفظ کن: gefallen و helfen در این نمونه‌ها Dativ می‌گیرند. Das gefällt mir یعنی از این خوشم می‌آید. Er hilft mir یعنی او به من کمک می‌کند.",
    (11, 2): "unser یعنی متعلق به «ما». برای اسم مؤنث در این نقش -e اضافه می‌کنی: unser Sport، unsere Trainerin.",
    (11, 4): "برای گفتن مقصد از zum Arzt و برای جای فعلی از beim Arzt استفاده کن. zum شکل کوتاه zu dem و beim شکل کوتاه bei dem است.",
    (12, 2): "در عبارتی مثل vor dem Frühstück دربارهٔ زمان حرف می‌زنیم. برای داشتن در گذشته، ich hatte و wir hatten را در یک جملهٔ کامل تمرین کن.",
}


# Examples for nights whose CSV examples do not offer a clean recall prompt.
CHUNK_EXAMPLES = {
    (1, 3): ("in Hamburg", "Ich wohne in Hamburg.", "من در هامبورگ زندگی می‌کنم."),
    (2, 1): ("Wie geht es Ihnen", "Frau Kaya, wie geht es Ihnen?", "خانم کایا، حالتان چطور است؟"),
    (2, 3): ("meine Schwester", "Das ist meine Schwester.", "این خواهر من است."),
    (3, 4): ("zwei Euro", "Der Tee kostet zwei Euro.", "چای دو یورو قیمت دارد."),
    (4, 2): ("um acht Uhr", "Der Termin ist um acht Uhr.", "قرار ساعت هشت است."),
    (5, 1): ("ins Kino", "Am Samstag gehe ich ins Kino.", "شنبه به سینما می‌روم."),
    (5, 3): ("Zeit haben", "Ich möchte am Samstag Zeit haben.", "می‌خواهم شنبه وقت داشته باشم."),
    (6, 3): ("nicht weit", "Der Bahnhof ist nicht weit.", "ایستگاه قطار دور نیست."),
    (7, 2): ("am zweiten Mai", "Der Kurs beginnt am zweiten Mai.", "کلاس دوم ماه مه شروع می‌شود."),
    (7, 4): ("in Wien geboren", "Meine Schwester ist in Wien geboren.", "خواهرم در وین به دنیا آمده است."),
    (10, 3): ("Fotos gemacht", "Ich habe am Strand Fotos gemacht.", "در ساحل عکس گرفتم."),
    (11, 1): ("mir gefällt", "Mir gefällt dieser Sport.", "من از این ورزش خوشم می‌آید."),
    (11, 3): ("viel trinken", "Du musst heute viel trinken.", "امروز باید زیاد مایعات بنوشی."),
    (11, 4): ("zum Arzt gehen", "Sie müssen morgen zum Arzt gehen.", "فردا باید به پزشک مراجعه کنید."),
    (12, 3): ("eine Pause machen", "Ich soll eine Pause machen.", "به من گفته‌اند کمی استراحت کنم."),
    (12, 4): ("Zeit", "Hast du am Freitag Zeit?", "جمعه وقت داری؟"),
}
