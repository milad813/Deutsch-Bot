"""Grammar-hub topics for Lektion 5 — Guten Appetit (einer/welche, hätte, könnte)."""

from .a2_deep import goal
from .a2_grammar_drills import DRILLS as _CENTRAL_DRILLS
from .a2_topic_spec import topic

DRILLS = {
    **_CENTRAL_DRILLS,
    "indefinite-pronoun": """
Sie hat noch _ (das Messer).|eins/einen/eine/welche|او هنوز یکی (چاقو) دارد.|Messer خنثی است و در Akkusativ eins می‌شود.
Ich sehe _ (der Löffel).|einen/einer/eins/welche|من یک قاشق می‌بینم.|Löffel مذکر است و در Akkusativ einen می‌گیرد.
Brauchen wir noch Gläser? — Ja, _.|welche/einen/eins/eine|هنوز لیوان لازم داریم؟ — بله، چند تا.|Gläser جمع است؛ ضمیر آن welche است.
Hast du einen Teller? — Ja, hier ist _.|einer/eins/eine/welche|بشقاب داری؟ — بله، یکی اینجاست.|Teller مذکر است؛ ضمیر Nominativ آن einer است.
""",
    "konjunktiv2-wish": """
Ich _ gerne das Schnitzel.|hätte/haben/hatte/hättest|من شنیتسل می‌خواهم.|برای سفارش مؤدبانه hätte می‌آید.
Sie _ gerne eine Suppe.|hätte/hätten/haben/hattest|او سوپ می‌خواهد.|فاعل sie مفرد است؛ شکل hätte می‌آید.
_ Sie gerne noch etwas?|Hätten/Hätte/Hättest/Hatten|چیز دیگری میل دارید؟|برای خطاب رسمی Sie شکل hätten می‌آید.
Wir _ gerne einen Tisch reservieren.|hätten/hätte/haben/hatten|می‌خواهیم میز رزرو کنیم.|با wir شکل hätten می‌آید.
""",
    "konjunktiv2-polite": """
_ du mir das Salz geben?|Könntest/Könnte/Könnten/Kannst|می‌توانی نمک را به من بدهی؟|با du شکل könntest می‌آید.
Könnten wir bitte die Rechnung _?|bringen/bringt/bringe/gebracht|می‌توانیم لطفاً صورتحساب را بیاوریم؟|بعد از könnten مصدر bringen می‌آید.
Könnte ich bitte die Speisekarte _?|haben/habe/hat/hast|می‌توانم لطفاً منو را بگیرم؟|بعد از könnte مصدر haben می‌آید.
Könnten Sie die Rechnung bitte _?|bringen/bringt/bringen Sie/bringe|می‌توانید لطفاً صورتحساب را بیاورید؟|فعل اصلی به صورت مصدر در پایان می‌آید.
""",
}

REFERENCE_TABLES = {
    "indefinite-pronoun": {
        "headers": ["جنس", "Nominativ", "Akkusativ", "مثال"],
        "rows": [
            ["مذکر · der Löffel", "einer", "einen", "Hier ist doch einer."],
            ["خنثی · das Messer", "eins", "eins", "Da ist doch eins."],
            ["مؤنث · die Tüte", "eine", "eine", "Ich habe noch eine."],
            ["جمع · die Gläser", "welche", "welche", "Wir brauchen noch welche."],
        ],
        "note_fa": "در Akkusativ فقط مذکر تغییر می‌کند: einer → einen.",
    },
    "konjunktiv2-wish": {
        "headers": ["ضمیر", "hätte", "مثال"],
        "rows": [
            ["ich", "hätte", "Ich hätte gerne einen Salat."],
            ["du", "hättest", "Hättest du Lust auf Fisch?"],
            ["er / sie", "hätte", "Sie hätte gerne eine Suppe."],
            ["wir", "hätten", "Wir hätten gerne eine Rechnung."],
            ["ihr", "hättet", "Hättet ihr gerne Wasser?"],
            ["sie / Sie", "hätten", "Hätten Sie gerne ein Dessert?"],
        ],
        "note_fa": "hätte از hatte می‌آید و برای سفارش مؤدبانه با gerne می‌آید.",
    },
    "konjunktiv2-polite": {
        "headers": ["ضمیر", "könnte", "درخواست"],
        "rows": [
            ["ich", "könnte", "Könnte ich bitte zahlen?"],
            ["du", "könntest", "Könntest du mir helfen?"],
            ["er / sie", "könnte", "Könnte sie die Rechnung bringen?"],
            ["wir", "könnten", "Könnten wir bitte bestellen?"],
            ["ihr", "könntet", "Könntet ihr Wasser bringen?"],
            ["sie / Sie", "könnten", "Könnten Sie etwas empfehlen?"],
        ],
        "note_fa": "بعد از könnte فعل اصلی به صورت مصدر در پایان جمله می‌آید.",
    },
}

TOPICS = {
    5: (
        topic(
            "indefinite-pronoun",
            "ضمیرهای نامعین — einer، eins، eine، welche",
            "در آشپزخانه، تئو دنبال قاشق و لیوان می‌گردد و پدرش چیزها را نشان می‌دهد. در فروشگاه هم از موجودی می‌پرسند.",
            "وقتی اسم از قبل معلوم است، آن را تکرار نکن و ضمیر نامعین را با جنس آن هماهنگ کن: der → einer، das → eins، die → eine، جمع → welche.\n"
            "در Akkusativ شکل‌ها یکی می‌مانند، فقط مذکر از einer به einen تغییر می‌کند: Ich habe noch einen.\n"
            "این ضمیرها بعد از haben، brauchen، kaufen و nehmen می‌آیند و جای اسم حذف‌شده را می‌گیرند.\n"
            "با doch جمله دوستانه می‌شود: Hier ist doch einer. / Da sind doch welche.",
            """
Ich brauche einen Löffel. — Hier ist doch _.|einer/eins/eine/welche|به قاشق نیاز دارم. — یکی اینجاست.
Wo ist ein Glas? — Da ist doch _.|eins/einer/eine/welche|لیوان کجاست؟ — یکی آنجاست.
Wir brauchen Tüten. — Hier sind doch _.|welche/einen/eins/eine|به کیسه نیاز داریم. — اینجا هستند.
Ich habe noch eine Tüte. — Ich habe noch _.|eine/einen/eins/welche|هنوز یک کیسه دارم. — هنوز یکی دارم.
            """,
            supplement=(5, 1),
            drills=DRILLS,
            tables=REFERENCE_TABLES,
        ),
        topic(
            "konjunktiv2-wish",
            "سفارش مؤدبانه با hätte gerne",
            "میا و مکس در رستوران وین منو را می‌گیرند و با ادب غذا سفارش می‌دهند.",
            "برای سفارش مؤدبانه از Konjunktiv II فعل haben استفاده کن: ich hätte gerne ... .\n"
            "شکل‌ها را از hatte بساز و Umlaut اضافه کن: hätte، hättest، hätte، hätten، hättet، hätten.\n"
            "بعد از hätte gerne مفعول در Akkusativ می‌آید: Ich hätte gerne einen Salat. / Wir hätten gerne eine Rechnung.\n"
            "در پرسش فعل اول می‌آید: Hättest du Lust auf Fisch? / Hätten Sie gerne noch etwas?",
            """
Ich _ gerne einen Salat.|hätte/hatte/habe/haben|لطفاً یک سالاد می‌خواهم.
Wir _ gerne eine Rechnung.|hätten/hätte/hättest/hatten|لطفاً صورتحساب می‌خواهیم.
_ du Lust auf Fisch?|Hättest/Hätte/Hätten/Hattest|دوست داری ماهی بخوری؟
Als Nachspeise _ ich gerne ein Eis.|hätte/hatte/haben/hättest|برای دسر بستنی می‌خواهم.
            """,
            supplement=(5, 3),
            drills=DRILLS,
            tables=REFERENCE_TABLES,
        ),
        topic(
            "konjunktiv2-polite",
            "درخواست مؤدبانه با könnte",
            "در رستوران میا و مکس سفارش می‌دهند و صورتحساب می‌خواهند؛ هیچ‌وقت با دستور مستقیم حرف نمی‌زنند.",
            "Konjunktiv II فعل können برای پرسش و درخواست مؤدبانه است: könnte، könntest، könnte، könnten، könntet، könnten.\n"
            "در پرسش könnte اول می‌آید و فاعل بعد از آن: Könnten wir bitte bestellen?\n"
            "فعل اصلی به صورت مصدر در پایان جمله می‌آید: Könnte ich bitte zahlen? / Könnten Sie die Rechnung bringen?\n"
            "bitte لحن را نرم می‌کند: Könnten wir bitte bestellen? / Könnte ich bitte zahlen?",
            """
_ wir bitte bestellen?|Könnten/Können/konnten/Könnte|می‌توانیم لطفاً سفارش بدهیم؟
_ ich bitte zahlen?|Könnte/Könnten/Kann/Konnte|می‌توانم لطفاً حساب کنم؟
_ Sie mir etwas empfehlen?|Könnten/Könnte/Könntest/Konnten|می‌توانید چیزی به من پیشنهاد کنید؟
Könnte ich bitte ein Wasser _?|haben/habe/hat/hast|می‌توانم لطفاً یک آب بگیرم؟
            """,
            supplement=(5, 4),
            drills=DRILLS,
            tables=REFERENCE_TABLES,
        ),
    ),
}
