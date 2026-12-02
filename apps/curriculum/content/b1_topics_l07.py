"""Grammar-hub topics for Starten wir B1, Lektion 7 — Stark im Leben (KB S.81–92)."""

from .b1_topic_spec import topic

DRILLS = {
    "b1-l07-irreale-wenn": """
Wenn ich Zeit _, würde ich mehr lesen.|hätte/habe/hatte/hattest|اگر وقت داشتم، بیشتر می‌خواندم.|شرط غیرواقعی در جملهٔ wenn با Konjunktiv II ساخته می‌شود: hätte.
Wenn es die Streetworker nicht _, hätten wir mehr Probleme.|gäbe/gibt/geben/gebe|اگر مددکاران خیابانی نبودند، مشکلات بیشتری داشتیم.|Konjunktiv II از geben شکل gäbe است.
Wenn ich nicht geduldig _, würde ich den Beruf nicht schaffen.|wäre/bin/war/ware|اگر صبور نبودم، این حرفه را انجام نمی‌دادم.|sein در Konjunktiv II به wäre تبدیل می‌شود.
Ich würde mehr helfen, wenn ich mehr Zeit _.|hätte/habe/haben/hatte|اگر وقت بیشتری داشتم، بیشتر کمک می‌کردم.|جملهٔ wenn در پایان فعل hätte می‌گیرد؛ جملهٔ اصلی würde + مصدر دارد.
""",
    "b1-l07-als": """
Als ich mich _, sah ich einen starken Mann.|umdrehte/umdrehen/umdreht/umdrehst|وقتی برگشتم، مردی قوی دیدم.|فعل جملهٔ als در پایان و در گذشته می‌آید: umdrehte.
Als die Schläger den Mann _, rannten sie sofort weg.|sahen/sehen/sieht/sah|وقتی دعوایی‌ها آن مرد را دیدند، فوراً فرار کردند.|فعل جملهٔ وابستهٔ als به پایان می‌رود: sahen.
Als ich klein _, wollte ich eine Katze haben.|war/bin/ist/wäre|وقتی کوچک بودم، می‌خواستم گربه داشته باشم.|برای رویداد یک‌بارهٔ گذشته als می‌آید و فعل آخر می‌نشیند.
Ich hörte einen lauten Schrei, als ich nach Hause _.|ging/gehe/gehen/gegangen|وقتی به خانه می‌رفتم، فریاد بلندی شنیدم.|جملهٔ اصلی اول؛ جملهٔ als بعد از ویرگول با فعل در پایان.
""",
    "b1-l07-weder-noch": """
Ich habe _ Zeit noch Geld.|weder/entweder/sowohl/nicht|نه وقت دارم نه پول.|weder … noch هر دو جزء را نفی می‌کند و nicht لازم ندارد.
Wir brauchen weder Fleisch _ Wurst.|noch/oder/und/auch|ما نه گوشت لازم داریم نه سوسیس.|بعد از weder همیشه noch می‌آید، نه oder یا und.
Das ist weder gut für die Menschen _ für die Tiere.|noch/oder/sowohl/auch|این نه برای مردم خوب است نه برای حیوانات.|حرف اضافهٔ für برای هر دو اسم تکرار می‌شود و جزء دوم با noch.
Er kann weder gut lesen _ gut schreiben.|noch/oder/und/als|او نه خوب می‌خواند نه خوب می‌نویسد.|weder و noch دو فعل را همزمان نفی می‌کنند.
""",
    "b1-l07-indem": """
Ich schütze die Umwelt, _ ich Müll trenne.|indem/dass/wenn/als|من با تفکیک زباله از محیط زیست محافظت می‌کنم.|indem روش رسیدن به نتیجه را نشان می‌دهد و فعل آخر می‌آید.
Man kann Benzin sparen, _ man langsamer fährt.|indem/als/wenn/weil|با آهسته‌تر رانندگی کردن می‌توان در بنزین صرفه‌جویی کرد.|جملهٔ indem روش صرفه‌جویی را می‌گوید و فعل fährt آخر است.
Du bleibst hip, _ du unseren Becher benutzt.|indem/wenn/als/dass|با استفاده از فنجان ما مدرن می‌مانی.|نتیجه در جملهٔ اصلی و روش با indem در جملهٔ وابسته.
Ich spare Wasser, _ ich kürzer dusche.|indem/als/wenn/obwohl|من با دوش گرفتن کوتاه‌تر در آب صرفه‌جویی می‌کنم.|فعل جملهٔ indem در پایان جملهٔ وابسته می‌آید.
""",
}

REFERENCE_TABLES = {
    "b1-l07-irreale-wenn": {
        "headers": ["فعل", "Konjunktiv II", "مثال"],
        "rows": [
            ["haben", "hätte", "Wenn ich Zeit hätte, würde ich mehr lesen."],
            ["sein", "wäre", "Wenn ich nicht geduldig wäre, würde ich den Beruf nicht schaffen."],
            ["geben", "gäbe", "Wenn es die Streetworker nicht gäbe, hätten wir mehr Probleme."],
            ["werden", "würde + مصدر", "Ich würde mehr helfen."],
            ["können", "könnte", "Wenn ich könnte, würde ich sofort anfangen."],
            ["müssen", "müsste", "Wenn ich müsste, würde ich es tun."],
        ],
        "note_fa": "در جملهٔ wenn فعل صرف‌شده به پایان می‌رود و جملهٔ اصلی بعد از ویرگول با فعل شروع می‌شود؛ هر دو جمله Konjunktiv II دارند.",
    },
    "b1-l07-als": {
        "headers": ["جملهٔ als (Nebensatz)", "جملهٔ اصلی", "معنی"],
        "rows": [
            ["Als ich mich umdrehte,", "sah ich einen starken Mann.", "وقتی برگشتم، مردی قوی دیدم."],
            ["Als die Schläger ihn sahen,", "rannten sie sofort weg.", "وقتی دعوایی‌ها او را دیدند، فوراً فرار کردند."],
            ["Als ich klein war,", "wollte ich eine Katze haben.", "وقتی کوچک بودم، می‌خواستم گربه داشته باشم."],
            ["Als ich die Stelle bekam,", "war ich sehr glücklich.", "وقتی آن شغل را گرفتم، خیلی خوشحال بودم."],
            ["Als ich wieder hinschaute,", "war er schon weg.", "وقتی دوباره نگاه کردم، او رفته بود."],
        ],
        "note_fa": "als برای رویداد یک‌بارهٔ گذشته است؛ wenn برای تکرار در گذشته، حال یا آینده به کار می‌رود.",
    },
    "b1-l07-weder-noch": {
        "headers": ["ساختار", "مثال", "معنی"],
        "rows": [
            ["weder + اسم + noch + اسم", "Ich habe weder Zeit noch Geld.", "نه وقت دارم نه پول."],
            ["weder + اسم + noch + اسم", "Wir brauchen weder Fleisch noch Wurst.", "ما نه گوشت لازم داریم نه سوسیس."],
            ["weder + حرف اضافه ... noch + حرف اضافه ...", "Das ist weder für die Menschen noch für die Tiere gut.", "این نه برای مردم خوب است نه برای حیوانات."],
            ["weder + صفت قیدی + noch + صفت قیدی", "Er kann weder gut lesen noch gut schreiben.", "او نه خوب می‌خواند نه خوب می‌نویسد."],
            ["weder ... noch در ابتدای جمله", "Weder Zeit noch Geld habe ich.", "نه وقت دارم نه پول."],
        ],
        "note_fa": "weder … noch خودش منفی است؛ nicht، kein، oder یا und اضافه نمی‌شود.",
    },
    "b1-l07-indem": {
        "headers": ["جملهٔ اصلی (نتیجه)", "جملهٔ indem (روش)", "معنی"],
        "rows": [
            ["Ich schütze die Umwelt,", "indem ich Müll trenne.", "من با تفکیک زباله از محیط زیست محافظت می‌کنم."],
            ["Man kann Benzin sparen,", "indem man langsamer fährt.", "با آهسته‌تر رانندگی کردن می‌توان در بنزین صرفه‌جویی کرد."],
            ["Du bleibst hip,", "indem du unseren Becher benutzt.", "با استفاده از فنجان ما مدرن می‌مانی."],
            ["Ich spare Wasser,", "indem ich kürzer dusche.", "من با دوش گرفتن کوتاه‌تر در آب صرفه‌جویی می‌کنم."],
            ["Ich lebe gesünder,", "indem ich weniger Fleisch esse.", "من با کمتر گوشت خوردن سالم‌تر زندگی می‌کنم."],
        ],
        "note_fa": "فعل جملهٔ indem در پایان می‌آید؛ اگر جملهٔ indem اول باشد، بعد از ویرگول فعل جملهٔ اصلی و سپس فاعل می‌آید.",
    },
}

TOPICS = {
    7: (
        topic(
            "b1-l07-irreale-wenn",
            "شرط غیرواقعی با wenn — irreale Bedingungssätze",
            "یولیان، مددکار خیابانی در وین، در سمینار «مشکلات شهر» از کارش می‌گوید. او با wenn و Konjunktiv II توضیح می‌دهد چه می‌شد اگر صبور نبود، اگر همدلی نداشت یا اگر مددکاران خیابانی وجود نداشتند.",
            "برای شرطی که واقعی نیست یا فقط در تصور وجود دارد، در جملهٔ wenn و جملهٔ اصلی از Konjunktiv II استفاده می‌کنیم: Wenn ich keine Empathie hätte, wäre ich kein guter Streetworker. فعل جملهٔ wenn به پایان می‌رود و فعل جملهٔ اصلی بعد از ویرگول جای دوم را می‌گیرد.\n"
            "سه فعل کلیدی Konjunktiv II عبارت‌اند از hätte (از haben)، wäre (از sein) و würde + مصدر. افعال وجهی شکل خودشان را دارند: könnte، müsste، dürfte، sollte. بعضی فعل‌های قوی هم شکل خاص دارند: geben → gäbe، kommen → käme، wissen → wüsste.\n"
            "اگر جملهٔ wenn اول بیاید، بعد از ویرگول فعل جملهٔ اصلی و سپس فاعل می‌آید: Wenn ich Geduld hätte, würde ich die Arbeit schaffen. اگر جملهٔ اصلی اول بیاید، ترتیب عادی است: Ich würde die Arbeit nicht schaffen, wenn ich nicht geduldig wäre.\n"
            "شرط واقعی و ممکن با حال ساده می‌آید (Wenn ich Zeit habe, komme ich)، ولی شرط خیالی Konjunktiv II می‌خواهد (Wenn ich Zeit hätte, käme ich). گذشتهٔ غیرواقعی هم با hätte/wäre + Partizip II ساخته می‌شود: Wenn ich mehr gelernt hätte, hätte ich die Prüfung bestanden.",
            """
Wenn ich keine Empathie _, wäre ich kein guter Streetworker.|hätte/habe/hatte/hattest|اگر همدلی نداشتم، مددکار خیابانی خوبی نبودم.|جملهٔ wenn با hätte و جملهٔ اصلی با wäre در Konjunktiv II می‌آید.
Wenn du kein Auto _, würdest du öfter das Fahrrad benutzen.|hättest/hast/hattest/hätte|اگر ماشین نداشتی، بیشتر از دوچرخه استفاده می‌کردی.|فاعل du در Konjunktiv II شکل hättest می‌گیرد.
Wenn wir mehr Polizei _, wäre das sicher ein Vorteil.|hätten/haben/hatten/hätte|اگر پلیس بیشتری داشتیم، مطمئناً مزیتی بود.|با فاعل wir شکل hätten می‌آید و جملهٔ اصلی wäre دارد.
Wenn ich nicht gerne draußen _, wäre das der falsche Job für mich.|wäre/bin/war/wären|اگر دوست نداشتم بیرون باشم، این شغل برای من اشتباه بود.|sein در Konjunktiv II با فاعل ich به wäre تبدیل می‌شود.
            """,
            supplement=(7, 1),
            drills=DRILLS,
            tables=REFERENCE_TABLES,
        ),
        topic(
            "b1-l07-als",
            "رویداد گذشته با als — Konnektor als",
            "خانم کلاین در برنامهٔ رادیویی «واقعیت و خیال» تعریف می‌کند که شب گذشته در زیرگذر شاهد دعوا بود. وقتی می‌خواست پلیس را صدا کند صدای فریادی شنید و وقتی برگشت، مردی نقاب‌دار دید.",
            "als یک حرف ربط زمانی است و رویداد یک‌باره در گذشته را نشان می‌دهد: Als ich mich umdrehte, sah ich einen starken Mann. جملهٔ als وابسته است و فعل آن به پایان می‌رود.\n"
            "اگر جملهٔ als اول بیاید، بعد از ویرگول فعل جملهٔ اصلی و سپس فاعل می‌آید: Als die Schläger den Mann sahen, rannten sie sofort weg. اگر جملهٔ اصلی اول باشد، ترتیب عادی است: Ich hörte einen lauten Schrei, als ich gerade die Nummer wählen wollte.\n"
            "als را با wenn اشتباه نگیر: als فقط برای گذشتهٔ یک‌باره است، ولی wenn برای تکرار در گذشته، حال یا آینده به کار می‌رود. مقایسه کن: Als ich klein war, wollte ich eine Katze haben. در برابر Immer wenn ich in Berlin war, habe ich Tom getroffen.\n"
            "für گذشتهٔ یک‌باره هرگز wenn نمی‌آید. als برای یک لحظه یا دورهٔ مشخص در گذشته است: Als ich fünf Jahre alt war, zogen wir nach München. Als ich die Stelle bekam, war ich sehr glücklich.",
            """
Als ich gerade die Nummer wählen _, hörte ich einen lauten Schrei.|wollte/will/wollen/wolltest|وقتی می‌خواستم شماره بگیرم، فریاد بلندی شنیدم.|فعل جملهٔ als در پایان و در گذشته می‌آید: wollte.
Als ich mit dem Studium _, boten nur wenige Hochschulen das Fach an.|anfing/anfangen/anfängt/anfingst|وقتی تحصیل را شروع کردم، فقط دانشگاه‌های کمی این رشته را داشتند.|فعل جداشدنی در جملهٔ وابسته به هم می‌چسبد: anfing.
Als ich wieder _, war er schon weg.|hinschaute/hinschauen/hinschaut/hinschaust|وقتی دوباره نگاه کردم، او رفته بود.|فعل جملهٔ als در پایان صرف می‌شود: hinschaute.
Als die Schläger den Mann _, rannten sie sofort weg.|sahen/sieht/sehen/sah|وقتی دعوایی‌ها مرد را دیدند، فوراً فرار کردند.|فعل جملهٔ وابسته در پایان و جمع گذشته: sahen.
            """,
            supplement=(7, 2),
            drills=DRILLS,
            tables=REFERENCE_TABLES,
        ),
        topic(
            "b1-l07-weder-noch",
            "نفی دوگانه — weder … noch",
            "در متن «نکات محیط زیست» نویسنده توضیح می‌دهد که آلمانی‌ها سالی ۶۰ کیلو گوشت می‌خورند. او می‌گوید ما نه گوشت لازم داریم نه سوسیس، و زباله‌ها نه به محیط زیست کمک می‌کنند نه به کیف پول.",
            "weder … noch یعنی «نه ... نه ...» و دو چیز را همزمان نفی می‌کند: Ich habe weder Zeit noch Geld. weder قبل از جزء اول و noch قبل از جزء دوم می‌آید و هیچ nicht یا kein دیگری لازم نیست، چون خود این ساختار جمله را منفی می‌کند.\n"
            "این ساختار جای دو جملهٔ منفی جدا را می‌گیرد: Ich trinke keinen Kaffee und keinen Tee. → Ich trinke weder Kaffee noch Tee. اگر جمله با weder شروع شود، فعل جایگاه دوم را نگه می‌دارد: Weder Zeit noch Geld habe ich.\n"
            "اگر هر دو اسم حرف اضافهٔ یکسان بگیرند، آن را تکرار می‌کنیم: weder für die Menschen noch für die Tiere، weder in Berlin noch in München، weder mit dem Bus noch mit der Bahn. حالت اسم را با حرف اضافه هماهنگ کن.\n"
            "weder … noch را با sowohl … als auch (هر دو مثبت) و nicht nur … sondern auch (جزء دوم اضافه) اشتباه نگیر. در weder … noch هرگز oder یا und نمی‌آید و «nicht weder» غلط است.",
            """
Ich trinke _ Kaffee noch Tee.|weder/entweder/sowohl/nicht|من نه قهوه می‌نوشم نه چای.|weder جزء اول را نفی می‌کند و جملهٔ دیگری nicht لازم ندارد.
Sie hat _ Schwester noch Bruder.|weder/nicht/kein/ohne|او نه خواهر دارد نه برادر.|اسم‌ها بدون آرتیکل منفی می‌شوند؛ not needed kein.
Ich nehme _ Milch noch Zucker.|weder/keine/nicht/ohne|من نه شیر می‌ریزم نه شکر.|weder پیش از اسم اول و noch پیش از اسم دوم.
Es fahren _ U-Bahnen noch S-Bahnen.|weder/nicht/keine/ohne|نه متروها حرکت می‌کنند نه قطارهای شهری.|weder + جمع + noch + جمع؛ فعل جای دوم می‌ماند.
            """,
            supplement=(7, 3),
            drills=DRILLS,
            tables=REFERENCE_TABLES,
        ),
        topic(
            "b1-l07-indem",
            "روش انجام کار با indem — Konnektor indem",
            "در تبلیغ فنجان چندبارمصرف «Nice Cup» آمده: ما با دور انداختن همه‌چیز تغییر اقلیم را ایجاد می‌کنیم. تبلیغ می‌گوید تو با استفاده از فنجان ما هم مدرن می‌مانی و هم به محیط زیست کمک می‌کنی.",
            "indem یعنی «با ... کردن، از طریق اینکه» و روش یا وسیلهٔ رسیدن به نتیجه را نشان می‌دهد: Wir verursachen den Klimawandel, indem wir alles wegwerfen. جملهٔ indem وابسته است و فعل به پایان می‌رود.\n"
            "اگر جملهٔ indem اول بیاید، بعد از ویرگول فعل جملهٔ اصلی و سپس فاعل می‌آید: Indem wir alles wegwerfen, verursachen wir den Klimawandel. اگر جملهٔ اصلی اول باشد، ترتیب عادی است: Ich schütze die Umwelt, indem ich Müll trenne.\n"
            "معمولاً فاعل جملهٔ اصلی و جملهٔ indem یکی است: Ich helfe den Menschen, indem ich ihnen zuhöre. اگر فاعل‌ها متفاوت باشند، بهتر است از dadurch, dass استفاده کنیم: Ich helfe, dadurch, dass die Stadt mehr Wohnungen baut.\n"
            "indem کوتاه‌تر و در B1 رایج‌تر است؛ dadurch, dass + جملهٔ کامل همان معنی را می‌دهد: Sie schützt die Umwelt dadurch, dass sie Müll trennt. فعل جملهٔ indem هرگز وسط جمله نمی‌آید.",
            """
Ich helfe den Menschen, _ ich ihnen zuhöre.|indem/dass/wenn/als|من با گوش دادن به مردم به آن‌ها کمک می‌کنم.|indem روش کمک کردن را می‌گوید و فعل zuhöre آخر است.
Sie schützt die Umwelt, _ sie Müll trennt.|indem/wenn/als/weil|او با تفکیک زباله از محیط زیست محافظت می‌کند.|جملهٔ اصلی نتیجه و جملهٔ indem روش آن است.
Indem wir alles _, verursachen wir den Klimawandel.|wegwerfen/wegwerft/wegwirft/weggeworfen|با دور انداختن همه‌چیز، ما تغییر اقلیم را ایجاد می‌کنیم.|جملهٔ indem اول؛ فعل جملهٔ اصلی بعد از ویرگول.
Man spart Wasser, _ man kürzer duscht.|indem/als/wenn/obwohl|با کوتاه‌تر دوش گرفتن در آب صرفه‌جویی می‌شود.|فعل جملهٔ وابستهٔ indem در پایان می‌آید: duscht.
            """,
            supplement=(7, 4),
            drills=DRILLS,
            tables=REFERENCE_TABLES,
        ),
    ),
}
