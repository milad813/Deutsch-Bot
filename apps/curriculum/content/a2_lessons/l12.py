"""Lektion 12 — Ab in den Urlaub: per-lesson slices for the A2 aggregators."""

DATA = {
    "number": 12,
    "audio": (
        ("2", "Starten wir! Aufgabe 2", 0,
         "این گفت‌وگوها دربارهٔ چیست؟", ("نشانی هتل کوکون", "قیمت اتاق", "رزرو تاکسی"),
         "هتل کوکون کجاست؟", ("rechts", "Das Hotel ist rechts", "rechts vom Schwimmbad")),
        ("6", "Aufgabe 6", 0,
         "این گزارش دربارهٔ چیست؟", ("مسیر یک رستوران", "منوی رستوران", "قیمت اتاق هتل"),
         "رستوران «Goldmarie» کجاست؟", ("am Marktplatz", "direkt am Marktplatz")),
    ),
    "lesson": (
        "در سفر مقصد و محل را درست بگویم، مسیر را نشان بدهم و از برنامه‌های تعطیلات حرف بزنم.",
        "Kurzurlaub an der Ostsee",
        "Mia und Tom fahren am Freitag für ein Wochenende an die Ostsee. "
        "Sie nehmen den Zug bis Kiel und gehen vom Bahnhof zu Fuß bis zum Hotel. "
        "Das Hotel liegt direkt am Strand. Am Samstag fahren sie mit dem Fahrrad aufs Land "
        "und kommen an einem kleinen Kiosk vorbei. Tom freut sich auf das Meer, "
        "Mia interessiert sich für die alten Häuser in der Stadt. Am Sonntag packen sie "
        "die Badehosen ein und warten auf den Zug nach Hause.",
        ("میا و تام چه سفری می‌روند؟", "یک آخر هفته به دریای بالتیک", "یک ماه به کوه", "یک روز به جنگل"),
        ("آن‌ها با چه وسیله‌ای تا کیل می‌روند؟", "mit dem Zug", "Zug", "mit dem Zug bis Kiel"),
        "Wegbeschreibung Hotel Strandblick",
        "Hotel Strandblick\n"
        "Vom Bahnhof: Nehmen Sie die S1 bis zur Haltestelle Markt. "
        "Gehen Sie aus der Station und dann geradeaus bis zur Kreuzung. "
        "An der nächsten Ampel gehen Sie rechts und kommen am Kiosk vorbei. "
        "Das Hotel liegt direkt am Strand.",
        ("این برگه چه چیزی را نشان می‌دهد؟", "مسیر رسیدن به هتل", "منوی رستوران", "قیمت بلیت قطار"),
        ("بعد از ایستگاه مارکت، مسیر چگونه ادامه می‌یابد؟", "geradeaus bis zur Kreuzung", "geradeaus"),
        "نام مقصد سفرت را بگو، از چه چیزی در آنجا خوشت می‌آید و منتظر چه چیزی هستی.",
        ("Wohin fahren Sie im Urlaub?", "Was packen Sie ein?", "Worauf freuen Sie sich?"),
    ),
    "translation": (
        "میا و تام جمعه برای یک آخر هفته به دریای بالتیک می‌روند. با قطار تا کیل و از ایستگاه پیاده تا هتل. "
        "هتل درست کنار ساحل است. شنبه با دوچرخه به روستا می‌روند و از کنار یک کیوسک کوچک می‌گذرند. "
        "تام منتظر دریا است و میا به خانه‌های قدیمی شهر علاقه دارد. یکشنبه مایوها را بسته‌بندی می‌کنند "
        "و منتظر قطار بازگشت هستند.",
        "مسیر هتل استرندبلیک. از ایستگاه: با خط S1 تا ایستگاه مارکت. از ایستگاه بیرون بیایید و مستقیم تا چهارراه بروید. "
        "سر چراغ راهنمایی بعدی به راست بپیچید و از کنار کیوسک بگذرید. هتل درست کنار ساحل است.",
    ),
    "spoken_models": (
        "Im Sommer fahren wir ans Meer. Wir nehmen den Zug bis Kiel und gehen vom Bahnhof bis zum Hotel. "
        "Das Hotel liegt am Strand. Ich freue mich auf das Meer und das gute Essen.",
        "Ich fahre im Winter in die Berge. Ich packe eine Skijacke, Handschuhe und Sonnencreme ein. "
        "Ich übernachte in einem kleinen Hotel und freue mich auf den Schnee.",
    ),
    "sounds": (
        "واکه‌های بلند در Meer، See و Weg",
        "این واژه‌ها را بلند بخوان؛ در Meer، See و Weg واکهٔ e کشیده است و در mehr پایان -r نرم تلفظ می‌شود.",
        ("Meer", "See", "Weg", "mehr"),
    ),
    "grammar_refs": (20, 21, 22, 23),
    "workbook": (
        {"title_fa": "مقصد یا محل", "instructions_fa": "تمرین A5–A7: جمله‌های سفر را با ans/am، in die/in den و aufs/auf dem کامل کن.", "source_ref": "AB Lektion 12 · A5–A7", "minutes": 8, "answer_url": "https://exercises.hueber.de/media/36/Starten_wir_A2_Loesungen_AB.pdf"},
        {"title_fa": "مسیر با bis/aus/von", "instructions_fa": "تمرین B4: مسیر را با bis zum، bis zur، aus dem و vom کامل کن.", "source_ref": "AB Lektion 12 · B4", "minutes": 8, "answer_url": "https://exercises.hueber.de/media/36/Starten_wir_A2_Loesungen_AB.pdf"},
        {"title_fa": "فعل با حرف اضافه", "instructions_fa": "تمرین C7: حرف اضافهٔ درست را در جمله‌های sich freuen، sich ärgern و sich interessieren بگذار.", "source_ref": "AB Lektion 12 · C7", "minutes": 8, "answer_url": "https://exercises.hueber.de/media/36/Starten_wir_A2_Loesungen_AB.pdf"},
        {"title_fa": "wo- و da-", "instructions_fa": "تمرین D2–D3: جمله‌ها را با Worauf/Darauf، Wofür/Dafür و Worüber/Darüber کامل کن.", "source_ref": "AB Lektion 12 · D2–D3", "minutes": 8, "answer_url": "https://exercises.hueber.de/media/36/Starten_wir_A2_Loesungen_AB.pdf"},
    ),
    "scene": (
        "برنامهٔ سفر",
        """
der Kurzurlaub,Kurz mal weg|Wir machen einen Kurzurlaub an der Ostsee.|ما یک سفر کوتاه به دریای بالتیک می‌رویم.
die Städtereise,Rom|Eine Städtereise nach Rom ist teuer, aber schön.|سفر شهری به روم گران است، ولی قشنگ.
der Skiurlaub,in die Berge|Im Winter machen wir Skiurlaub in den Bergen.|زمستان در کوه تعطیلات اسکی می‌کنیم.
einpacken,Badehose|Ich packe die Badehose und die Sonnencreme ein.|مایو و کرم ضدآفتاب را بسته‌بندی می‌کنم.
die Kreuzung,bis zur|Gehen Sie geradeaus bis zur Kreuzung.|مستقیم تا چهارراه بروید.
die Ampel,an der|An der nächsten Ampel gehen Sie rechts.|سر چراغ راهنمایی بعدی به راست بروید.
der Kiosk,vorbeikommen|Kommen Sie am Kiosk vorbei.|از کنار کیوسک بگذرید.
der Hauptbahnhof,bis zum|Fahren Sie bis zum Hauptbahnhof.|تا ایستگاه مرکزی برانید.
das Abenteuer,Nationalpark|Die Reise in den Nationalpark war ein Abenteuer.|سفر به پارک ملی یک ماجراجویی بود.
die Reisepartnerin,gemeinsam|Ich suche eine Reisepartnerin für die Reise.|دنبال یک همراه سفر برای این سفر هستم.
warten (auf + Akkusativ),auf den Bus|Wir warten auf den Bus zum Hotel.|منتظر اتوبوس هتل هستیم.
träumen (von + Dativ),von dem Meer|Ich träume von einem Haus am Meer.|خواب خانه‌ای کنار دریا می‌بینم.
""",
    ),
    "recap": (
        "Mia und Tom machen einen Kurzurlaub an der Ostsee. Sie fahren mit dem Zug bis Kiel und gehen vom Bahnhof "
        "zu Fuß bis zum Hotel. Das Hotel liegt am Strand. Mia interessiert sich für die alten Häuser, "
        "Tom freut sich auf das Meer. Am Sonntag warten sie auf den Zug nach Hause.",
        (
            ("میا و تام به کجا سفر می‌کنند؟", "به دریای بالتیک/به کوه/به خارج/به روستا", "ans Meer / an die Ostsee یعنی به دریا."),
            ("تام منتظر چه چیزی است؟", "دریا/کوه/قطار/هتل", "sich freuen auf das Meer یعنی منتظر دریا بودن."),
        ),
    ),
    "more_examples": """
wo auch immer,Park|Wo auch immer du bist, mach ein Selfie.|هر جا که باشی، یک سلفی بگیر.
die Landschaft,Zugspitze|Die Landschaft an der Zugspitze ist wunderschön.|چشم‌انداز قلهٔ تسوگ‌شپیتسه فوق‌العاده است.
öffentliche Verkehrsmittel,Terminal|Vom Terminal nehmen wir öffentliche Verkehrsmittel.|از ترمینال با وسایل حمل‌ونقل عمومی می‌رویم.
gültig,Airport-Ticket|Das Airport-City-Ticket ist für fünf Personen gültig.|بلیت شهر-فرودگاه برای پنج نفر معتبر است.
hoffentlich,Wetter|Hoffentlich ist das Wetter im Urlaub gut.|امیدوارم هوا در تعطیلات خوب باشد.
""",
}
