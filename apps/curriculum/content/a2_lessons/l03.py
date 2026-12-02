"""Lektion 3 — Familie und Freunde: situations, audio, scene and recap data."""

DATA = {
    "number": 3,
    "audio": (
        ("START", "Starten wir! Aufgabe 1", 0,
         "در این صدا چه چیزی معرفی می‌شود؟",
         ("اعضای یک خانواده", "قیمت لباس", "ساعت شروع کلاس"),
         "امیل چه نسبتی با لیزا دارد؟",
         ("ihr Bruder", "Bruder")),
        ("11", "Aufgabe 11 · Skript A", 0,
         "این داستان دربارهٔ چیست؟",
         ("آشنایی پدر و مادر در یک مهمانی", "خرید چتر در فروشگاه", "سفر به اتریش"),
         "سیندی چه چیزی به راوی قرض داد؟",
         ("Regenschirm", "einen Regenschirm", "den Regenschirm")),
    ),
    "workbook_tracks": {
        (3, 1): ("4", "Track 10 Lektion 03 A4", "10-a4.mp3"),
    },
    "lesson": (
        "با واژه‌های خانواده اعضای خانواده‌ام را معرفی کنم، ظاهر و شخصیتشان را توصیف کنم، از گذشته با war/hatte بگویم و با sollte توصیه بدهم.",
        "Fotos aus Shiraz",
        "Nila zeigt Leo Fotos von ihrer Familie. «Das ist meine Mutter. Sie ist Lehrerin und war früher in Shiraz "
        "sehr glücklich. Und das ist mein Vater. Er war Ingenieur, aber jetzt ist er Rentner.» "
        "Leo fragt: «Hast du Geschwister?» Nila sagt: «Ja, einen Bruder. Er heißt Reza, ist Arzt und verheiratet. "
        "Seine Tochter ist drei Jahre alt.» Leo lacht: «Deine Familie ist ja ziemlich groß!» "
        "Nila antwortet: «Ja, und meine Eltern hatten immer wenig Zeit. Aber jeden Freitag waren wir zusammen.»",
        ("نیلا در این متن چه کاری می‌کند؟", "عکس‌های خانواده‌اش را نشان می‌دهد", "بلیت قطار می‌خرد"),
        ("برادر نیلا چه شغلی دارد؟", "Arzt", "er ist Arzt", "als Arzt"),
        "Stammbaum",
        "Familie Rasti\nVater: Ali Rasti, 62, Ingenieur (Rentner)\nMutter: Mina Rasti, 58, Lehrerin\n"
        "Sohn: Reza, 34, Arzt – verheiratet\nTochter: Sara, 3\nTochter: Nila, 29, ledig",
        ("این برگه چه اطلاعاتی می‌دهد؟", "اعضای خانواده و شغلشان", "قیمت بلیت هواپیما"),
        ("دختر رضا چند سال دارد؟", "drei", "3", "drei Jahre"),
        "خانواده‌ات را معرفی کن: بگو چند نفر هستند، پدر و مادرت چه می‌کنند و یکی از آن‌ها را توصیف کن.",
        ("Wie heißt dein Bruder?", "Was macht er?", "Wie ist er?"),
    ),
    "translation": (
        "نیلا عکس‌های خانواده‌اش را به لئو نشان می‌دهد. «این مادرم است. او معلم است و قبلاً در شیراز خیلی خوشحال بود. و این پدرم است. او مهندس بود، ولی حالا بازنشسته است.» لئو می‌پرسد: «خواهر و برادر داری؟» نیلا می‌گوید: «بله، یک برادر. اسمش رضاست، پزشک است و ازدواج کرده. دخترش سه ساله است.» لئو می‌خندد: «خانوادهٔ تو واقعاً نسبتاً بزرگ است!» نیلا جواب می‌دهد: «بله، و والدینم همیشه وقت کمی داشتند. ولی هر جمعه با هم بودیم.»",
        "خانوادهٔ راستی — پدر: علی راستی، ۶۲ ساله، مهندس (بازنشسته). مادر: مینا راستی، ۵۸ ساله، معلم. پسر: رضا، ۳۴ ساله، پزشک — ازدواج کرده. دختر: سارا، ۳ ساله. دختر: نیلا، ۲۹ ساله، مجرد.",
    ),
    "spoken_models": (
        "Meine Familie ist nicht besonders groß. Mein Vater war Ingenieur und meine Mutter ist Lehrerin. "
        "Ich habe einen Bruder. Er ist Arzt und hat eine Tochter. Meine Eltern hatten wenig Zeit, aber wir waren jeden Freitag zusammen.",
        "Meine Schwester heißt Sara. Sie ist groß und schlank und sehr freundlich. Sie war früher Kindergärtnerin, "
        "aber jetzt studiert sie. Wir sehen uns oft und wir kennen uns natürlich sehr gut.",
    ),
    "sounds": (
        "واکه‌های بلند و کوتاه در واژه‌های خانواده",
        "نمونه‌ها را بلند بخوان: در «Vater» و «Sohn» واکه بلند است و در «Tante» و «hatten» کوتاه. بعد جملهٔ «Mein Vater war Lehrer» را تکرار کن.",
        ("Vater", "Tante", "Sohn", "Tochter", "hatten", "war"),
    ),
    "grammar_refs": (2, 6, 11, 13),
    "workbook": (
        (37, "Familienwörter", "تمرین A2a–2d کتاب کار را کامل کن: واژه‌های خانواده را دسته‌بندی کن و نوع خانواده را تشخیص بده."),
        (41, "Charakter", "تمرین B4 و B5: جفت‌های متضاد صفت‌ها را پیدا کن و صفت درست را در جمله بگذار."),
        (39, "war und hatte", "تمرین B11a–11f: فرم‌های sein و haben در Präteritum را در جدول بنویس."),
        (47, "Tipps mit sollte", "تمرین C11b و C12: فرم‌های sollen در Konjunktiv II را کامل کن."),
    ),
    "scene": (
        "عکس‌های خانواده",
        """
der Enkel,Stammbaum|Mein Enkel ist drei Jahre alt.|نوه‌ام سه ساله است.
die Enkelin,Stammbaum|Meine Enkelin wohnt in Hamburg.|نوه‌ام در هامبورگ زندگی می‌کند.
der Onkel,Familie|Mein Onkel kommt zu Besuch.|عمویم به دیدن ما می‌آید.
die Tante,Familie|Meine Tante kocht sehr gut.|خاله‌ام خیلی خوب غذا می‌پزد.
der Sohn,Eltern|Ihr Sohn studiert Medizin.|پسرش پزشکی می‌خواند.
die Tochter,Eltern|Unsere Tochter geht zur Schule.|دخترمان به مدرسه می‌رود.
der Cousin,Verwandten|Mein Cousin lebt in Wien.|پسرعمویم در وین زندگی می‌کند.
die Cousine,Verwandten|Meine Cousine ist Lehrerin.|دخترعمویم معلم است.
der Stammbaum,Familie|Der Stammbaum zeigt unsere Familie.|شجره‌نامه خانوادهٔ ما را نشان می‌دهد.
die Verwandten,Familie|Wir besuchen die Verwandten.|ما به دیدن خویشاوندان می‌رویم.
schwanger,Baby|Meine Schwester ist schwanger.|خواهرم باردار است.
streiten,Geschwister|Die Geschwister streiten oft.|خواهر و برادرها اغلب دعوا می‌کنند.
hübsch,Aussehen|Dein Kleid ist hübsch.|پیراهن تو زیباست.
schlank,Aussehen|Sie ist groß und schlank.|او قدبلند و لاغر است.
""",
    ),
    "recap": (
        "Meine Familie ist ziemlich groß. Mein Vater war Lehrer und meine Mutter ist Kindergärtnerin. "
        "Ich habe einen Bruder und zwei Schwestern. Mein Bruder ist Arzt und hat eine Tochter. "
        "Früher hatten wir wenig Zeit, aber wir waren jeden Sonntag bei meiner Oma. "
        "Meine Freundin sagt: «Ihr solltet euch öfter treffen!»",
        (
            ("پدر راوی چه کاره بود؟", "معلم/پزشک/مهندس/راننده", "war Lehrer یعنی معلم بود."),
            ("دوستم چه توصیه‌ای می‌کند؟", "بیشتر همدیگر را ببینید/بیشتر کار کنید/کمتر تلفن بزنید/به سفر بروید", "Ihr solltet euch öfter treffen یعنی باید بیشتر همدیگر را ببینید."),
        ),
    ),
    "more_examples": """
der Bekannte,Freunde|Ein Bekannter von mir wohnt in Berlin.|یک آشنا در برلین دارم.
die Nachbarin,Freunde|Meine Nachbarin hilft mir immer.|همسایه‌ام همیشه به من کمک می‌کند.
vorsichtig,Facebook|Sei vorsichtig im Internet!|در اینترنت محتاط باش!
denken,Präteritum|Ich denke oft an meine Familie.|اغلب به خانواده‌ام فکر می‌کنم.
die Zukunft,Brief|Die Zukunft ist ungewiss.|آینده نامعلوم است.
""",
}
