"""Original situation cards for the Starten Wir A2 self-study path.

Only Lektion 1 is authored so far; later lessons stay None until their packs
exist. Each row has a goal, a story and its questions, a practical text and
its questions, followed by two spoken tasks.
"""

LESSONS = (
    (
        "با هم‌کلاسی‌های تازه آشنا شوم، احوال‌پررسی کنم و بگویم چرا آلمانی می‌خوانم.",
        "Neue Kontakte",
        "Nila ist neu im Deutschkurs A2 in Berlin. Heute lernt sie Leo kennen. "
        "Leo kommt aus Österreich und wohnt seit drei Jahren in Berlin. "
        "Nila hat früher in Shiraz studiert und arbeitet jetzt als Ärztin. "
        "Sie lernt Deutsch, weil sie mit den Patienten sprechen möchte. "
        "Nach dem Kurs trinken sie zusammen einen Kaffee.",
        ("نیلا و لئو کجا با هم آشنا می‌شوند؟", "در دورهٔ آلمانی", "در فرودگاه", "در فروشگاه"),
        ("لئو چند سال است در برلین زندگی می‌کند؟ به آلمانی بنویس.", "seit drei Jahren", "drei Jahren", "3 Jahren"),
        "Kursliste A2",
        "Deutschkurs A2\nName: Nila Rasti\nStadt: Berlin\nSprachkurs: seit September\nTelefon: 0176 240 58 30\nLehrerin: Frau Weber",
        ("این برگه چه اطلاعاتی می‌دهد؟", "اطلاعات تماس زبان‌آموز", "قیمت کتاب", "برنامهٔ قطار"),
        ("نیلا چه زمانی دوره را شروع کرده است؟", "seit September", "September"),
        "نام خودت را بگو، احوال هم‌کلاسی را بپرس و بگو از چه زمانی آلمانی می‌خوانی.",
        ("Guten Tag! Wie geht's Ihnen?", "Woher kommen Sie?", "Seit wann lernen Sie Deutsch?"),
    ),
    None,
    None,
    None,
    None,
    None,
    None,
    None,
    None,
    None,
    None,
    None,
)


SPOKEN_MODELS = (
    ("Ich heiße Nila Rasti. Ich komme aus dem Iran und wohne seit zwei Jahren in Berlin.",
     "Ich heiße Nila Rasti. Ich lerne Deutsch, weil ich als Ärztin mit den Patienten sprechen möchte."),
    None,
    None,
    None,
    None,
    None,
    None,
    None,
    None,
    None,
    None,
    None,
)


TRANSLATIONS = (
    ("نیلا تازه در دورهٔ A2 در برلین است. امروز با لئو آشنا می‌شود. لئو اهل اتریش است و سه سال است در برلین زندگی می‌کند. نیلا قبلاً در شیراز تحصیل کرده و حالا پزشک است. آلمانی می‌خواند چون می‌خواهد با بیماران حرف بزند. بعد از کلاس با هم قهوه می‌نوشند.",
     "دورهٔ آلمانی A2. نام: نیلا راستی. شهر: برلین. دوره: از سپتامبر. تلفن: 0176 240 58 30. معلم: خانم وبر."),
    None,
    None,
    None,
    None,
    None,
    None,
    None,
    None,
    None,
    None,
    None,
)


from .a2_lessons import collected as _collected_lessons

_lessons, _models, _translations = list(LESSONS), list(SPOKEN_MODELS), list(TRANSLATIONS)
for _number, _data in _collected_lessons().items():
    _index = _number - 1
    if _data.get("lesson"):
        _lessons[_index] = tuple(_data["lesson"])
    if _data.get("spoken_models"):
        _models[_index] = _data["spoken_models"]
    if _data.get("translation"):
        _translations[_index] = tuple(_data["translation"])
LESSONS, SPOKEN_MODELS, TRANSLATIONS = tuple(_lessons), tuple(_models), tuple(_translations)
