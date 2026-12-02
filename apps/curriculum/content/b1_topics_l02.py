"""Grammar-hub topics for Starten wir B1, Lektion 2 — Paare, Serien & mehr (KB S.21–32)."""

from .b1_topic_spec import REFERENCE_TABLES as _SHARED_TABLES
from .b1_topic_spec import topic

DRILLS = {
    "b1-l02-futur-i": """
Morgen _ wir das Thema diskutieren.|werden/werdet/wird/wirst|فردا دربارهٔ موضوع بحث خواهیم کرد.|با فاعل wir شکل werden می‌آید.
In Zukunft _ man gemütlich von zu Hause aus streamen.|wird/werden/wirst/werdet|در آینده آدم‌ها راحت از خانه استریم خواهند کرد.|فاعل man شکل wird می‌گیرد و مصدر streamen در پایان می‌آید.
Ich vermute, dass das Fernsehen bald verschwinden _.|wird/werden/wirst/werdet|حدس می‌زنم تلویزیون به‌زودی ناپدید شود.|در جملهٔ وابسته با dass فعل صرف‌شدهٔ werden به پایان می‌رود: wird.
Du _ die nächste Folge allein schauen.|wirst/werde/wird/werden|تو قسمت بعدی را تنها تماشا خواهی کرد.|با فاعل du شکل wirst می‌آید.
""",
    "b1-l02-obwohl-waehrend": """
Während des _ habe ich kein Wort verstanden.|Films/Film/Filme/Filmen|در طول فیلم یک کلمه هم نفهمیدم.|Film مذکر است؛ Genitiv: des Films.
Während _ Telefonats habe ich nichts gegessen.|eines/einem/einer/einen|در طول تماس تلفنی چیزی نخوردم.|Telefonat خنثی است؛ Genitiv: eines Telefonats.
Obwohl es schon spät _, schauen wir noch eine Folge.|ist/sind/seid/bist|با اینکه دیر شده است، هنوز یک قسمت دیگر می‌بینیم.|در جملهٔ وابستهٔ obwohl فعل ist به پایان می‌رود.
Sie schaut weiter, obwohl sie die Serie schon _ hat.|gesehen/sieht/sehen/gesehenen|او ادامه می‌دهد، با اینکه سریال را قبلاً دیده است.|Partizip II فعل sehen برابر gesehen است.
""",
    "b1-l02-je-desto": """
Je _ du lernst, desto besser verstehst du den Film.|länger/lange/längst/langsam|هرچه بیشتر یاد بگیری، فیلم را بهتر می‌فهمی.|در ساختار je … desto صفت برتر لازم است: länger.
Je mehr ich am Bildschirm sitze, desto weniger _ ich mich bewegen.|möchte/möchten/möchtest/mochte|هرچه بیشتر جلوی صفحه بنشینم، کمتر می‌خواهم حرکت کنم.|در بخش desto فعل möchten پیش از فاعل ich می‌آید.
Je öfter wir zusammen kochen, desto _ wird der Abend.|gemütlicher/gemütlich/am gemütlichsten/gemütlichsten|هرچه بیشتر با هم آشپزی کنیم، شب دلپذیرتر می‌شود.|بعد از desto صفت برتر می‌آید: gemütlicher.
Je älter ich werde, desto _ werde ich.|ruhiger/ruhig/am ruhigsten/ruhigsten|هرچه بزرگ‌تر می‌شوم، آرام‌تر می‌شوم.|بعد از desto صفت برتر می‌آید: ruhiger.
""",
    "b1-l02-deshalb-darum": """
Die Folge war so spannend, darum _ ich sie noch einmal.|sehe/sieht/sehen/sah|قسمت آن‌قدر هیجان‌انگیز بود که دوباره آن را می‌بینم.|darum + فعل sehe + فاعل ich.
Mein Fernseher ist kaputt, _ kaufe ich einen neuen.|daher/obwohl/weil/während|تلویزیونم خراب است، به همین دلیل یک جدید می‌خرم.|daher نتیجه را بیان می‌کند و فعل kaufe بعد از آن.
Ich habe keine Lust auf Nachrichten, deshalb _ ich lieber Serien.|schaue/schaut/schauen/schaute|حوصلهٔ اخبار ندارم، به همین دلیل ترجیح می‌دهم سریال ببینم.|بعد از deshalb فعل schaue پیش از فاعل ich می‌آید.
Ich bin müde, _ lese ich nur zehn Minuten.|deshalb/weil/obwohl/während|خسته‌ام، به همین دلیل فقط ده دقیقه می‌خوانم.|deshalb نتیجه را می‌سازد؛ فعل lese بعد از آن و فاعل بعد از فعل.
""",
}

REFERENCE_TABLES = {
    "b1-l02-futur-i": {
        "headers": ["شخص", "werden", "مثال"],
        "rows": [
            ["ich", "werde", "Ich werde weniger fernsehen."],
            ["du", "wirst", "Du wirst die nächste Folge allein schauen."],
            ["er / sie / es", "wird", "Das Fernsehen wird interaktiv werden."],
            ["wir", "werden", "Wir werden die Möglichkeiten prüfen."],
            ["ihr", "werdet", "Ihr werdet bald neue Folgen sehen."],
            ["sie / Sie", "werden", "Die Menschen werden aus vielen Angeboten wählen."],
        ],
        "note_fa": "werden صرف می‌شود و مصدر در پایان جمله می‌ماند؛ در جملهٔ وابسته صورت صرف‌شده به پایان می‌رود.",
    },
    "b1-l02-obwohl-waehrend": {
        "headers": ["ساختار", "نوع", "مثال", "جای فعل"],
        "rows": [
            ["obwohl + فاعل + ... + فعل", "Nebensatz", "Obwohl die Serie langweilig ist, schaue ich weiter.", "فعل در پایان"],
            ["trotzdem + فعل + فاعل", "Hauptsatz", "Die Serie ist langweilig, trotzdem schaue ich weiter.", "فعل جایگاه دوم"],
            ["weil + فاعل + ... + فعل", "Nebensatz", "Ich schaue weiter, weil sie spannend ist.", "فعل در پایان"],
            ["während + Genitiv", "Präposition", "Während des Essens schauen wir nichts an.", "عبارت اضافه‌ای"],
            ["während + فاعل + ... + فعل", "Nebensatz", "Während ich koche, höre ich Musik.", "فعل در پایان"],
        ],
        "note_fa": "بعد از obwohl و während (حرف ربط) فعل به پایان می‌رود؛ بعد از während به‌عنوان حرف اضافه، اسم در Genitiv می‌آید.",
    },
    "b1-l02-je-desto": {
        "headers": ["بخش je", "بخش desto", "معنی"],
        "rows": [
            ["Je länger ich abends vor dem Bildschirm sitze,", "desto müder werde ich.", "هرچه بیشتر عصر جلوی صفحه می‌نشینم، خسته‌تر می‌شوم."],
            ["Je schneller man isst,", "desto mehr nimmt man zu.", "هرچه تندتر غذا بخوری، بیشتر وزن اضافه می‌کنی."],
            ["Je öfter du deine Serien guckst,", "desto seltener gehst du aus.", "هرچه بیشتر سریالت را ببینی، کمتر بیرون می‌روی."],
            ["Je mehr Stress ich habe,", "desto weniger Aktivität brauche ich.", "هرچه استرس بیشتری داشته باشم، فعالیت کمتری لازم دارم."],
            ["Je älter du wirst,", "desto ruhiger wirst du.", "هرچه بزرگ‌تر می‌شوی، آرام‌تر می‌شوی."],
        ],
        "note_fa": "در بخش je فعل به پایان می‌رود؛ در بخش desto فعل بلافاصله بعد از صفت برتر و پیش از فاعل می‌آید.",
    },
    "b1-l02-deshalb-darum": {
        "headers": ["جملهٔ اول (دلیل)", "واژهٔ نتیجه", "جملهٔ دوم (نتیجه)"],
        "rows": [
            ["Der Alltag ist langweilig,", "deshalb", "schaue ich abends Serien."],
            ["Ich schaffe nie mehr als eine Seite,", "darum", "schaue ich lieber Serien."],
            ["Ich vermisse meine Familie,", "deswegen", "sehe ich Familien-Sitcoms."],
            ["Ich möchte mein Englisch verbessern,", "daher", "schaue ich alle Folgen im Originalton."],
            ["Die Serie ist spannend,", "darum", "muss ich sofort weiter schauen."],
        ],
        "note_fa": "بعد از واژهٔ نتیجه فعل صرف‌شده و سپس فاعل می‌آید؛ «deshalb ich schaue» غلط است.",
    },
}

_SHARED_TABLES.update(REFERENCE_TABLES)

TOPICS = {
    2: (
        topic(
            "b1-l02-futur-i",
            "Futur I — پیش‌بینی و برنامه با werden",
            "در باشگاه طرفداران تلویزیون «نوستراداموس» اعضا دربارهٔ آیندهٔ تلویزیون بحث می‌کنند. یکی ناپدید شدن برنامهٔ کلاسیک را پیش‌بینی می‌کند و دیگری از دستگاه‌های هوشمند می‌گوید؛ همه با werden و مصدر حرف می‌زنند.",
            "Futur I دو جزء دارد: فعل کمکی werden که صرف می‌شود و در جایگاه دوم می‌ایستد، و مصدر اصلی که به پایان جمله می‌رود. مثال: Das Fernsehen wird interaktiv werden. / Ich werde mit den Ingenieuren sprechen.\n"
            "صرف werden: ich werde، du wirst، er/sie/es wird، wir werden، ihr werdet، sie/Sie werden. در جملهٔ وابسته با dass صورت صرف‌شدهٔ werden به پایان می‌رود: Ich vermute, dass das Fernsehen bald verschwinden wird.\n"
            "Futur I برای پیش‌بینی، حدس و برنامه به کار می‌رود. قیدهای wohl، vermutlich، wahrscheinlich، sicher و vielleicht بین werden و مصدر می‌آیند: Es wird wohl keine klare Trennung mehr geben.\n"
            "در زبان روزمره اگر زمان از متن روشن باشد، اغلب به جای Futur I حال ساده می‌آید: Morgen regnet es. اما در نوشتار و آزمون الگوی werden + مصدر را دقیق نگه دار.",
            """
Das Fernsehen _ interaktiv werden.|wird/werden/wirst/werdet|تلویزیون تعاملی خواهد شد.|با فاعل سوم‌شخص مفرد das Fernsehen شکل wird می‌آید.
Ich _ mit den Ingenieuren sprechen.|werde/wirst/wird/werden|من با مهندسان صحبت خواهم کرد.|با فاعل ich فعل کمکی werde است.
Wir _ die Möglichkeiten prüfen.|werden/werdet/wird/wollen|ما امکان‌ها را بررسی خواهیم کرد.|با فاعل wir شکل werden می‌آید.
Es _ wohl keine klare Trennung mehr geben.|wird/werden/wirst/werdet|احتمالاً دیگر مرز مشخصی وجود نخواهد داشت.|فاعل es شکل wird می‌گیرد؛ wohl بین werden و مصدر می‌آید.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(2, 1),
        ),
        topic(
            "b1-l02-obwohl-waehrend",
            "obwohl و während + Genitiv",
            "لیزا و فلوریان شب سریال‌دیدن دارند. لیزا نمی‌خواهد هنگام غذا چیزی ببیند و فلوریان فیلم ابرقهرمانی پیشنهاد می‌کند. آن‌ها با obwohl تضاد می‌سازند و با während + Genitiv زمان را دقیق می‌گویند.",
            "obwohl یعنی «با اینکه» و جملهٔ وابسته می‌سازد؛ فعل صرف‌شده در پایان جمله می‌آید: Obwohl die Serie spannend ist, schläft Florian ein. اگر جملهٔ obwohl اول بیاید، جملهٔ اصلی پس از ویرگول با فعل شروع می‌شود.\n"
            "trotzdem همان تضاد را در جملهٔ اصلی و با ترتیب عادی بیان می‌کند: Sie ist müde, trotzdem schaut sie weiter. weil دلیل را می‌آورد، نه تضاد: Sie schaut weiter, weil die Serie spannend ist.\n"
            "während به‌عنوان حرف اضافهٔ زمانی Genitiv می‌گیرد: während des Essens، während des Films، während der Arbeit، während eines Gesprächs، während der Ferien. مذکر و خنثی des یا eines با -s/-es و مؤنث der یا einer می‌گیرند.\n"
            "während می‌تواند حرف ربط هم باشد؛ آن‌وقت فعل به پایان می‌رود: Während ich koche, höre ich Musik. während را با weil اشتباه نگیر: weil دلیل است و während هم‌زمانی.",
            """
Obwohl die Serie spannend _, schläft Florian ein.|ist/sind/seid/bist|با اینکه سریال هیجان‌انگیز است، فلوریان خوابش می‌برد.|در جملهٔ وابستهٔ obwohl فعل ist به پایان می‌رود.
Maria möchte die nächste Folge sehen, _ die Serie langweilig ist.|obwohl/weil/denn/deshalb|ماریا می‌خواهد قسمت بعدی را ببیند، با اینکه سریال خسته‌کننده است.|اینجا تضاد لازم است: obwohl + فعل در پایان.
Während _ Essens schauen wir nichts an.|des/dem/der/den|در طول غذا چیزی نگاه نمی‌کنیم.|Essen خنثی است؛ در Genitiv des Essens.
Während der Arbeit _ ich nicht privat.|telefoniere/telefonieren/telefoniert/telefonierst|در طول کار تلفن شخصی نمی‌زنم.|جملهٔ اصلی است؛ فعل صرف‌شده جایگاه دوم دارد: telefoniere.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(2, 2),
        ),
        topic(
            "b1-l02-je-desto",
            "je … desto — هرچه …، …تر",
            "لیزا و فلوریان در بحث سریال زنجیره می‌سازند: هرچه دیرتر نگاه کنند خسته‌تر می‌شوند و هرچه بیشتر بحث کنند دیرتر به سریال می‌رسند. آن‌ها با je … desto دو تغییر هم‌زمان را به هم وصل می‌کنند.",
            "je … desto دو تغییر را به هم وصل می‌کند: «هرچه …، …تر». بخش je با صفت برتر شروع می‌شود و فعل صرف‌شده در پایان جملهٔ وابسته می‌آید: Je länger ich abends vor dem Bildschirm sitze, ...\n"
            "بخش desto با صفت برتر ادامه می‌یابد و فعل صرف‌شده بلافاصله بعد از عبارت desto و پیش از فاعل می‌آید: ... desto müder werde ich. ترتیب «desto müder ich werde» غلط است.\n"
            "صفت‌های برتر بی‌قاعده را حفظ کن: gut → besser، viel → mehr، gern → lieber، hoch → höher، nah → näher، alt → älter. مثال: Je besser ich Deutsch lerne, desto schneller finde ich einen Job.\n"
            "در زبان محاوره به جای desto از umso استفاده می‌شود و ساختار یکسان است. رابطه می‌تواند مستقیم یا معکوس باشد: Je mehr Stress ich habe, desto weniger Aktivität brauche ich.",
            """
Je länger ich abends vor dem Bildschirm _, desto müder werde ich.|sitze/sitzt/sitzen/saß|هرچه بیشتر عصر جلوی صفحه می‌نشینم، خسته‌تر می‌شوم.|در بخش je فعل صرف‌شده به پایان جمله می‌رود: sitze.
Je schneller man _, desto mehr nimmt man zu.|isst/essen/esst/ist|هرچه تندتر غذا بخوری، بیشتر وزن اضافه می‌کنی.|با فاعل man شکل isst می‌آید و در پایان جملهٔ je قرار می‌گیرد.
Je mehr Stress ich habe, desto weniger Aktivität _ ich am Wochenende.|brauche/brauchen/braucht/bräuchte|هرچه استرس کاری بیشتری داشته باشم، آخر هفته فعالیت کمتری لازم دارم.|بعد از عبارت desto فعل پیش از فاعل می‌آید: brauche ich.
Je öfter du deine Serien guckst, desto seltener _ du mit mir aus.|gehst/geht/gehen/gingst|هرچه بیشتر سریالت را ببینی، کمتر با من بیرون می‌روی.|در بخش desto فعل gehst پیش از فاعل du می‌آید.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(2, 3),
        ),
        topic(
            "b1-l02-deshalb-darum",
            "نتیجه با deshalb، darum، deswegen و daher",
            "در انجمن سریال‌بازها هر کس دلیل عادت خودش را می‌گوید: روز کاری یکنواخت است و عصرها سریال می‌بیند؛ بعد از کار خسته است و کتاب نمی‌خواند. همه با deshalb، darum، deswegen یا daher نتیجه می‌گیرند.",
            "deshalb، darum، deswegen و daher همه «به همین دلیل، بنابراین» هستند و نتیجه یا پیامد جملهٔ قبل را بیان می‌کنند: Der Alltag ist langweilig, deshalb schaue ich abends Serien.\n"
            "این واژه‌ها قید ربطی‌اند و جایگاه اول جملهٔ دوم را می‌گیرند؛ فعل صرف‌شده بلافاصله بعد از آن‌ها و فاعل بعد از فعل می‌آید: Ich bin müde, deshalb lese ich wenig.\n"
            "اگر واژهٔ نتیجه بعد از فاعل بیاید، ترتیب جمله عادی است: Ich habe keine Zeit, ich lerne deshalb nur zehn Minuten. در نوشتار رسمی deshalb و daher رایج‌ترند و darum و deswegen بیشتر در گفتار می‌آیند.\n"
            "deshalb نتیجه است، weil دلیل و obwohl تضاد. این‌ها را با هم ترکیب نکن: «deshalb weil» غلط است. همچنین بعد از deshalb فاعل را پیش از فعل نگذار: «deshalb ich schaue» نادرست است.",
            """
Der Alltag ist langweilig, _ schaue ich abends Serien.|deshalb/obwohl/weil/während|روزمرگی یکنواخت است، به همین دلیل عصرها سریال می‌بینم.|اینجا نتیجه لازم است: deshalb + فعل schaue + فاعل ich.
Ich vermisse meine Familie sehr, _ sehe ich Familien-Sitcoms.|deswegen/obwohl/weil/während|دلم برای خانواده‌ام تنگ شده، به همین دلیل سیتکام‌های خانوادگی می‌بینم.|deswegen نتیجه را بیان می‌کند و فعل sehe بلافاصله می‌آید.
Ich möchte mein Englisch verbessern, _ schaue ich alle Folgen im Originalton.|daher/trotzdem/weil/obwohl|می‌خواهم انگلیسی‌ام را بهتر کنم، به همین دلیل همهٔ قسمت‌ها را به زبان اصلی می‌بینم.|daher جایگاه اول جملهٔ دوم را می‌گیرد؛ فعل schaue بعد از آن می‌آید.
Meine Arbeit ist langweilig, darum _ ich einen neuen Job.|suche/suchen/sucht/suchte|کارم خسته‌کننده است، به همین دلیل دنبال کار جدیدی می‌گردم.|بعد از darum فعل صرف‌شده و سپس فاعل می‌آید: suche ich.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(2, 4),
        ),
    ),
}
