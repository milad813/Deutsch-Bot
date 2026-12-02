"""Grammar-hub topics for Starten wir B1, Lektion 5 — Leben und Arbeiten (KB S.57–68)."""

from .b1_topic_spec import REFERENCE_TABLES as _SHARED_TABLES
from .b1_topic_spec import topic

DRILLS = {
    "b1-l05-nullartikel": """
Gute _ macht zufrieden.|Arbeit/Arbeiten/Arbeitet/Arbeits|کار خوب باعث رضایت می‌شود.|Arbeit مؤنث است و بدون آرتیکل پایانهٔ -e می‌گیرد: gute Arbeit.
Wir suchen _ Praktikanten mit Geduld.|zuverlässige/zuverlässiger/zuverlässiges/zuverlässigen|ما کارآموزهای قابل‌اعتماد و صبور می‌خواهیم.|Praktikanten جمع است و در Akkusativ بدون آرتیکل پایانهٔ -e می‌گیرد.
Mit _ Vorbereitung findet man leichter eine Stelle.|guter/gute/gutes/guten|با آمادگی خوب راحت‌تر کار پیدا می‌شود.|Vorbereitung مؤنث است و پس از mit در Dativ پایانهٔ -er می‌گیرد.
Kleine Betriebe haben _ Wege.|kurze/kurzer/kurzes/kurzen|شرکت‌های کوچک مسیرهای کوتاه دارند.|Wege جمع است و در Akkusativ بدون آرتیکل پایانهٔ -e می‌گیرد.
""",
    "b1-l05-nicht-nur-sondern-auch": """
Nicht nur sie arbeitet hier, sondern auch _ arbeitet hier.|er/ihm/ihn/sein|نه تنها او اینجا کار می‌کند، بلکه او هم اینجا کار می‌کند.|بخش دوم با sondern auch می‌آید و فاعل آن در Nominativ است: er.
Meine Kollegin ist nicht nur hilfsbereit, _ auch sympathisch.|sondern/aber/als/oder|همکار من نه تنها کمک‌کننده، بلکه خوش‌برخورد هم هست.|در این الگو همیشه sondern auch می‌آید، نه aber auch.
Die Stelle verlangt nicht nur Fachwissen, sondern auch _.|Geduld/Gedulden/Gedulds/Geduldung|این شغل نه تنها دانش تخصصی، بلکه صبر هم می‌خواهد.|پس از sondern auch اسم مفعولی هم‌نوع با Fachwissen می‌آید: Geduld.
Tim verkauft nicht nur seine Möbel, sondern auch sein _.|Auto/Autos/Autoen/Automobil|تیم نه تنها مبلمانش، بلکه ماشینش را هم می‌فروشد.|دو مفعول هم‌نوع: seine Möbel و sein Auto؛ حالت اسم دوم تغییر نمی‌کند.
""",
    "b1-l05-sowohl-als-auch": """
Wir arbeiten sowohl am Vormittag _ auch am Nachmittag.|als/wie/und/oder|ما هم صبح و هم بعدازظهر کار می‌کنیم.|بخش دوم الگوی sowohl … als auch با als auch شروع می‌شود.
Das Unternehmen bietet sowohl sichere Stellen _ auch gute Fortbildungen.|als/wie/und/oder|شرکت هم شغل‌های امن و هم آموزش‌های خوب ارائه می‌دهد.|دو مفعول جمع هم‌نوع با als auch وصل می‌شوند.
Meine Kollegin ist sowohl geduldig _ auch freundlich.|als/wie/und/oder|همکار من هم صبور و هم مهربان است.|دو صفت هم‌وزن با sowohl … als auch، نه با und.
Gute Kommunikation ist sowohl im Team _ auch mit Kunden wichtig.|als/wie/und/oder|ارتباط خوب هم در تیم و هم با مشتریان مهم است.|هر دو بخش مکانی کامل و هم‌نوع‌اند و با als auch وصل می‌شوند.
""",
    "b1-l05-chen": """
_ Hündchen schläft in seinem Körbchen.|Das/Der/Die/Den|سگ کوچک در سبدش خوابیده است.|همهٔ اسم‌های -chen خنثی‌اند و آرتیکل das می‌گیرند.
Aus Hund wird _.|Hündchen/Hundchen/Hündin/Hundes|از Hund اسم کوچک Hündchen ساخته می‌شود.|واکهٔ u در ریشه Umlaut می‌گیرد: Hund → Hündchen.
Im _ liegt ein kleines Kätzchen.|Körbchen/Korb/Korbe/Korbes|گربهٔ کوچک در سبد کوچک خوابیده است.|Korb + -chen → das Körbchen؛ بدون Umlaut و با آرتیکل خنثی.
Mit einem _ sagt man oft Danke.|Küsschen/Kuss/Küsslein/Küsse|در آلمانی اغلب با یک بوسهٔ کوچک تشکر می‌کنند.|Kuss + -chen → das Küsschen؛ در Dativ خنثی: einem Küsschen.
""",
}

REFERENCE_TABLES = {
    "b1-l05-nullartikel": {
        "headers": ["حالت", "مذکر", "خنثی", "مؤنث", "جمع"],
        "rows": [
            ["Nominativ", "guter Job", "gutes Team", "gute Arbeit", "gute Kollegen"],
            ["Akkusativ", "guten Job", "gutes Team", "gute Arbeit", "gute Kollegen"],
            ["Dativ", "mit gutem Job", "mit gutem Team", "mit guter Arbeit", "mit guten Kollegen"],
        ],
        "note_fa": "بدون آرتیکل، صفت پایانهٔ قوی می‌گیرد؛ همان پایانهٔ آرتیکل معین: -er، -es، -e، -e (و در Dativ: -em، -em، -er، -en).",
    },
    "b1-l05-nicht-nur-sondern-auch": {
        "headers": ["بخش اول", "ویرگول", "بخش دوم", "معنی"],
        "rows": [
            ["Sie ist nicht nur zuverlässig", ",", "sondern auch engagiert.", "او نه تنها قابل‌اعتماد، بلکه فعال است."],
            ["Er spricht nicht nur Deutsch", ",", "sondern auch Englisch.", "او نه تنها آلمانی، بلکه انگلیسی هم حرف می‌زند."],
            ["Ich arbeite nicht nur im Büro", ",", "sondern auch zu Hause.", "من نه تنها در دفتر، بلکه در خانه هم کار می‌کنم."],
            ["Das Praktikum bietet nicht nur Erfahrung", ",", "sondern auch Kontakte.", "کارآموزی نه تنها تجربه، بلکه ارتباط هم می‌دهد."],
        ],
        "note_fa": "پیش از sondern auch ویرگول بگذار؛ هر دو بخش باید هم‌نوع باشند و بخش دوم نکتهٔ اضافه‌شده را برجسته می‌کند.",
    },
    "b1-l05-sowohl-als-auch": {
        "headers": ["بخش اول", "پیوند", "بخش دوم", "معنی"],
        "rows": [
            ["sowohl in der Kita", "als auch", "im Kindergarten", "هم در مهدکودک و هم در بخش نوزادان"],
            ["sowohl mit Kindern", "als auch", "mit Eltern", "هم با کودکان و هم با والدین"],
            ["sowohl nett", "als auch", "professionell", "هم مهربان و هم حرفه‌ای"],
            ["sowohl Deutsch", "als auch", "Englisch", "هم آلمانی و هم انگلیسی"],
            ["sowohl im Büro", "als auch", "zu Hause", "هم در دفتر و هم در خانه"],
        ],
        "note_fa": "هر دو بخش هم‌نوع و هم‌وزن‌اند؛ بخش دوم با als auch می‌آید و ویرگول لازم نیست.",
    },
    "b1-l05-chen": {
        "headers": ["اسم پایه", "اسم کوچک (das)", "جمع", "معنی"],
        "rows": [
            ["der Hund", "das Hündchen", "die Hündchen", "سگ کوچک"],
            ["die Katze", "das Kätzchen", "die Kätzchen", "گربهٔ کوچک"],
            ["das Haus", "das Häuschen", "die Häuschen", "خانهٔ کوچک"],
            ["der Baum", "das Bäumchen", "die Bäumchen", "درخت کوچک"],
            ["die Blume", "das Blümchen", "die Blümchen", "گل کوچک"],
            ["das Brot", "das Brötchen", "die Brötchen", "نان کوچک"],
        ],
        "note_fa": "همهٔ اسم‌های -chen خنثی‌اند و جمعشان با مفرد یکسان است؛ در صورت امکان Umlaut می‌گیرند و e پایانی حذف می‌شود.",
    },
}

TOPICS = {
    5: (
        topic(
            "b1-l05-nullartikel",
            "صفت بدون آرتیکل — Adjektivdeklination nach Nullartikel",
            "در آگهی‌های شغلی و گفت‌وگو دربارهٔ کار، اسم‌ها اغلب بدون آرتیکل می‌آیند: gute Arbeit، nette Kollegen، qualifiziertes Personal. صفت خودش جنس، حالت و عدد را نشان می‌دهد.",
            "وقتی پیش از اسم آرتیکل معین یا نامعین نمی‌آید، صفت پایانهٔ قوی می‌گیرد؛ این حالت Nullartikel نام دارد. پایانه‌ها همان پایانهٔ آرتیکل معین‌اند: مذکر -er، خنثی -es، مؤنث -e و جمع -e. نمونه: guter Job، gutes Team، gute Arbeit، gute Kollegen.\n"
            "در Akkusativ فقط مذکر پایانهٔ -en می‌گیرد: Ich suche guten Kaffee. خنثی، مؤنث و جمع بدون تغییر می‌مانند: gutes Personal، gute Arbeit، freundliche Kollegen.\n"
            "در Dativ مذکر و خنثی -em می‌گیرند، مؤنث -er و جمع -en: mit gutem Grund، aus nettem Team، mit freundlicher Kollegin، mit netten Kollegen.\n"
            "پایانه را با آرتیکل اشتباه نگیر: «Gute Arbeit» درست است، نه «guter Arbeit». وقتی آرتیکل می‌آید، صفت پایانهٔ ضعیف می‌گیرد: der nette Kollege، ein netter Kollege.",
            """
Ich suche _ Mitarbeiter für das Team.|qualifizierte/qualifizierter/qualifiziertes/qualifizierten|من برای تیم کارمندهای متخصص می‌خواهم.|Mitarbeiter جمع است و در Akkusativ بدون آرتیکل پایانهٔ -e می‌گیرد.
Mit _ Kollegen macht die Arbeit Spaß.|netten/netter/nette/nettes|با همکاران مهربان کار لذت بیشتری دارد.|Kollegen جمع است و پس از mit در Dativ پایانهٔ -en می‌گیرد.
Das Unternehmen bietet _ Arbeitsplätze.|sichere/sicherer/sicheres/sicheren|شرکت شغل‌های امن ارائه می‌دهد.|Arbeitsplätze جمع است و در Akkusativ پایانهٔ -e می‌گیرد.
Für diese Stelle brauchen wir _ Personal.|qualifiziertes/qualifizierte/qualifizierten/qualifiziert|برای این موقعیت به کارکنان متخصص نیاز داریم.|Personal خنثی است و در Akkusativ بدون آرتیکل پایانهٔ -es می‌گیرد.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(5, 1),
        ),
        topic(
            "b1-l05-nicht-nur-sondern-auch",
            "نه تنها … بلکه — nicht nur … sondern auch",
            "در مصاحبهٔ کاری و گزارش دربارهٔ شغل، افراد دو ویژگی یا دو بخش از تجربه‌شان را با nicht nur … sondern auch کنار هم می‌گذارند: نه تنها منظم، بلکه خلاق؛ نه تنها در دفتر، بلکه در خانه.",
            "ساختار «nicht nur A, sondern auch B» یعنی «نه تنها A، بلکه B». بخش اول با nicht nur شروع می‌شود، ویرگول می‌آید و بخش دوم با sondern auch ادامه پیدا می‌کند. بخش دوم چیزی را اضافه می‌کند و بخش اول را نفی نمی‌کند.\n"
            "هر دو بخش باید هم‌نوع باشند: دو صفت (nicht nur zuverlässig, sondern auch engagiert)، دو اسم (nicht nur Deutsch, sondern auch Englisch) یا دو عبارت (nicht nur im Büro, sondern auch zu Hause).\n"
            "اگر بخش دوم جملهٔ کامل باشد، ترتیب عادی جمله حفظ می‌شود: Nicht nur sie arbeitet hier, sondern auch er arbeitet hier. در جمله‌های کوتاه بخش دوم را با حذف تکرار کوتاه می‌کنیم: Sie ist nicht nur geduldig, sondern auch kreativ.\n"
            "«nicht nur … aber auch» غلط است؛ همیشه sondern auch می‌آید. ویرگول پیش از sondern را فراموش نکن و بخش دوم را با auch تنها شروع نکن.",
            """
Sie ist nicht nur zuverlässig, _ auch engagiert.|sondern/aber/als/und|او نه تنها قابل‌اعتماد، بلکه فعال است.|بخش دوم این الگو با sondern auch می‌آید.
Er spricht nicht nur Deutsch, sondern _ Englisch.|auch/nur/als/und|او نه تنها آلمانی، بلکه انگلیسی هم حرف می‌زند.|پس از sondern واژهٔ auch لازم است.
Ich arbeite nicht nur im Büro, sondern auch _ Hause.|zu/im/am/nach|من نه تنها در دفتر، بلکه در خانه هم کار می‌کنم.|عبارت مکانی درست zu Hause است.
Das Praktikum bietet nicht nur Erfahrung, sondern auch _.|Kontakte/Kontakt/Kontakten/Kontaktes|کارآموزی نه تنها تجربه، بلکه ارتباط‌های تازه هم می‌دهد.|اسم دوم هم‌نوع با Erfahrung و در Akkusativ جمع: Kontakte.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(5, 2),
        ),
        topic(
            "b1-l05-sowohl-als-auch",
            "هم … و هم — sowohl … als auch",
            "در گزارش کاری و مصاحبه، دو مکان، دو وظیفه یا دو ویژگی هم‌زمان مطرح می‌شوند: هم در مهدکودک و هم در بخش نوزادان، هم با کودکان و هم با والدین. برای این برابری از sowohl … als auch استفاده می‌شود.",
            "ساختار «sowohl A als auch B» یعنی «هم A و هم B». برخلاف nicht nur … sondern auch، هر دو بخش هم‌وزن‌اند و تأکید ویژه‌ای روی بخش دوم نیست. بخش‌ها باید از یک نوع باشند: دو اسم، دو عبارت مکانی، دو صفت یا دو فعل. معمولاً ویرگول لازم نیست.\n"
            "حرف اضافه را برای هر دو بخش تکرار کن: sowohl mit Kindern als auch mit Eltern، sowohl im Büro als auch zu Hause. اگر حرف اضافه مشترک است، تکرار آن روشن‌تر است.\n"
            "دو صفت: Die Stelle ist sowohl interessant als auch sicher. دو فعل: Sie kann sowohl gut erklären als auch geduldig zuhören. بخش دوم همیشه با als auch می‌آید، نه با und.\n"
            "برای فهرست کردن دو چیز هم‌ارز از sowohl … als auch استفاده کن؛ برای اضافه کردن نکتهٔ مهم‌تر از nicht nur … sondern auch. «sowohl … wie auch» در این درس غلط شمرده می‌شود.",
            """
Madina arbeitet sowohl in der Kinderkrippe _ auch im Kindergarten.|als/wie/und/oder|مادینا هم در بخش نوزادان و هم در مهدکودک کار می‌کند.|بخش دوم الگو با als auch می‌آید، نه با und.
Er spricht sowohl Deutsch _ auch Englisch.|als/wie/und/mit|او هم آلمانی و هم انگلیسی صحبت می‌کند.|پیوند درست als auch است.
Das Team ist sowohl nett _ auch professionell.|als/wie/und/oder|تیم هم مهربان و هم حرفه‌ای است.|دو صفت هم‌وزن با als auch وصل می‌شوند.
Sie arbeitet sowohl mit Kindern _ auch mit Eltern.|als/wie/und/oder|او هم با کودکان و هم با والدین کار می‌کند.|هر دو بخش با حرف اضافهٔ کامل و پیوند als auch می‌آیند.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(5, 3),
        ),
        topic(
            "b1-l05-chen",
            "اسم کوچک با -chen — Nomen + -chen",
            "در گفت‌وگوهای دوستانه و متن‌های ساده، آلمانی‌ها چیزها را کوچک‌تر و دوست‌داشتنی‌تر می‌کنند: das Haus → das Häuschen، der Hund → das Hündchen. این پسوند در نام‌های محبت‌آمیز و حیوانات خانگی هم زیاد دیده می‌شود.",
            "با افزودن پسوند -chen به اسم، اسم کوچک‌سازی‌شده می‌سازیم. این اسم همیشه خنثی است و آرتیکل das می‌گیرد. جمع آن با مفرد یکسان است: das Häuschen → die Häuschen، das Hündchen → die Hündchen.\n"
            "اگر در ریشهٔ اسم a، o یا u باشد، معمولاً Umlaut می‌گیرد: Haus → Häuschen، Hund → Hündchen، Blume → Blümchen. اگر Umlaut ممکن نباشد، اسم بدون تغییر می‌ماند: Tisch → Tischchen، Fenster → Fensterchen.\n"
            "اسم‌های مختوم به -e اغلب این e را از دست می‌دهند: Katze → Kätzchen، Blume → Blümchen، Tüte → Tütchen. -chen معنی کوچکی و اغلب محبت می‌دهد: ein süßes Kätzchen، ein bisschen Geduld.\n"
            "پسوند همیشه -chen است، نه -schen یا -gen. آرتیکل اسم پایه را کپی نکن: der Hund → das Hündchen. در تلفظ، ch نرم است مثل «ich»؛ آن را مثل k تلفظ نکن: Hündchen، نه «Hündken».",
            """
Das _ schläft in seinem Körbchen.|Hündchen/Hundchen/Hündlein/Hundes|سگ کوچک در سبدش خوابیده است.|Hund + -chen با Umlaut: das Hündchen.
Die Katze heißt auf Deutsch _.|Kätzchen/Katzchen/Kätzen/Katzlein|گربه به آلمانی Kätzchen نام دارد.|Katze + -chen؛ e پایانی حذف و Umlaut اضافه می‌شود.
Im Garten wächst ein kleines _.|Bäumchen/Baumchen/Bäumlein/Bäume|در باغ یک درخت کوچک رشد می‌کند.|Baum + -chen با Umlaut: das Bäumchen.
Zum Frühstück esse ich ein _.|Brötchen/Brotchen/Brötlein/Brote|برای صبحانه یک نان کوچک می‌خورم.|Brot + -chen با Umlaut: das Brötchen.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(5, 4),
        ),
    ),
}

# b1_topic_spec may be imported after this module, so its bottom merge would see
# no tables. Publish them to the shared map explicitly.
_SHARED_TABLES.update(REFERENCE_TABLES)
