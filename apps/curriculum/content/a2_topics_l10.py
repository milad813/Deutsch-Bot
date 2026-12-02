"""Grammar-hub cards for Lektion 10 — polite requests, Genitiv, adjectives, lassen."""

from .a2_topic_spec import topic

DRILLS = {
    "genitive-shopping": """
Die Farbe _ Jahres ist Blau.|des/der/dem/den|رنگ سال آبی است.
Die Qualität _ Wolle ist gut.|der/des/dem/den|کیفیت پشم خوب است.
Die Farbe _ Schuhe ist schwarz.|der/des/dem/den|رنگ کفش‌ها مشکی است.
Das ist die Größe _ Hauses.|des/der/dem/den|این اندازهٔ خانه است.
""",
    "adjective-definite": """
Der _ Anzug gefällt mir.|blaue/blauen/blauer/blaues|کت آبی خوشم می‌آید.
Ich suche den _ Job.|richtigen/richtige/richtiger/richtigem|دنبال شغل درست می‌گردم.
Ich bin mit dem _ Golf zufrieden.|neuen/neue/neuer/neuem|از گلف جدید راضی هستم.
Die _ Schuhe sind schmutzig.|italienischen/italienische/italienischer/italienisches|کفش‌های ایتالیایی کثیف هستند.
""",
    "lassen-infinitive": """
Ich _ die Fenster putzen.|lasse/lässt/lassen/lasst|می‌گذارم پنجره‌ها را تمیز کنند.
Er _ den Stuhl reparieren.|lässt/lasse/lassen/lasst|او می‌گذارد صندلی را تعمیر کنند.
Wir _ das Auto waschen.|lassen/lässt/lasst/lasse|می‌گذاریم ماشین را بشویند.
Ihr _ die Hemden waschen.|lasst/lässt/lassen/lasse|شما می‌گذارید پیراهن‌ها شسته شوند.
""",
    "polite-duerfen": """
_ ich Sie bitten?|Darf/Dürfen/Dürft/Darfst|اجازه هست از شما خواهش کنم؟
_ wir es für Sie bestellen?|Dürfen/Darf/Dürft/Darfst|اجازه هست برایتان سفارش بدهیم؟
Bis nächsten Dienstag? Ist das _ Ordnung?|in/auf/an/zu|تا سه‌شنبهٔ آینده؟ اشکالی ندارد؟
Ich _ gerne einen Kaffee.|hätte/habe/hat/hattest|لطفاً یک قهوه می‌خواستم.
""",
}

REFERENCE_TABLES = {
    "genitive-shopping": {
        "headers": ["جنس", "Genitiv", "مثال"],
        "rows": [
            ["مذکر · der Anzug", "des", "die Farbe des Anzugs"],
            ["خنثی · das Jahr", "des", "die Farbe des Jahres"],
            ["مؤنث · die Wolle", "der", "die Qualität der Wolle"],
            ["جمع · die Schuhe", "der", "die Farbe der Schuhe"],
        ],
        "note_fa": "مذکر و خنثی -s/-es می‌گیرند؛ مؤنث و جمع با der بدون تغییر می‌آیند.",
    },
    "adjective-definite": {
        "headers": ["حالت", "مذکر", "خنثی", "مؤنث", "جمع"],
        "rows": [
            ["Nominativ", "der blaue", "das neue", "die schwarze", "die italienischen"],
            ["Akkusativ", "den blauen", "das neue", "die schwarze", "die italienischen"],
            ["Dativ", "dem blauen", "dem neuen", "der schwarzen", "den italienischen"],
        ],
        "note_fa": "جمع در Nominativ/Akkusativ -en و در Dativ نیز -en می‌گیرد.",
    },
    "lassen-infinitive": {
        "headers": ["ضمیر", "lassen", "مثال"],
        "rows": [
            ["ich", "lasse", "Ich lasse die Fenster putzen."],
            ["du", "lässt", "Du lässt das Auto waschen."],
            ["er / sie", "lässt", "Er lässt den Stuhl reparieren."],
            ["wir", "lassen", "Wir lassen die Betten machen."],
            ["ihr", "lasst", "Ihr lasst die Hemden waschen."],
            ["sie / Sie", "lassen", "Sie lassen alles machen."],
        ],
        "note_fa": "مصدر در پایان جمله می‌آید: lassen + ... + Infinitiv.",
    },
    "polite-duerfen": {
        "headers": ["کارکرد", "عبارت", "پاسخ"],
        "rows": [
            ["درخواست", "Darf ich Sie bitten?", "Ja, sehr gerne."],
            ["پیشنهاد", "Dürfen wir es bestellen?", "Aber ja."],
            ["تأیید", "Ist das in Ordnung?", "Ja, das ist in Ordnung."],
            ["رد مؤدبانه", "Im Moment leider nicht.", "Tut mir leid."],
        ],
        "note_fa": "dürfen در جایگاه اول جملهٔ پرسشی می‌آید.",
    },
}

TOPICS = {
    10: (
        topic("genitive-shopping", "مالکیت با Genitiv در خرید",
              "در فروشگاه دربارهٔ رنگ، کیفیت و اندازهٔ محصول حرف می‌زنی.",
              "Genitiv مالکیت را نشان می‌دهد: die Farbe des Jahres.\nاسم مذکر و خنثی des + -s/-es می‌گیرد و اسم مؤنث و جمع der می‌گیرد.\nدر گفتار عامیانه گاهی von + Dativ می‌آید، ولی در نوشتار Genitiv بهتر است.",
              """
Die Farbe _ Jahres ist Blau.|des/der/dem/den|رنگ سال آبی است.
Die Qualität _ Wolle ist gut.|der/des/dem/den|کیفیت پشم خوب است.
Die Farbe _ Schuhe ist schwarz.|der/des/dem/den|رنگ کفش‌ها مشکی است.
Das ist die Größe _ Hauses.|des/der/dem/den|این اندازهٔ خانه است.
              """, supplement=(10, 2), drills=DRILLS, tables=REFERENCE_TABLES),
        topic("adjective-definite", "صفت پیش از اسم با آرتیکل معرفه",
              "لباس انتخاب می‌کنی و دربارهٔ رنگ و اندازهٔ آن نظر می‌دهی.",
              "صفت پس از آرتیکل معرفه پایانه می‌گیرد: der blaue Anzug.\nدر Nominativ مذکر/خنثی/مؤنث -e و جمع -en است.\nدر Akkusativ فقط مذکر -en می‌گیرد و در Dativ همهٔ جنس‌ها -en دارند: mit dem neuen Golf.",
              """
Der _ Anzug gefällt mir.|blaue/blauen/blauer/blaues|کت آبی خوشم می‌آید.
Ich suche den _ Job.|richtigen/richtige/richtiger/richtigem|دنبال شغل درست می‌گردم.
Ich bin mit dem _ Golf zufrieden.|neuen/neue/neuer/neuem|از گلف جدید راضی هستم.
Die _ Schuhe sind schmutzig.|italienischen/italienische/italienischer/italienisches|کفش‌های ایتالیایی کثیف هستند.
              """, supplement=(10, 3), drills=DRILLS, tables=REFERENCE_TABLES),
        topic("lassen-infinitive", "واگذاری کار با lassen + مصدر",
              "در دفتر و خانه کارها را به دیگران واگذار می‌کنی.",
              "lassen یعنی «واگذار کردن» و با مصدر می‌آید: Ich lasse die Fenster putzen.\nصرف: ich lasse، du lässt، er/sie lässt، wir lassen، ihr lasst، sie/Sie lassen.\nضمیر مفعول Akkusativ پیش از مصدر می‌آید: Er lässt ihn reparieren.",
              """
Ich _ die Fenster putzen.|lasse/lässt/lassen/lasst|می‌گذارم پنجره‌ها را تمیز کنند.
Er _ den Stuhl reparieren.|lässt/lasse/lassen/lasst|او می‌گذارد صندلی را تعمیر کنند.
Wir _ das Auto waschen.|lassen/lässt/lasst/lasse|می‌گذاریم ماشین را بشویند.
Ihr _ die Hemden waschen.|lasst/lässt/lassen/lasse|شما می‌گذارید پیراهن‌ها شسته شوند.
              """, supplement=(10, 4), drills=DRILLS, tables=REFERENCE_TABLES),
        topic("polite-duerfen", "درخواست مؤدبانه با dürfen",
              "در فروشگاه چیزی می‌خواهی یا پیشنهادی مؤدبانه می‌دهی.",
              "برای درخواست مؤدبانه dürfen را اول جمله بیاور: Darf ich Sie bitten?\nبرای پیشنهاد از طرف فروشگاه: Dürfen wir es für Sie bestellen?\nتأیید با Ist das in Ordnung? و پاسخ مؤدبانه با Ja, sehr gerne. / Im Moment leider nicht.",
              """
_ ich Sie bitten?|Darf/Dürfen/Dürft/Darfst|اجازه هست از شما خواهش کنم؟
_ wir es für Sie bestellen?|Dürfen/Darf/Dürft/Darfst|اجازه هست برایتان سفارش بدهیم؟
Bis nächsten Dienstag? Ist das _ Ordnung?|in/auf/an/zu|تا سه‌شنبهٔ آینده؟ اشکالی ندارد؟
Ich _ gerne einen Kaffee.|hätte/habe/hat/hattest|لطفاً یک قهوه می‌خواستم.
              """, supplement=(10, 1), drills=DRILLS, tables=REFERENCE_TABLES),
    ),
}
