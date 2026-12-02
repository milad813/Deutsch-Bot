"""Grammar-hub topics for Starten wir B1, Lektion 1 — Fremde Sprachen (KB S.9–20)."""

from .b1_topic_spec import topic

DRILLS = {
    "b1-l01-infinitiv-mit-zu": """
Ich habe vor, eine neue Sprache _ lernen.|zu/um/mit/ohne|قصد دارم یک زبان جدید یاد بگیرم.|بعد از vorhaben جملهٔ دوم با مصدر و zu می‌آید و zu پیش از مصدر در پایان جمله می‌نشیند.
Es ist nicht leicht, jeden Tag früh _.|aufzustehen/aufstehen/zu aufstehen/aufgestanden|هر روز زود بیدار شدن آسان نیست.|در فعل جداشدنی zu بین پیشوند و ریشه می‌آید: auf-zu-stehen.
Du solltest nicht vergessen, deine Mutter _.|anzurufen/anrufen/zu anrufen/angerufen|نباید فراموش کنی به مادرت زنگ بزنی.|anrufen جداشدنی است؛ zu در وسط می‌آید: an-zu-rufen.
Wir planen, nach Asien _.|zu reisen/reisen/gereist/zu gereist|ما برنامه داریم به آسیا سفر کنیم.|planen هم مثل vorhaben مصدر با zu می‌گیرد و مصدر آخر می‌ماند.
""",
    "b1-l01-trotzdem": """
Ich hatte wenige Wörter, _ habe ich sofort mit den Leuten gesprochen.|trotzdem/deshalb/weil/obwohl|فقط چند واژه می‌دانستم، با این حال فوراً با مردم حرف زدم.|اینجا نتیجه برخلاف انتظار است، پس trotzdem لازم است و بعد از آن فعل صرف‌شده می‌آید.
Es schneit seit zwei Stunden, _ fährt Emilia mit dem Fahrrad in die Stadt.|trotzdem/deshalb/darum/weil|دو ساعت است برف می‌بارد، با این حال امیلیا با دوچرخه به شهر می‌رود.|برف مانع است، ولی سفر انجام می‌شود؛ تضاد با trotzdem بیان می‌شود.
Sprachkurse sind wichtig, _ muss Deutschlernen nicht langweilig sein.|trotzdem/deswegen/obwohl/denn|دوره‌های زبان مهم‌اند، با این حال یاد گرفتن آلمانی نباید خسته‌کننده باشد.|trotzdem جایگاه اول جملهٔ دوم را می‌گیرد و فعل muss بلافاصله بعد از آن می‌آید.
Ich habe wenig Zeit, _ lerne ich zehn Vokabeln am Tag.|trotzdem/weil/denn/dass|وقت کمی دارم، با این حال روزی ده واژه یاد می‌گیرم.|trotzdem حرف ربط وابسته نیست؛ ترتیب عادی جمله را نگه می‌دارد.
""",
    "b1-l01-superlativ": """
Der _ Vorteil ist, dass man mit vielen Menschen sprechen kann.|größte/größten/größter/größtem|بزرگ‌ترین مزیت این است که می‌توان با مردم زیادی صحبت کرد.|Vorteil مذکر است و در Nominativ صفت عالی پایان -e می‌گیرد.
Frankfurt hat den _ Vorteil.|größten/größte/größter/größtem|فرانکفورت بزرگ‌ترین مزیت را دارد.|در Akkusativ مذکر پایان صفت عالی -en است: den größten Vorteil.
Das ist die _ Frage.|wichtigste/wichtigsten/wichtigster/wichtigstem|این مهم‌ترین پرسش است.|Frage مؤنث است؛ در Nominativ مؤنث صفت عالی -e می‌گیرد.
Er kommt immer mit dem _ Geschenk.|schönsten/schönste/schönster/schönstem|او همیشه با زیباترین هدیه می‌آید.|در Dativ همهٔ جنس‌ها پایان -en می‌گیرند: dem schönsten Geschenk.
""",
    "b1-l01-nomen-heit-keit": """
Die _ beim Sprachenlernen ist die Zeit.|Schwierigkeit/Schwierigheit/Schwierigkeiten/Schwierigeit|دشواری یادگیری زبان وقت است.|صفت schwierig با -keit اسم می‌شود و اسم مؤنث است: die Schwierigkeit.
Ich habe die _, im Ausland zu arbeiten.|Möglichkeit/Möglichheit/Möglichkeiten/möglich|من این امکان را دارم که در خارج کار کنم.|möglich + -keit → die Möglichkeit؛ پسوند -heit اینجا غلط است.
Mehrsprachigkeit gibt mir mehr _.|Sicherheit/Sicherheiten/sicher/sicherheit|چندزبانگی به من اطمینان بیشتری می‌دهد.|sicher + -heit → die Sicherheit؛ در این معنی جمع نمی‌آید.
In der _ sprechen wir Deutsch.|Öffentlichkeit/Öffentlichkeiten/öffentlich/Öffentlich|در فضای عمومی آلمانی صحبت می‌کنیم.|öffentlich + -keit → die Öffentlichkeit؛ اسم انتزاعی مفرد است.
""",
}

REFERENCE_TABLES = {
    "b1-l01-infinitiv-mit-zu": {
        "headers": ["عبارت", "الگو", "مثال"],
        "rows": [
            ["vorhaben", "vorhaben + ... + zu + مصدر", "Ich habe vor, eine neue Sprache zu lernen."],
            ["planen", "planen + ... + zu + مصدر", "Wir planen, nach Asien zu reisen."],
            ["es lohnt sich", "es lohnt sich, ... zu ...", "Es lohnt sich, Chinesisch zu lernen."],
            ["Zeit / Lust haben", "haben + ... + zu + مصدر", "Er hat keine Zeit, einen Kurs zu buchen."],
            ["Adjektiv + sein", "es ist leicht / schwer, ... zu ...", "Es ist leicht, eine Sprache zu lernen."],
            ["finden", "ich finde es toll, ... zu ...", "Ich finde es toll, mit Deutschen zu sprechen."],
        ],
        "note_fa": "مصدر با zu در پایان جمله می‌آید؛ در فعل جداشدنی zu بین پیشوند و ریشه می‌نشیند: an-zu-rufen.",
    },
    "b1-l01-trotzdem": {
        "headers": ["جملهٔ اول", "trotzdem", "جملهٔ دوم"],
        "rows": [
            ["Ich hatte nur wenige Wörter,", "trotzdem", "habe ich sofort mit den Leuten gesprochen."],
            ["Natürlich habe ich viele Fehler gemacht,", "trotzdem", "waren die Leute immer nett und freundlich."],
            ["Sprachkurse sind wichtig,", "trotzdem", "muss Deutschlernen nicht langweilig sein."],
            ["Ich habe wenig Zeit,", "trotzdem", "lerne ich zehn Vokabeln am Tag."],
        ],
        "note_fa": "بعد از trotzdem فعل صرف‌شده می‌آید؛ «trotzdem ich lerne» غلط است. deshalb نتیجهٔ منطقی می‌سازد.",
    },
    "b1-l01-superlativ": {
        "headers": ["حالت", "مذکر", "خنثی", "مؤنث", "جمع"],
        "rows": [
            ["Nominativ", "der größte Vorteil", "das schönste Geschenk", "die wichtigste Frage", "die besten Aussichten"],
            ["Akkusativ", "den größten Vorteil", "das schönste Geschenk", "die wichtigste Frage", "die besten Aussichten"],
            ["Dativ", "dem größten Vorteil", "dem schönsten Geschenk", "der wichtigsten Frage", "den besten Aussichten"],
        ],
        "note_fa": "در Nominativ مذکر پایان -e است؛ در Akkusativ مذکر و در Dativ همهٔ حالت‌ها -en می‌گیرند. am فقط در حالت خبری می‌آید.",
    },
    "b1-l01-nomen-heit-keit": {
        "headers": ["صفت", "اسم", "مثال"],
        "rows": [
            ["schwierig", "die Schwierigkeit", "Die Schwierigkeit beim Sprachenlernen ist die Zeit."],
            ["möglich", "die Möglichkeit", "Ich habe die Möglichkeit, im Ausland zu arbeiten."],
            ["sicher", "die Sicherheit", "Mehrsprachigkeit gibt mir mehr Sicherheit."],
            ["frei", "die Freiheit", "Freiheit bedeutet, selbst zu entscheiden."],
            ["gesund", "die Gesundheit", "Gesundheit ist wichtiger als Geld."],
            ["öffentlich", "die Öffentlichkeit", "In der Öffentlichkeit sprechen wir Deutsch."],
        ],
        "note_fa": "اسم‌های ساخته‌شده با -heit و -keit همیشه مؤنث‌اند: die Schwierigkeit، die Möglichkeit، die Sicherheit.",
    },
}

TOPICS = {
    1: (
        topic(
            "b1-l01-infinitiv-mit-zu",
            "مصدر با zu — Infinitiv mit zu",
            "در کلاس B1 بحث دربارهٔ یادگیری زبان و حتی زبان موجودات فضایی است. نیلا می‌گوید قصد دارد یک زبان جدید یاد بگیرد، لئو می‌گوید وقت کافی برای دورهٔ فشرده ندارد এবং هر دو جملهٔ دوم را با مصدر و zu می‌سازند.",
            "بعد از بعضی فعل‌ها، صفت‌ها و اسم‌ها جملهٔ دوم با مصدر و zu ساخته می‌شود. فعل صرف‌شده در جملهٔ اصلی در جایگاه دوم می‌ماند و مصدرِ با zu به پایان جمله می‌رود: Ich habe vor, eine neue Sprache zu lernen. این ساختار جای جملهٔ dass را می‌گیرد و در B1 بسیار پرکاربرد است.\n"
            "عبارت‌های پرکاربرد: vorhaben، planen، vergessen، sich lohnen؛ es ist leicht / schwer / möglich / nützlich؛ ich finde es toll / interessant؛ Zeit haben، Lust haben، Interesse haben. مثال: Wir planen, nach Asien zu reisen. Es ist nützlich, jeden Tag Vokabeln zu lernen.\n"
            "در فعل جداشدنی، zu بین پیشوند و ریشه می‌نشیند و هر دو یک کلمه می‌شوند: anrufen → anzurufen، aufstehen → aufzustehen، einkaufen → einzukaufen، kennenlernen → kennenzulernen. مثال: Du solltest nicht vergessen, deine Mutter anzurufen.\n"
            "برای نفی، nicht پیش از عبارت یا داخل آن می‌آید: Ich habe vor, nicht so viel zu arbeiten. پرسش بله/خیر با همان الگو ساخته می‌شود: Hast du vor, die B1-Prüfung zu machen? Hast du Zeit, einen Intensivkurs zu machen?",
            """
Ich habe vor, die Prüfung _ machen.|zu/um/mit/ohne|قصد دارم آزمون را انجام دهم.|vorhaben جملهٔ دوم را با مصدر و zu می‌سازد و zu آخر می‌ماند.
Es lohnt sich, jeden Tag Vokabeln _ lernen.|zu/um/ohne/nach|ارزشش را دارد که هر روز واژه یاد بگیری.|sich lohnen هم مصدر با zu می‌گیرد.
Er hat keine Zeit, einen Kurs _ buchen.|zu/um/mit/ohne|او وقت ندارد که یک دوره رزرو کند.|بعد از keine Zeit مصدر با zu در پایان جمله می‌آید.
Ich finde es toll, mit Deutschen _ sprechen.|zu/um/ohne/über|به نظر من صحبت کردن با آلمانی‌ها عالی است.|بعد از عبارت ارزشیابی finde es toll مصدر با zu لازم است.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(1, 1),
        ),
        topic(
            "b1-l01-trotzdem",
            "trotzdem — تضاد با «با این حال»",
            "در مقالهٔ «چطور آلمانی یاد بگیریم» یک موجود فضایی به نام Alley از تجربه‌اش می‌گوید: واژه‌های کمی می‌دانست، ولی همان روز اول با مردم حرف زد. او با trotzdem تضاد بین مشکل و نتیجه را بیان می‌کند.",
            "trotzdem یعنی «با این حال، با وجود این». جملهٔ اول مانع یا مشکل را می‌گوید و جملهٔ دوم نتیجه‌ای است که انتظارش را نداری: Ich hatte wenige Wörter, trotzdem habe ich sofort gesprochen. trotzdem قید ربطی است، پس جایگاه اول جملهٔ دوم را می‌گیرد و فعل صرف‌شده بلافاصله بعد از آن می‌آید.\n"
            "اگر جملهٔ دوم با فاعل شروع شود، trotzdem می‌تواند بعد از فاعل هم بیاید: Ich hatte wenige Wörter, ich habe trotzdem sofort gesprochen. این حالت تأکید کمتری دارد، ولی ساختار درست است.\n"
            "trotzdem را با deshalb، obwohl و denn اشتباه نگیر. deshalb نتیجهٔ منطقی می‌سازد، trotzdem نتیجهٔ غیرمنتظره. obwohl حرف ربط وابسته است و فعل را به پایان می‌فرستد: Obwohl ich wenig Zeit habe, lerne ich jeden Tag. denn دلیل را می‌گوید و ترتیب عادی جمله را نگه می‌دارد.\n"
            "نمونه‌های درس: Natürlich habe ich viele Fehler gemacht, trotzdem waren die Leute immer nett und freundlich. Sprachkurse sind wichtig, trotzdem muss Deutschlernen nicht langweilig sein. Ich habe wenig Zeit, trotzdem lerne ich zehn Vokabeln am Tag.",
            """
Ich war sehr müde, _ bin ich in den Kurs gegangen.|trotzdem/deshalb/weil/obwohl|خیلی خسته بودم، با این حال به کلاس رفتم.|خستگی مانع بود، ولی رفتن انجام شد؛ trotzdem تضاد می‌سازد.
Natürlich habe ich viele Fehler gemacht, _ waren die Leute immer nett.|trotzdem/deshalb/weil/denn|البته اشتباه‌های زیادی کردم، با این حال مردم همیشه مهربان بودند.|بعد از trotzdem فعل waren و سپس فاعل die Leute می‌آید.
Ich habe keine Zeit, _ lerne ich jeden Tag zehn Minuten.|trotzdem/deswegen/weil/obwohl|وقت ندارم، با این حال هر روز ده دقیقه یاد می‌گیرم.|trotzdem جملهٔ دوم را با فعل در جایگاه دوم می‌سازد.
Das Wetter war schlecht, _ sind wir gewandert.|trotzdem/deshalb/weil/denn|هوا بد بود، با این حال پیاده‌روی کردیم.|نتیجه برخلاف انتظار است؛ deshalb اینجا معنی را عوض می‌کند.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(1, 2),
        ),
        topic(
            "b1-l01-superlativ",
            "صفت عالی با آرتیکل — Adjektivdeklination im Superlativ",
            "در گفت‌وگو دربارهٔ چندزبانگی هر کس مهم‌ترین نکته را می‌گوید: بزرگ‌ترین مزیت، مهم‌ترین موضوع، بهترین چشم‌انداز شغلی. همهٔ این‌ها صفت عالی قبل از اسم دارند.",
            "صفت عالی (Superlativ) وقتی قبل از اسم می‌آید، مثل هر صفت دیگری پایان می‌گیرد و پیش از آن همیشه آرتیکل معین یا Possessivartikel می‌آید: der größte Vorteil، das schönste Geschenk، die wichtigste Frage، die besten Aussichten. پایان صفت به حالت، جنس و عدد بستگی دارد.\n"
            "ساخت صفت عالی: پایه + -ste؛ groß → größte، schön → schönste، wichtig → wichtigste، interessant → interessanteste. چند صفت بی‌قاعده‌اند: gut → beste، viel → meiste. صفت عالی هرگز با am پیش از اسم نمی‌آید؛ am فقط در حالت خبری است: Der Vorteil ist am größten.\n"
            "در Nominativ مذکر پایان -e دارد: der größte Vorteil. در Akkusativ فقط مذکر -en می‌گیرد: den größten Vorteil؛ خنثی و مؤنث تغییری ندارند: das schönste Geschenk، die wichtigste Frage. جمع در Nominativ و Akkusativ -en دارد: die besten Aussichten.\n"
            "در Dativ همهٔ پایان‌ها -en می‌شوند: dem größten Vorteil، dem schönsten Geschenk، der wichtigsten Frage، den besten Aussichten. در جمع Dativ خود اسم هم -n می‌گیرد. جنس آرتیکل را با اسم هماهنگ کن؛ «der wichtigste Frage» غلط است چون Frage مؤنث است.",
            """
Das _ Thema für mich ist, einen Job zu finden.|wichtigste/wichtigsten/wichtigster/wichtigstem|مهم‌ترین موضوع برای من پیدا کردن کار است.|Thema خنثی است؛ در Nominativ خنثی صفت عالی -e می‌گیرد.
Sie ist die _ Frau der Welt.|glücklichste/glücklichsten/glücklichster/glücklichstem|او خوشبخت‌ترین زن دنیاست.|Frau مؤنث است و در Nominativ پایان -e می‌گیرد.
Wir haben die _ Aussichten auf einen guten Job.|besten/beste/bester/bestem|ما بهترین چشم‌انداز برای یک شغل خوب را داریم.|Aussichten جمع است؛ در Nominativ جمع صفت عالی -en می‌گیرد.
Meine _ Herausforderung ist das Sprechen.|größte/größten/größter/größtem|بزرگ‌ترین چالش من صحبت کردن است.|با Possessivartikel meine در Nominativ مؤنث پایان -e است.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(1, 3),
        ),
        topic(
            "b1-l01-nomen-heit-keit",
            "اسم‌سازی از صفت — Adjektiv → Nomen mit -heit/-keit",
            "در مقالهٔ یادگیری زبان، نویسنده از Schwierigkeit، Möglichkeit، Sicherheit و Freiheit حرف می‌زند. همهٔ این اسم‌ها از صفت ساخته شده‌اند و به یادگیری زبان مربوط‌اند.",
            "بسیاری از اسم‌های انتزاعی آلمانی از صفت ساخته می‌شوند. دو پسوند پرکاربرد -heit و -keit هستند و اسم ساخته‌شده همیشه مؤنث است: die Schwierigkeit، die Möglichkeit، die Sicherheit، die Freiheit. این اسم‌ها مفهوم صفت را به یک اسم انتزاعی تبدیل می‌کنند.\n"
            "صفت + -heit: sicher → die Sicherheit، frei → die Freiheit، gesund → die Gesundheit، schön → die Schönheit، krank → die Krankheit. صفت + -keit: schwierig → die Schwierigkeit، möglich → die Möglichkeit، wirklich → die Wirklichkeit، höflich → die Höflichkeit، pünktlich → die Pünktlichkeit.\n"
            "انتخاب پسوند قاعدهٔ ساده دارد: صفت‌هایی که به -ig، -lich یا -bar ختم می‌شوند معمولاً -keit می‌گیرند؛ صفت‌های کوتاه بیشتر -heit. پس möglich → Möglichkeit، ولی frei → Freiheit. شکل غلط «Schwierigheit» یا «Möglichheit» رایج است؛ پسوند درست را حفظ کن.\n"
            "جمع این اسم‌ها با -en ساخته می‌شود: die Schwierigkeiten، die Möglichkeiten. در جمله با آرتیکل مؤنث می‌آیند: Die Schwierigkeit beim Sprachenlernen ist die Zeit. Ich habe die Möglichkeit, im Ausland zu arbeiten. صفت را همیشه همراه اسمش حفظ کن: schwierig – die Schwierigkeit.",
            """
Die _ der Sprache liegt in ihrer Musik.|Schönheit/Schönheiten/schön/Schönheits|زیبایی زبان در موسیقی آن است.|schön + -heit → die Schönheit؛ اینجا مفرد لازم است.
Freiheit bedeutet, selbst zu _.|entscheiden/entscheide/entschieden/entscheidest|آزادی یعنی خودت تصمیم بگیری.|بعد از zu مصدر می‌آید: zu entscheiden.
Die Höflichkeit und _ sind im Kurs wichtig.|Freundlichkeit/Freundlichkeiten/freundlich/Freundlichs|ادب و مهربانی در دوره مهم هستند.|freundlich + -keit → die Freundlichkeit؛ اسم مؤنث است.
Pünktlichkeit ist hier im Sprachkurs _.|wichtig/wichtige/wichtiger/wichtigste|وقت‌شناسی اینجا در دورهٔ زبان مهم است.|صفت خبری بدون پایان می‌آید: ist wichtig.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(1, 4),
        ),
    ),
}
