"""Grammar-hub topics for Starten wir B1, Lektion 3 — Auch anders schön."""

from .b1_topic_spec import topic

DRILLS = {
    "b1-l03-plusquamperfekt": """
Ich _ mein Kursbuch vergessen und musste es mit Lisa teilen.|hatte/habe/war/hat|من کتاب درسم را فراموش کرده بودم و مجبور شدم آن را با لیزا شریک شوم.|رویداد پیش از گذشته با hatte + Partizip II می‌آید.
Er _ nicht lange gearbeitet.|hatte/hat/war/ist|او مدت زیادی کار نکرده بود.|کار کردن با haben می‌آید: hatte gearbeitet.
Wir _ nach Hause gegangen, nachdem es dunkel geworden war.|waren/sind/hatten/hat|پس از تاریک شدن، ما به خانه رفته بودیم.|gehen با sein می‌آید: waren gegangen.
Sie _ von einer Karriere als Model geträumt.|hatte/hat/war/ist|او خواب کار مدل شدن را دیده بود.|träumen با haben می‌آید: hatte geträumt.
""",
    "b1-l03-genitiv-wegen-trotz": """
Wegen _ Termins musste Anna absagen.|des/dem/den/der|آنا به دلیل یک قرار مجبور شد لغو کند.|Termin مذکر است و پس از wegen در Genitiv می‌آید: des Termins.
Trotz _ Wetters gehen wir im Park spazieren.|des/dem/den/die|با وجود هوای بد در پارک قدم می‌زنیم.|Wetter خنثی است؛ trotz + Genitiv: des Wetters.
Wegen _ technischen Fehler war die Sendung peinlich.|der/den/dem/die|به دلیل خطاهای فنی، برنامه شرم‌آور بود.|جمع در Genitiv با آرتیکل der می‌آید: wegen der technischen Fehler.
Sie kam trotz _ Müdigkeit zum Fototermin.|ihrer/ihre/ihr/ihren|با وجود خستگی‌اش به قرار عکاسی آمد.|Müdigkeit مؤنث است؛ Possessiv در Genitiv: ihrer.
""",
    "b1-l03-waehrend-bevor": """
_ ich arbeite, höre ich Musik.|Während/Bevor/Nachdem/Wegen|در حالی که کار می‌کنم، موسیقی گوش می‌دهم.|دو کار همزمان با während و فعل در پایان جملهٔ وابسته.
Er ruft an, _ er losfährt.|bevor/während/nachdem/wegen|او پیش از حرکت زنگ می‌زند.|bevor توالی را نشان می‌دهد: اول زنگ، بعد حرکت.
_ sie den Mantel anprobiert, fragt sie nach Entwürfen.|Während/Bevor/Nachdem/Trotz|هنگام پرو کردن مانتو، دربارهٔ طرح‌ها می‌پرسد.|دو کار همزمان‌اند: während.
Wir gehen, _ es dunkel wird.|bevor/während/nachdem/trotz|پیش از تاریک شدن می‌رویم.|bevor رویداد بعدی را در جملهٔ اصلی می‌آورد.
""",
    "b1-l03-zum-nomen": """
Wozu brauchst du das? — _ Chatten.|Zum/Zur/Zu/Beim|آن را برای چه می‌خواهی؟ — برای چت کردن.|chatten → das Chatten → zum Chatten.
Die Gabel ist _ Essen.|zum/zur/zu/beim|چنگال برای خوردن است.|essen → das Essen → zum Essen.
Sie geht _ Schule.|zur/zum/zu/bei|او به مدرسه می‌رود.|Schule مؤنث است: zur Schule.
Die Kamera ist _ Fotografieren da.|zum/zur/zu/beim|دوربین برای عکاسی است.|fotografieren → das Fotografieren → zum Fotografieren.
""",
}

REFERENCE_TABLES = {
    "b1-l03-plusquamperfekt": {
        "headers": ["شخص", "haben (hatte)", "sein (war)", "مثال"],
        "rows": [
            ["ich", "hatte", "war", "Ich hatte geträumt."],
            ["du", "hattest", "warst", "Du hattest gearbeitet."],
            ["er / sie / es", "hatte", "war", "Sie war früh aufgestanden."],
            ["wir", "hatten", "waren", "Wir waren viel gereist."],
            ["ihr", "hattet", "wart", "Ihr hattet gelernt."],
            ["sie / Sie", "hatten", "waren", "Sie hatten viel gearbeitet."],
        ],
        "note_fa": "افعال حرکت و تغییر حالت با war/waren می‌آیند؛ بقیه با hatte/hatten و Partizip II در پایان.",
    },
    "b1-l03-genitiv-wegen-trotz": {
        "headers": ["جنس", "آرتیکل Genitiv", "با صفت", "مثال"],
        "rows": [
            ["مذکر", "des / eines", "wichtigen", "wegen eines wichtigen Termins"],
            ["خنثی", "des / eines", "schlechten", "trotz des schlechten Wetters"],
            ["مؤنث", "der / einer", "starken", "wegen einer starken Grippe"],
            ["جمع با آرتیکل", "der", "technischen", "wegen der technischen Fehler"],
            ["جمع بدون آرتیکل", "—", "zahlreicher", "wegen zahlreicher Fehler"],
            ["Possessiv", "meines / seiner", "großen", "trotz seiner großen Geduld"],
        ],
        "note_fa": "بعد از wegen/trotz همیشه Genitiv؛ صفت پس از آرتیکل -en و در جمع بدون آرتیکل -er می‌گیرد.",
    },
    "b1-l03-waehrend-bevor": {
        "headers": ["حرف ربط", "معنی", "ترتیب", "مثال"],
        "rows": [
            ["während", "در حالی که", "همزمان", "Während ich arbeite, höre ich Musik."],
            ["bevor", "پیش از آنکه", "وابسته اول", "Bevor sie wegfliegt, kauft sie einen Bikini."],
            ["während", "در حالی که", "وابسته دوم", "Lisa telefoniert, während Kai schläft."],
            ["bevor", "پیش از آنکه", "وابسته دوم", "Sie kauft einen Hut, bevor sie die Fotos macht."],
        ],
        "note_fa": "در هر دو حالت فعل جملهٔ وابسته در پایان است؛ فقط جای کل جملهٔ وابسته عوض می‌شود.",
    },
    "b1-l03-zum-nomen": {
        "headers": ["فعل", "اسم", "با حرف اضافه", "مثال"],
        "rows": [
            ["lesen", "das Lesen", "zum Lesen", "Ich brauche die Brille zum Lesen."],
            ["kochen", "das Kochen", "zum Kochen", "Die Tomaten sind zum Kochen."],
            ["mitnehmen", "das Mitnehmen", "zum Mitnehmen", "Kaffee zum Mitnehmen."],
            ["chatten", "das Chatten", "zum Chatten", "Das Handy ist zum Chatten da."],
            ["fotografieren", "das Fotografieren", "zum Fotografieren", "Die Kamera ist zum Fotografieren."],
            ["die Sicherheit", "—", "zur Sicherheit", "Nur zur Sicherheit, denn es kann kalt werden."],
            ["die Hochzeit", "—", "zur Hochzeit", "Ich schenke ihr das zur Hochzeit."],
        ],
        "note_fa": "zum = zu + dem؛ zur = zu + der. بعد از آن‌ها مصدر بزرگ‌نویسی‌شده می‌آید.",
    },
}

TOPICS = {
    3: (
        topic(
            "b1-l03-plusquamperfekt",
            "ماضی بعید — Plusquamperfekt",
            "در رادیو دربارهٔ مدل‌ها گفت‌وگو می‌شود. آنا تعریف می‌کند که از کودکی خواب مدل شدن را دیده بود و تیم پیش از شروع کار مدل‌ی سال‌ها معلم بود و زیاد سفر کرده بود. هر رویداد قدیمی‌تر با Plusquamperfekt می‌آید.",
            "Plusquamperfekt «گذشتهٔ گذشته» است: کاری را نشان می‌دهد که پیش از رویداد دیگری در گذشته تمام شده بود. جملهٔ اصلی معمولاً Präteritum یا Perfekt است و Plusquamperfekt فقط پیشینه را می‌گوید.\n"
            "ساخت آن با hatte یا war و Partizip II در پایان جمله است: ich hatte geträumt، du hattest gearbeitet، sie war aufgestanden، wir waren gereist. فعل‌های حرکت و تغییر حالت با war می‌آیند و بقیه با hatte.\n"
            "بیشتر با bevor و nachdem می‌آید: Bevor Tim Model wurde, hatte er als Lehrer gearbeitet. / Nachdem sie den Vertrag unterschrieben hatte, suchte sie eine Wohnung. رویداد قدیمی‌تر همیشه Plusquamperfekt می‌گیرد.\n"
            "اشتباه رایج: Partizip II را به جای دوم نگذار و برای هر دو رویداد Perfekt ننویس. درست: Er hatte nicht lange gearbeitet. نادرست: Er hatte gearbeitet nicht lange. / Sie war geträumt.",
            """
Ich _ die Prüfung bestanden, bevor ich nach Berlin zog.|hatte/habe/war/hat|من پیش از رفتن به برلین امتحان را قبول شده بودم.|رویداد قدیمی‌تر با hatte + bestanden می‌آید.
Tim _ viele Jahre als Lehrer gearbeitet, bevor er Model wurde.|hatte/hat/war/waren|تیم پیش از مدل شدن سال‌ها معلم بود.|کار کردن با haben می‌آید: hatte gearbeitet.
Nachdem sie den Vertrag unterschrieben _, suchte sie eine Wohnung.|hatte/hat/war/ist|پس از اینکه قرارداد را امضا کرده بود، دنبال آپارتمان گشت.|با nachdem رویداد اول Plusquamperfekt می‌گیرد: hatte unterschrieben.
Wir _ die Übung schon gemacht, deshalb korrigierten wir sie nur.|hatten/haben/waren/hatte|تمرین را قبلاً انجام داده بودیم، برای همین فقط تصحیحش کردیم.|فاعل wir صورت hatten می‌گیرد.
Anna _ früh aufgestanden und kam pünktlich zum Fototermin.|war/hatte/ist/hat|آنا زود بیدار شده بود و به‌موقع به قرار عکاسی رسید.|aufstehen با sein می‌آید: war aufgestanden.
Sie _ den Film schon gesehen, als wir ankamen.|hatte/hat/war/waren|او فیلم را دیده بود که ما رسیدیم.|دیدن فیلم با haben می‌آید: hatte gesehen.
Die Kinder _ vor dem Frühstück aufgestanden.|waren/sind/hatten/hat|بچه‌ها پیش از صبحانه بیدار شده بودند.|جمع aufstehen با sein: waren aufgestanden.
Er _ als Lehrer gearbeitet und viel gereist.|hatte/hat/war/ist|او معلم بود و زیاد سفر کرده بود.|دو Partizip با hatte و در جملهٔ بعدی war می‌آیند.
            """,
            supplement=(3, 1),
            drills=DRILLS,
            tables=REFERENCE_TABLES,
        ),
        topic(
            "b1-l03-genitiv-wegen-trotz",
            "Genitiv پس از wegen و trotz — صفت Genitiv",
            "آنا می‌گوید به دلیل یک قرار مهم نتوانست به رادیو بیاید و جنیفر با وجود خستگی‌اش عکاس محبوبش را دید. wegen دلیل و trotz تضاد را می‌گوید و هر دو اسم را در Genitiv می‌گذارند.",
            "حرف اضافه‌های wegen (به دلیل) و trotz (با وجود) همیشه Genitiv می‌گیرند: wegen des Termins، wegen eines Termins، trotz der Grippe، trotz meiner Müdigkeit. آرتیکل مذکر و خنثی des/eines، مؤنث der/einer و جمع der است.\n"
            "اگر صفتی بین آرتیکل و اسم باشد، پایان Genitiv می‌گیرد: wegen eines wichtigen Termins، trotz des schlechten Wetters، trotz meiner großen Müdigkeit. بعد از آرتیکل معین و Possessiv صفت -en می‌گیرد.\n"
            "در جمع بدون آرتیکل صفت پایان قوی -er می‌گیرد: wegen zahlreicher technischer Fehler. اسم مذکر و خنثی در Genitiv معمولاً -s یا -es هم می‌گیرد: des Termins، des Wetters، des Alters.\n"
            "عبارت wegen/trotz می‌تواند اول جمله بیاید؛ آن‌گاه فعل بلافاصله بعد از ویرگول می‌آید: Wegen eines wichtigen Termins musste ich absagen. wegen را با deshalb اشتباه نگیر؛ wegen + اسم است، deshalb قید ربطی.",
            """
Wegen _ wichtigen Termins musste ich absagen.|eines/einem/einen/einer|به دلیل یک قرار مهم مجبور شدم لغو کنم.|Termin مذکر است؛ eines + wichtigen + Termins.
Trotz _ schlechten Wetters gehen wir spazieren.|des/dem/den/der|با وجود هوای بد قدم می‌زنیم.|Wetter خنثی است؛ trotz + Genitiv: des.
Sie kam trotz _ Müdigkeit zum Fototermin.|ihrer/ihre/ihren/ihrem|با وجود خستگی‌اش به قرار عکاسی آمد.|Müdigkeit مؤنث است؛ Possessiv Genitiv: ihrer.
Wegen _ starken Grippe blieb er zu Hause.|einer/eine/einen/einem|به دلیل آنفولانزای شدید در خانه ماند.|Grippe مؤنث است؛ wegen + einer + starken.
Trotz _ Alters sucht er einen neuen Job.|seines/seinem/seinen/sein|با وجود سنش دنبال شغل تازه‌ای می‌گردد.|Alter خنثی است؛ trotz + seines + Alters.
Wegen _ technischen Fehler war die Sendung peinlich.|der/den/dem/die|به دلیل خطاهای فنی برنامه شرم‌آور بود.|جمع با آرتیکل در Genitiv: wegen der technischen Fehler.
Trotz _ großen Geduld blieb sie ruhig.|ihrer/ihre/ihr/ihren|با وجود صبر زیادش آرام ماند.|Geduld مؤنث است؛ trotz + ihrer + großen.
Wegen _ plötzlichen Streiks fahren keine Züge.|des/dem/den/der|به دلیل اعتصاب ناگهانی قطارها حرکت نمی‌کنند.|Streik مذکر است؛ wegen + des + plötzlichen Streiks.
            """,
            supplement=(3, 2),
            drills=DRILLS,
            tables=REFERENCE_TABLES,
        ),
        topic(
            "b1-l03-waehrend-bevor",
            "während و bevor — همزمانی و توالی",
            "سه مدل برای عکاسی آماده می‌شوند: یکی پیش از پرواز بیکینی می‌خرد، یکی در حالی که روی کاناپه دراز کشیده تلفن می‌زند و دیگری پیش از مصاحبه کت می‌پوشد. در این گفت‌وگوها während همزمانی و bevor توالی را نشان می‌دهد.",
            "während یعنی «در حالی که» و دو کار همزمان را به هم وصل می‌کند: Während ich frühstücke, mache ich Yoga. bevor یعنی «پیش از آنکه» و می‌گوید کار جملهٔ وابسته پیش از کار جملهٔ اصلی رخ می‌دهد: Bevor sie wegfliegt, kauft sie einen Bikini.\n"
            "هر دو حرف ربط وابسته‌اند و فعل صرف‌شده را به پایان جملهٔ وابسته می‌برند: während ich am Computer arbeite، نه während ich arbeite am Computer. افعال جداشدنی هم کنار هم می‌مانند: bevor sie wegfliegt.\n"
            "جملهٔ وابسته می‌تواند اول یا دوم بیاید. اگر اول بیاید، جملهٔ اصلی بعد از ویرگول با فعل شروع می‌شود: Während Kai auf der Couch liegt, telefoniert Lisa. اگر دوم بیاید: Lisa telefoniert, während Kai auf der Couch liegt.\n"
            "bevor را با nachdem اشتباه نگیر: nachdem ترتیب را برعکس می‌گوید و معمولاً Plusquamperfekt می‌گیرد. همچنین während به‌عنوان حرف اضافه با Genitiv می‌آید (während des Kurses) ولی به‌عنوان حرف ربط فعل را آخر می‌برد.",
            """
_ ich frühstücke, mache ich Yoga.|Während/Bevor/Nachdem/Trotz|در حالی که صبحانه می‌خورم، یوگا می‌کنم.|دو کار همزمان: während.
_ sie wegfliegt, kauft sie einen Bikini.|Bevor/Während/Nachdem/Trotz|پیش از پرواز بیکینی می‌خرد.|خرید پیش از پرواز است: bevor.
Ich höre Musik, _ ich am Computer arbeite.|während/bevor/nachdem/wegen|در حالی که با کامپیوتر کار می‌کنم موسیقی گوش می‌دهم.|همزمانی با während و فعل در پایان.
_ du zum Vorstellungsgespräch gehst, solltest du einen Anzug anziehen.|Bevor/Während/Nachdem/Trotz|پیش از رفتن به مصاحبه باید کت بپوشی.|توالی: اول کت، بعد مصاحبه؛ bevor.
Lisa telefoniert, _ Kai auf der Couch liegt.|während/bevor/nachdem/trotz|لیزا تلفن می‌زند در حالی که کای روی کاناپه است.|دو کار همزمان: während.
Sie arbeitet noch, _ sie nach Hause geht.|bevor/während/nachdem/wegen|او کمی دیگر کار می‌کند پیش از آنکه به خانه برود.|کار اول در جملهٔ bevor.
_ ich lese, trinke ich Tee.|Während/Bevor/Nachdem/Trotz|در حالی که می‌خوانم چای می‌نوشم.|همزمانی خواندن و نوشیدن: während.
_ sie die Fotos macht, braucht sie einen Hut.|Bevor/Während/Nachdem/Trotz|پیش از گرفتن عکس‌ها به کلاه نیاز دارد.|نیاز پیش از عکاسی است: bevor.
            """,
            supplement=(3, 3),
            drills=DRILLS,
            tables=REFERENCE_TABLES,
        ),
        topic(
            "b1-l03-zum-nomen",
            "هدف با zum/zur — Verb → Nomen",
            "در درس می‌پرسند هر وسیله برای چه کاری لازم است: عینک برای خواندن، دوربین برای عکاسی، قهوه برای بردن. جواب کوتاه با zum یا zur و مصدر اسمی‌شده می‌آید: zum Lesen، zum Mitnehmen، zur Sicherheit.",
            "برای بیان هدف از zum یا zur + مصدر اسمی‌شده استفاده می‌کنیم. zum = zu + dem و zur = zu + der. بیشتر کارها با zum می‌آیند: zum Lesen، zum Kochen، zum Chatten، zum Fotografieren.\n"
            "Wortbildung Verb → Nomen: مصدر را با das و حرف بزرگ به اسم خنثی تبدیل می‌کنیم: lesen → das Lesen، kochen → das Kochen، mitnehmen → das Mitnehmen، chatten → das Chatten. این اسم‌ها مثل اسم خنثی صرف می‌شوند.\n"
            "برای اسم مؤنث از zur استفاده می‌کنیم: zur Sicherheit، zur Hochzeit، zur Schule، zur Arbeit. برخی عبارت‌ها شکل ثابت دارند و باید حفظ شوند: zum Beispiel، zum Spaß، zurzeit.\n"
            "بعد از zum/zur مصدر بدون zu و بدون حرف اضافه می‌آید: zum Lesen، نه zum zu lesen. مصدر اسم‌شده را همیشه با حرف بزرگ بنویس: das Chatten، نه das chatten. برای هدف با اسم مؤنث zur بگذار، نه zum.",
            """
Ich brauche die Brille _ Lesen.|zum/zur/zu/beim|عینک را برای خواندن لازم دارم.|lesen → das Lesen → zum Lesen.
Kaffee _ Mitnehmen ist praktisch.|zum/zur/zu/beim|قهوه برای بردن بیرون عملی است.|mitnehmen → das Mitnehmen → zum Mitnehmen.
Nur _ Sicherheit, denn es kann kalt werden.|zur/zum/zu/bei|فقط برای اطمینان، چون ممکن است سرد شود.|Sicherheit مؤنث است: zur Sicherheit.
Das Handy ist _ Chatten da.|zum/zur/zu/beim|گوشی برای چت کردن است.|chatten → das Chatten → zum Chatten.
Die Tomaten sind _ Kochen.|zum/zur/zu/beim|گوجه‌ها برای پختن هستند.|kochen → das Kochen → zum Kochen.
Ich schenke ihr das _ Hochzeit.|zur/zum/zu/bei|این را برای عروسی به او هدیه می‌دهم.|Hochzeit مؤنث است: zur Hochzeit.
Wir treffen uns _ Fotografieren.|zum/zur/zu/beim|برای عکاسی همدیگر را می‌بینیم.|fotografieren → das Fotografieren → zum Fotografieren.
Er geht _ Arbeit.|zur/zum/zu/bei|او به سر کار می‌رود.|Arbeit مؤنث است: zur Arbeit.
            """,
            supplement=(3, 4),
            drills=DRILLS,
            tables=REFERENCE_TABLES,
        ),
    ),
}
