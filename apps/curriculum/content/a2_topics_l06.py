"""Grammar-hub topics for Starten wir A2, Lektion 6 — Trends & mehr."""

from .a2_topic_spec import topic

DRILLS = {
    "reflexive": """
Ich _ mich über die grauen Häuser.|ärgere/ärgerst/ärgern/ärgert|من از خانه‌های خاکستری عصبانی می‌شوم.|با ich فعل ärgere می‌آید.
Du _ dich noch in den Mann.|verliebst/verliebe/verliebt/verlieben|تو ممکن است عاشق این مرد شوی.|با du فعل verliebst است.
Wir _ uns ein bisschen.|freuen/freut/freust/freue|ما کمی خوشحال می‌شویم.|با wir فعل freuen است.
Die Polizei _ sich nicht.|freut/freuen/freue/freust|پلیس خوشحال نمی‌شود.|فاعل سوم‌شخص مفرد است: freut sich.
""",
    "in-dies": """
In _ Stadt ist alles grau.|dieser/diesem/diesen/diese|در این شهر همه‌چیز خاکستری است.|Stadt مؤنث است؛ در Dativ dieser.
Wir malen auf _ Mauer.|dieser/diesem/diesen/diese|ما روی این دیوار نقاشی می‌کنیم.|Mauer مؤنث است؛ auf + Dativ: dieser.
Er joggt in _ Park.|diesem/dieser/diesen/diese|او در این پارک می‌دود.|Park مذکر است؛ در Dativ diesem.
Streetart gibt es in _ Städten.|diesen/diesem/dieser/diese|هنر خیابانی در این شهرها هست.|جمع در Dativ: diesen Städten.
""",
    "waehrend": """
Ich bin während _ Films eingeschlafen.|des/der/dem/den|من وسط فیلم خوابم برد.|Film مذکر است؛ Genitiv: des Films.
Während _ Show haben wir nicht telefoniert.|der/des/dem/den|در طول نمایش تلفن نکردیم.|Show مؤنث است؛ در Genitiv der.
Das Sushi kommt in _ Minuten.|fünf/fünfen/fünfe/fünfte|سوشی پنج دقیقهٔ دیگر می‌رسد.|in + Dativ جمع: fünf Minuten.
Der Film beginnt in _ Stunde.|einer/einem/einen/eine|فیلم یک ساعت دیگر شروع می‌شود.|Stunde مؤنث است؛ Dativ: einer.
""",
}

REFERENCE_TABLES = {
    "reflexive": {
        "headers": ["فاعل", "ضمیر بازتابی", "مثال"],
        "rows": [
            ["ich", "mich", "Ich freue mich."],
            ["du", "dich", "Du ärgerst dich."],
            ["er / sie / es", "sich", "Sie freut sich."],
            ["wir", "uns", "Wir freuen uns."],
            ["ihr", "euch", "Freut ihr euch?"],
            ["sie / Sie", "sich", "Sie setzen sich."],
        ],
        "note_fa": "ضمیر بازتابی بعد از فعل صرف‌شده و هماهنگ با فاعل می‌آید.",
    },
    "in-dies": {
        "headers": ["جنس", "Dativ با in", "مثال"],
        "rows": [
            ["مذکر · Park", "in diesem Park", "Er joggt in diesem Park."],
            ["خنثی · Haus", "in diesem Haus", "Sie wohnt in diesem Haus."],
            ["مؤنث · Stadt", "in dieser Stadt", "Hier ist alles grau."],
            ["جمع · Städte", "in diesen Städten", "Streetart gibt es überall."],
        ],
        "note_fa": "پاسخ Wo? با in + Dativ می‌آید؛ برای مقصد in + Akkusativ.",
    },
    "waehrend": {
        "headers": ["عبارت", "معنی", "توضیح"],
        "rows": [
            ["während des Films", "در طول فیلم", "مذکر/خنثی + -s"],
            ["während der Show", "در طول نمایش", "مؤنث بدون -s"],
            ["während der Konzerte", "در طول کنسرت‌ها", "جمع بدون -s"],
            ["in zehn Minuten", "ده دقیقهٔ دیگر", "آینده با in + Dativ"],
            ["in einer Stunde", "یک ساعت دیگر", "مؤنث: einer"],
        ],
        "note_fa": "während همیشه Genitiv می‌گیرد؛ in برای آینده Dativ.",
    },
}

TOPICS = {
    6: (
        topic(
            "reflexive",
            "فعل‌های بازتابی و ضمیر بازتابی",
            "آنا در برنامهٔ تلویزیونی برلین از احساس خودش می‌گوید و مردم شهر از هنر خیابانی حرف می‌زنند.",
            "فعل بازتابی بدون ضمیر کامل نیست: ich freue mich، du freust dich، er freut sich. این ضمیر با فاعل هماهنگ است.\n"
            "ضمیر بعد از فعل صرف‌شده می‌آید: Sie freut sich sehr. در پرسش بله/خیر فعل اول و ضمیر بعد از آن: Freut ihr euch?",
            """
Ich freue _ sehr.|mich/mir/dich/sich|من خیلی خوشحالم.
Er fühlt _ schon besser.|sich/mich/ihm/uns|او حالا حالش بهتر است.
Warum ärgerst du _?|dich/mich/sich/euch|چرا عصبانی می‌شوی؟
Wir beschweren _ über den Lärm.|uns/mich/sich/euch|ما از سر و صدا شکایت می‌کنیم.
            """,
            supplement=(6, 1), drills=DRILLS, tables=REFERENCE_TABLES,
        ),
        topic(
            "in-dies",
            "مکان با in + Dativ و dies-",
            "لنا می‌گوید در این شهر همه‌چیز خاکستری است و آن‌ها در این شهر رنگ می‌آورند.",
            "برای پرسش Wo? حرف اضافهٔ in با Dativ می‌آید. dies- هم مثل آرتیکل صرف می‌شود: diesem (مذکر/خنثی)، dieser (مؤنث)، diesen (جمع).\n"
            "روی سطح‌ها auf + Dativ است: auf dieser Mauer. اگر مقصد باشد، in + Akkusativ: in die Stadt.",
            """
In _ Haus wohnt eine Künstlerin.|diesem/dieser/diesen/diese|در این خانه یک هنرمند زن زندگی می‌کند.
Wir brauchen Farbe in _ Welt.|dieser/diesem/diesen/diese|ما در این دنیا به رنگ نیاز داریم.
Die Künstler malen auf _ Mauer.|dieser/diesem/diesen/diese|هنرمندان روی این دیوار نقاشی می‌کنند.
Streetart ist in _ Städten ein Trend.|diesen/diesem/dieser/diese|هنر خیابانی در این شهرها یک ترند است.
            """,
            supplement=(6, 2), drills=DRILLS, tables=REFERENCE_TABLES,
        ),
        topic(
            "waehrend",
            "زمان: während + Genitiv و in + Dativ",
            "لوکا و میشائلا برای سینمای روباز قرار می‌گذارند: فیلم یک ساعت دیگر شروع می‌شود و میشائلا وسط فیلم خوابیده بود.",
            "während + Genitiv می‌آید: während des Films، während der Show، während der Konzerte. فقط مذکر و خنثی -s می‌گیرند.\n"
            "برای آینده in + Dativ: in zehn Minuten، in einer Stunde. in با seit فرق دارد: in آینده، seit مدت تا حالا.",
            """
Ich habe während _ Konzerts nichts gegessen.|des/der/dem/den|من در طول کنسرت چیزی نخوردم.
Während _ Ferien hat er jeden Tag gespielt.|der/des/dem/den|او در تعطیلات هر روز بازی کرد.
Der Film beginnt in _ Stunde.|einer/einem/einen/eine|فیلم یک ساعت دیگر شروع می‌شود.
Wir sind in _ Minuten am Kino.|zehn/zehnen/zehn Uhr/zehnte|ما ده دقیقهٔ دیگر در سینما هستیم.
            """,
            supplement=(6, 3), drills=DRILLS, tables=REFERENCE_TABLES,
        ),
    ),
}
