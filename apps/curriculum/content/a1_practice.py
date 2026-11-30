"""Original exercises for the grammar contrasts in the four teaching nights.

Each row is a task, German frame, accepted answer, and explanatory feedback.
The reference numbers are chapters in Wie Deutsch's Grammatik A1 companion.
"""

GRAMMAR_REFERENCES = (
    (6, 3, 18, 11), (5, 2, 5, 5), (4, 6, 11, 13), (9, 13, 20, 20),
    (12, 8, 8, 15), (20, 12, 9, 11), (15, 13, 10, 6), (12, 5, 14, 16),
    (8, 20, 14, 18), (None, 11, 10, 19), (5, 16, 8, 8), (12, 12, 8, None),
)

# Small pronunciation tasks are anchored to words or chunks from the lesson.
SOUNDS = (
    ("الفبا و نام", "نامت را یک بار هجی کن. در نمونه‌ها به تفاوت صدای ei و ie گوش بده.", ("mein", "wie", "Wie heißen Sie?")),
    ("تکیهٔ سؤال", "روی واژهٔ پرسشی کمی تأکید کن. سپس سؤال را با نام دیگری تکرار کن.", ("Wie geht es Ihnen?", "Wie alt bist du?")),
    ("صدای ch", "به جای زبان در دو نمونه گوش بده و هر دو را کوتاه تکرار کن.", ("ich", "Buch", "Ich lese ein Buch.")),
    ("تکیهٔ فعل جداشدنی", "در مصدر به تکیهٔ an گوش بده. بعد جمله را با پیشوند در پایان بگو.", ("anrufen", "Ich rufe Leo an.")),
    ("sp و st آغاز واژه", "دو واژه را اول جدا و بعد در یک عبارت بلند بگو.", ("Sport", "Stadt", "in die Stadt gehen")),
    ("واکه‌های ö و ü", "با لب‌های گرد نمونه‌ها را تکرار کن. سپس ترکیب کامل را بگو.", ("schön", "Küche", "eine schöne Küche")),
    ("شنیدن یک تاریخ کامل", "پسوند عدد را هم بگو. سپس تاریخ را برای قرار خودت عوض کن.", ("am ersten Mai", "am zweiten Mai", "am dritten Mai")),
    ("گروه‌بندی اعلان", "بین زمان حرکت و شمارهٔ خط یک مکث کوتاه بگذار و دوباره جمله را بگو.", ("Der Zug fährt um zehn Uhr von Gleis drei ab.",)),
    ("آهنگِ درخواست", "به آهنگ درخواست گوش بده. بعد نوشیدنی را با انتخاب خودت جایگزین کن.", ("Für mich bitte ein Wasser.",)),
    ("تکیهٔ بخش مهم خبر", "در هر جمله فقط مقصد یا کار اصلی را برجسته‌تر بگو.", ("Ich bin nach Köln gefahren.", "Ich habe dort Fotos gemacht.")),
    ("تفاوت لحن توصیه و پرسش", "توصیه را آرام ادا کن. بعد با همان واژه‌ها یک پرسش بساز.", ("Sie müssen heute zu Hause bleiben.", "Muss ich heute zu Hause bleiben?")),
    ("مکث پیام صوتی", "بین زمان و محل یک مکث کوتاه کن. سپس زمان دعوت را عوض کن.", ("Wir treffen uns am Freitag um sechs im Café.",)),
)

# Secondary textbook topics stay available beside the relevant main contrast.
