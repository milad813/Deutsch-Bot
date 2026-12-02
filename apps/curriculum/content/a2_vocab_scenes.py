"""Short original A2 scenes and bilingual examples for the vocabulary route.

Only Lektion 1 is authored; the other lessons return empty data until their
packs exist, so lookups stay safe.
"""

SCENES = {
    1: ("روز اول دورهٔ A2", """
Freut mich sehr.,Hallo|Hallo! Ich heiße Nila. Freut mich sehr!|سلام! اسم من نیلاست. از آشنایی خوشوقتم!
kennen lernen,Frage|Ich möchte dich kennen lernen. Darf ich eine Frage stellen?|می‌خواهم با تو آشنا شوم. اجازه هست یک سؤال بپرسم؟
Mir geht's gut.,Wie geht's|Hallo Leo! Wie geht's dir? — Danke, mir geht's gut.|سلام لئو! حالت چطور است؟ — ممنون، حالم خوب است.
interessieren,Kultur|Die Kultur in Berlin interessiert mich sehr.|فرهنگ برلین خیلی برایم جالب است.
persönlich,Frage|Das ist eine persönliche Frage.|این یک سؤال شخصی است.
Sprachkurs,seit|Ich lerne seit einem Jahr Deutsch im Sprachkurs.|یک سال است در دورهٔ زبان آلمانی می‌خوانم.
Gastfamilie,Agentur|Die Agentur hat mir eine Gastfamilie vermittelt.|آژانس یک خانوادهٔ میزبان برایم پیدا کرد.
Kauffrau,Büromanagement|Sie ist Kauffrau für Büromanagement.|او بازرگان مدیریت دفتری است.
erfolgreich,zufrieden|Sie ist erfolgreich und mit ihrem Job zufrieden.|او موفق است و از کارش راضی است.
Projekt,kontrollieren|Ich plane und kontrolliere viele Projekte.|پروژه‌های زیادی را برنامه‌ریزی و بررسی می‌کنم.
weil,Warum?|Warum lernst du Deutsch? — Weil ich hier arbeiten möchte.|چرا آلمانی می‌خوانی؟ — چون می‌خواهم اینجا کار کنم.
bedeuten,Was heißt...,Was bedeutet...?|Was bedeutet das? Was heißt das auf Deutsch?|این یعنی چه؟ به آلمانی چه می‌شود؟
Prüfung,eine Prüfung machen|Nächste Woche mache ich eine Prüfung.|هفتهٔ آینده آزمون می‌دهم.
Unterkunft,Verpflegung|Unterkunft und Verpflegung sind frei.|اقامت و غذا رایگان است.
selbstständig,zufrieden|Sie arbeitet selbstständig und ist zufrieden.|او مستقل کار می‌کند و راضی است.
Das ist wirklich interessant!,Berlin|Berlin ist bunt — das ist wirklich interessant!|برلین رنگارنگ است — این واقعاً جالب است!
Ganz klar, ...|Ganz klar, dann musst du Deutsch lernen.|کاملاً روشن است، پس باید آلمانی یاد بگیری.
montags,mittwochs|Montags und mittwochs gehe ich in den Sprachkurs.|دوشنبه‌ها و چهارشنبه‌ها به دورهٔ زبان می‌روم.
"""),
    2: ("", ""),
    3: ("", ""),
    4: ("", ""),
    5: ("", ""),
    6: ("", ""),
    7: ("", ""),
    8: ("", ""),
    9: ("", ""),
    10: ("", ""),
    11: ("", ""),
    12: ("", ""),
}


def scene(number):
    title, lines = SCENES.get(number, ("", ""))
    return title, [line.split("|", 2) for line in lines.strip().splitlines()]


def word_examples(number, german):
    _, lines = scene(number)
    lines.extend(line.split("|", 2) for line in MORE_EXAMPLES.get(number, "").strip().splitlines())
    key = german.casefold().replace(",", "")
    return [(de, fa) for words, de, fa in lines if key in words.casefold().split(",")]


# Recap after the whole lesson: a short text and two decisions in the same scene.
RECAPS = {
    1: (
        "Nila lernt seit einem Jahr Deutsch. Sie wohnt seit zwei Jahren in Berlin und arbeitet als Ärztin. "
        "Sie lernt Deutsch, weil sie mit den Patienten sprechen möchte.",
        (
            ("چند وقت است نیلا آلمانی می‌خواند؟", "یک سال/دو سال/سه ماه/پنج سال", "seit einem Jahr یعنی یک سال است."),
            ("نیلا چرا آلمانی می‌خواند؟", "برای صحبت با بیماران/برای سفر/برای کار در اتریش/برای خرید کتاب",
             "جملهٔ weil ... mit den Patienten sprechen möchte دلیل را می‌گوید."),
        ),
    ),
    2: ("", ()),
    3: ("", ()),
    4: ("", ()),
    5: ("", ()),
    6: ("", ()),
    7: ("", ()),
    8: ("", ()),
    9: ("", ()),
    10: ("", ()),
    11: ("", ()),
    12: ("", ()),
}

MORE_EXAMPLES = {
    1: """
Was heißt...,Was bedeutet...?|Was heißt „Kurs“? — Was bedeutet „Unterkunft“?|«Kurs» چه معنی می‌دهد؟ — «Unterkunft» یعنی چه؟
Warum?,weil|Warum wohnst du in Berlin? — Weil ich hier arbeite.|چرا در برلین زندگی می‌کنی؟ — چون اینجا کار می‌کنم.
Das ist neu für mich!|Diese Kultur ist neu für mich.|این فرهنگ برای من تازه است.
Ach ja?,Wirklich?|Ach ja? Das wusste ich nicht. Wirklich?|واقعاً؟ این را نمی‌دانستم. واقعاً؟
Europa,reisen|Ich reise durch Europa und lerne viele Kulturen kennen.|در اروپا سفر می‌کنم و فرهنگ‌های زیادی را می‌شناسم.
""",
    2: "",
    3: "",
    4: "",
    5: "",
    6: "",
    7: "",
    8: "",
    9: "",
    10: "",
    11: "",
    12: "",
}


from .a2_lessons import collected as _collected_lessons

for _number, _data in _collected_lessons().items():
    if _data.get("scene"):
        SCENES[_number] = tuple(_data["scene"])
    if _data.get("recap"):
        RECAPS[_number] = _data["recap"]
    if _data.get("more_examples"):
        MORE_EXAMPLES[_number] = _data["more_examples"]
