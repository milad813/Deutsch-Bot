"""Lektion 3 — Auch anders schön: inline DATA for the B1 aggregators.

The two listening tracks are the Kursbuch exercises with verified book
transcripts (``SW_1_2`` and ``B_5``); the transcript selector keeps the
publisher's heading plus its zero-based occurrence in the transcript.
"""

DATA = {
    "number": 3,
    "audio": (
        (
            "SW_1_2", "Aufgabe 1 und 2", 0,
            "این دو پیام تلفنی دربارهٔ چه چیزی هستند؟",
            ("درخواست مدل برای یک عکاسی", "قیمت بلیت قطار", "ساعت کاری فروشگاه"),
            "آنته از مجلهٔ «Für Frauen only» چه نوع مدلی می‌خواهد؟",
            ("مدلی با چند کیلو اضافه", "مدلی بسیار لاغر و جوان", "مدلی که تجربه ندارد"),
        ),
        (
            "B_5", "Teil 2", 0,
            "آنا گرات در این بخش دربارهٔ چه چیزی صحبت می‌کند؟",
            ("تجربهٔ مدل پلاس‌سایز و تغییر نگرش جامعه", "قیمت لباس‌های تابستانی", "برنامهٔ سفر به برلین"),
            "چرا آنا دو هفته پیش نتوانست در برنامه شرکت کند؟",
            ("wegen eines wichtigen Termins", "wegen einer Grippe", "wegen eines Streiks"),
        ),
    ),
    "lesson": (
        "دربارهٔ ایده‌آل زیبایی و مسیر شغلی حرف بزنم، پیشینهٔ زندگی‌ام را با Plusquamperfekt تعریف کنم، "
        "دلیل و تضاد را با wegen/trotz + Genitiv بگویم، دو رویداد را با während/bevor به هم وصل کنم و "
        "هدف یک وسیله را با zum + مصدر اسمی‌شده توضیح دهم.",
        "یک نگاه تازه به زیبایی",
        "Seit drei Jahren arbeitet Nora in einer kleinen Buchhandlung in Köln. "
        "Als Teenager hatte sie davon geträumt, Modefotografin zu werden. "
        "Wegen ihrer Körpergröße hatte sie lange geglaubt, dass dieser Beruf nicht zu ihr passt. "
        "Trotz ihrer Zweifel machte sie nach der Schule eine Ausbildung als Buchhändlerin "
        "und fotografierte in ihrer Freizeit Freundinnen. "
        "Eines Tages kam eine Kundin in den Laden, die für eine Zeitschrift ein Plus-Size-Model suchte. "
        "Während Nora ihr ein Buch über Fotografie empfahl, zeigte Nora ihr zufällig einige Bilder auf dem Handy. "
        "Bevor die Kundin ging, bat sie Nora um ihre Nummer. "
        "Zwei Wochen später stand Nora zum ersten Mal vor einer Kamera. "
        "Heute arbeitet sie weiter in der Buchhandlung, während sie am Wochenende als Model arbeitet. "
        "„Ich hätte nie gedacht, dass mein Hobby einmal mein Leben verändern würde“, sagt sie.",
        (
            "این متن دربارهٔ چیست؟",
            "نورا و راهی که از کتاب‌فروشی به مدل شدن رسید",
            "قیمت کتاب‌های عکاسی",
            "سفر نورا به کلن",
        ),
        ("نورا در نوجوانی چه خوابی دیده بود؟ به آلمانی بنویس.", "Modefotografin", "Fotografin", "Modefotografin zu werden"),
        "فراخوان کستینگ تابستانی",
        "CASTING: NEUE GESICHTER FÜR UNSERE SOMMERKAMPAGNE\n"
        "Wir suchen Models mit Persönlichkeit, nicht mit Idealmaßen.\n"
        "Gesucht: Frauen und Männer ab 25, alle Größen, mit Körpergefühl.\n"
        "Wichtig: keine Vorerfahrung nötig; ein Foto genügt.\n"
        "Termin: Samstag, 14. Juni, 10–16 Uhr, Studio Nord, Köln.\n"
        "Wegen des großen Interesses bitte vorher anmelden: casting@neuegesichter.de\n"
        "Trotz vieler Anmeldungen antworten wir allen bis zum 10. Juni.\n"
        "Was du mitbringen solltest: ein Lieblingsfoto von dir und gute Laune.\n"
        "Zum Mitnehmen: Wasser, ein T-Shirt und etwas Zeit für ein Gespräch.",
        (
            "این اعلان دربارهٔ چیست؟",
            "فراخوان کستینگ برای کمپین تابستانی",
            "فروش دوربین عکاسی",
            "قیمت بلیت قطار به کلن",
        ),
        ("تا چه زمانی به همهٔ ثبت‌نام‌کنندگان پاسخ می‌دهند؟ به آلمانی بنویس.", "bis zum 10. Juni", "10. Juni", "zehnter Juni"),
        "Ich heiße Nora, bin 34 und arbeite in einer Buchhandlung. "
        "Als Teenager hatte ich von einer Karriere als Fotografin geträumt. "
        "Wegen meiner Körpergröße hatte ich aber lange Angst vor Castings. "
        "Trotz meiner Zweifel habe ich weiter fotografiert. "
        "Während ich samstags im Laden arbeite, kommen manchmal Kunden mit spannenden Ideen. "
        "Bevor ich ein Shooting annehme, frage ich mich: Passt das zu mir? "
        "Heute verdiene ich mit beidem mein Geld — und zum Glück muss ich mich nicht entscheiden.",
        (
            "Hattest du als Kind einen Traum?",
            "Warum hast du lange nicht an eine Chance geglaubt?",
            "Was machst du heute gleichzeitig?",
        ),
    ),
    "translation": (
        "نورا سه سال است در یک کتابفروشی کوچک در کلن کار می‌کند. در نوجوانی خواب عکاس مد شدن را دیده بود. "
        "به دلیل قدش مدت‌ها باور داشت که این حرفه به او نمی‌آید. با وجود تردیدهایش، بعد از مدرسه دورهٔ کتاب‌فروشی را گذراند "
        "و در اوقات فراغت از دوستانش عکس می‌گرفت. یک روز مشتری‌ای وارد مغازه شد که برای یک مجله دنبال مدل پلاس‌سایز بود. "
        "در حالی که نورا به او کتابی دربارهٔ عکاسی پیشنهاد می‌کرد، تصادفی چند عکس روی گوشی‌اش را نشانش داد. "
        "پیش از آنکه مشتری برود، شمارهٔ نورا را خواست. دو هفته بعد نورا برای اولین بار جلوی دوربین ایستاد. "
        "امروز هنوز در کتابفروشی کار می‌کند، در حالی که آخر هفته‌ها به‌عنوان مدل کار می‌کند. "
        "او می‌گوید: «هرگز فکر نمی‌کردم سرگرمی‌ام یک روز زندگی‌ام را عوض کند.»",
        "کستینگ: چهره‌های تازه برای کمپین تابستانی ما. ما مدل‌هایی با شخصیت می‌خواهیم، نه با اندازه‌های ایده‌آل. "
        "جست‌وجو: زنان و مردان از ۲۵ سال به بالا، همهٔ اندازه‌ها، با حس بدن. مهم: تجربهٔ قبلی لازم نیست؛ یک عکس کافی است. "
        "زمان: شنبه ۱۴ ژوئن، ۱۰ تا ۱۶، استودیو نورد، کلن. به دلیل استقبال زیاد لطفاً پیش از آمدن ثبت‌نام کنید: "
        "casting@neuegesichter.de. با وجود ثبت‌نام‌های زیاد تا ۱۰ ژوئن به همه پاسخ می‌دهیم. "
        "چیزی که باید بیاورید: یک عکس محبوب از خودتان و حال خوب. برای بردن: آب، یک تی‌شرت و کمی وقت برای گفت‌وگو.",
    ),
    "spoken_models": (
        "Als ich jünger war, hatte ich Angst vor der Kamera. Wegen meiner Größe dachte ich, ich passe nicht "
        "in die Modewelt. Trotz dieser Zweifel habe ich jeden Tag fotografiert. Bevor ich mein erstes Shooting "
        "hatte, übte ich mit Freundinnen. Heute arbeite ich zum Glück mit Menschen, die mich so mögen, wie ich bin.",
        "Während viele nur schlanke Models zeigen, suchen immer mehr Firmen nach echten Gesichtern. Wegen dieser "
        "Entwicklung bekommen auch ältere Menschen und Menschen mit mehr Gewicht eine Chance. Trotz der Kritik an "
        "den Medien ändert sich das Denken langsam. Ich finde: Zum Schönsein braucht man keine Idealmaße, sondern "
        "Persönlichkeit.",
    ),
    "sounds": (
        "پایان صفت در Genitiv",
        "نمونه‌ها را بلند بخوان؛ بعد از آرتیکل، پایان صفت را واضح بگو: -en در مفرد و -er در جمع بدون آرتیکل.",
        ("wegen des wichtigen Termins", "trotz meiner Müdigkeit", "wegen einer starken Grippe", "wegen zahlreicher Fehler"),
    ),
    "grammar_refs": (None, None, None, None),
    "workbook": (
        (39, "Plusquamperfekt: zuerst und dann", "تمرین D a را انجام بده: جمله‌های «Das passierte zuerst / dann» را کامل کن و رویداد قدیمی‌تر را با Plusquamperfekt بنویس."),
        (43, "Genitiv nach wegen und trotz", "تمرین D: شکل درست Genitiv را در جمله‌های wegen/trotz بنویس؛ به آرتیکل، Possessivartikel و پایان صفت دقت کن."),
        (50, "während und bevor", "تمرین D a و 11: جمله‌های کای و لیزا را با während به دو صورت بنویس و در جمله‌های محل کار während یا bevor را انتخاب کن."),
        (45, "zum + Nomen", "تمرین D a: معماها را حل کن و هدف وسیله را با zum + مصدر اسمی‌شده بنویس، مثل «Die Gabel ist zum Essen»."),
    ),
    "scene": (
        "در استودیو مد",
        """
das Schönheitsideal,Schönheitsideal|Viele Menschen glauben an ein einziges Schönheitsideal.|بسیاری از مردم به یک ایده‌آل زیبایی باور دارند.
das Vorurteil,Vorurteil|Modelle mit mehr Gewicht haben oft mit Vorurteilen zu kämpfen.|مدل‌های با وزن بیشتر اغلب با پیش‌داوری‌ها می‌جنگند.
der Laufsteg,Laufsteg|Auf dem Laufsteg präsentieren die Models neue Kleidung.|مدل‌ها روی سکو لباس تازه ارائه می‌کنند.
der Spiegel,Spiegel|Als Kind stand sie vor dem Spiegel und übte Posen.|او در کودکی جلوی آینه می‌ایستاد و ژست تمرین می‌کرد.
die Modezeitschrift,Modezeitschrift|Sie hatte als Teenager viele Modezeitschriften gelesen.|او در نوجوانی مجله‌های مد زیادی خوانده بود.
das Gewicht,Gewicht|Wegen ihres Gewichts bekam sie anfangs wenige Castings.|به دلیل وزنش در ابتدا کستینگ‌های کمی گرفت.
das Körpergefühl,Körpergefühl|Yoga verbessert mein Körpergefühl.|یوگا حس بدن من را بهتر می‌کند.
der Wendepunkt,Wendepunkt|Das Casting war der Wendepunkt in ihrer Karriere.|کستینگ نقطهٔ عطف حرفهٔ او بود.
die Vergangenheit,Vergangenheit|Sie spricht offen über ihre Vergangenheit.|او آشکارا دربارهٔ گذشته‌اش حرف می‌زند.
der Zweck,Zweck|Der Zweck des Shootings ist eine neue Kampagne.|هدف عکاسی یک کمپین تازه است.
die Sicherheit,Sicherheit|Nur zur Sicherheit nimmt sie einen Regenschirm mit.|فقط برای اطمینان چتر با خودش می‌برد.
das Mitnehmen,Mitnehmen|Kaffee zum Mitnehmen ist praktisch.|قهوه برای بردن (بیرون) عملی است.
""",
    ),
    "recap": (
        "Nora arbeitet in einer Buchhandlung und hatte als Teenager von einer Karriere als Modefotografin geträumt. "
        "Wegen ihrer Körpergröße zweifelte sie lange, aber trotz ihrer Zweifel fotografierte sie weiter. "
        "Während sie einer Kundin ein Buch empfahl, zeigte sie der Kundin ihre Bilder. Bevor die Kundin ging, bat sie um Noras Nummer. "
        "Heute arbeitet Nora weiter im Laden und steht am Wochenende als Model vor der Kamera.",
        (
            ("نورا در نوجوانی چه خوابی دیده بود؟", "عکاس مد شدن/معلم شدن/کتاب‌فروش شدن", "در متن آمده: Sie hatte davon geträumt, Modefotografin zu werden."),
            ("نورا در حالی که به مشتری کتاب پیشنهاد می‌کرد چه کرد؟", "عکس‌هایش را نشان داد/شمارهٔ مشتری را گرفت/مغازه را بست", "در متن آمده: Während Nora ihr ein Buch empfahl, zeigte Nora ihr einige Bilder."),
        ),
    ),
    "more_examples": """
die Persönlichkeit,Persönlichkeit|Für mich ist Persönlichkeit wichtiger als ein perfekter Körper.|برای من شخصیت از بدن بی‌عیب مهم‌تر است.
das Vorbild,Vorbild|Anna Graf ist für viele ein Vorbild.|آنا گرات برای بسیاری الگو است.
der Mut,Mut|Sie hatte den Mut, ihre Ideen zu zeigen.|او جسارت نشان دادن ایده‌هایش را داشت.
authentisch,authentisch|Wirklich schöne Menschen sind oft sehr authentisch.|آدم‌های واقعاً زیبا اغلب خیلی اصیل‌اند.
wegen,wegen|Wegen eines wichtigen Termins musste sie absagen.|به دلیل یک قرار مهم مجبور شد لغو کند.
trotz,trotz|Trotz meiner Müdigkeit blieb ich im Café.|با وجود خستگی‌ام در کافه ماندم.
während,während|Während ich frühstücke, mache ich Yoga.|در حالی که صبحانه می‌خورم، یوگا می‌کنم.
bevor,bevor|Bevor sie wegfliegt, kauft sie einen Bikini.|پیش از پرواز یک بیکینی می‌خرد.
zum,zum|Die Kamera ist zum Fotografieren da.|دوربین برای عکاسی است.
zur,zur|Nur zur Sicherheit nehme ich den Regenschirm mit.|فقط برای اطمینان چتر برمی‌دارم.
""",
}
