"""Grammar-hub topics for Starten wir B1, Lektion 8 — Chancen und Gefahren (KB S.93–104)."""

from .b1_topic_spec import REFERENCE_TABLES as _SHARED_TABLES
from .b1_topic_spec import topic

DRILLS = {
    "b1-l08-sondern": """
Die Party ist nicht langweilig, _ spannend.|sondern/aber/deshalb/trotzdem|مهمانی خسته‌کننده نیست، بلکه هیجان‌انگیز است.|پس از نفی، جایگزین درست با sondern می‌آید؛ aber برای تضاد دو خبر مثبت است.
Du brauchst kein Kabel, _ nur einen Akku.|sondern/aber/und/oder|تو کابل لازم نداری، بلکه فقط یک باتری لازم داری.|پس از kein نفی، بخش جایگزین با sondern می‌آید.
Die Kopfhörer sind nicht kaputt, sondern nur zu _.|laut/laute/lauter/lauten|هدفون‌ها خراب نیستند، بلکه فقط زیادی بلند هستند.|صفت پس از zu بدون پایانه می‌آید: zu laut.
Als Pfand akzeptieren wir _ Studentenausweise, sondern nur den Personalausweis.|keine/kein/keinen/keiner|به‌عنوان ودیعه ما کارت دانشجویی قبول نمی‌کنیم، بلکه فقط کارت شناسایی می‌پذیریم.|Studentenausweise جمع است و در Akkusativ keine می‌گیرد.
""",
    "b1-l08-passiv-perfekt-seitdem": """
Das Museum _ 1903 gebaut worden.|ist/hat/wurde/werden|موزه در ۱۹۰۳ ساخته شده است.|Passiv Perfekt با sein + Partizip II + worden ساخته می‌شود.
Die Drohne ist gegen einen Baum _.|geflogen/fliegen/gefliegt/flog|پهپاد به یک درخت برخورد کرده است.|Partizip II فعل fliegen برابر geflogen است.
Seitdem es dieses Gesetz _, bekommen Drohnenfahrer einen Strafzettel.|gibt/geben/gab/gegeben|از زمانی که این قانون وجود دارد، خلبانان پهپاد برگهٔ جریمه می‌گیرند.|در جملهٔ وابستهٔ seitdem فعل صرف‌شده در پایان می‌آید: gibt.
Die neuen Regeln sind für alle _ worden.|gemacht/machen/machte/machst|قانون‌های تازه برای همه وضع شده‌اند.|Partizip II فعل machen برابر gemacht است.
""",
    "b1-l08-zwar-aber-als-ob": """
Ich bin zwar müde, _ ich lerne weiter.|aber/sondern/denn/als|من هرچند خسته‌ام، اما ادامه می‌دهم.|الگوی zwar … aber دو جملهٔ اصلی می‌سازد و aber جملهٔ دوم را آغاز می‌کند.
Sie ist zwar erst seit einem Jahr hier, aber sie spricht schon sehr _ Deutsch.|gut/gute/guter/gutes|او هرچند فقط یک سال است اینجاست، اما آلمانی‌اش خیلی خوب است.|صفت در نقش قید بدون پایانه می‌آید: sehr gut.
Die Leute tun so, als ob Drohnen unser Leben besser machen _.|würden/werden/wurden/wird|مردم طوری رفتار می‌کنند که انگار پهپادها زندگی ما را بهتر می‌کنند.|در جملهٔ als ob فعل در Konjunktiv II و در پایان جمله می‌آید.
Manchmal habe ich den Eindruck, als ob sein Roman schon Wirklichkeit _.|wäre/ist/war/sein|گاهی این حس را دارم که انگار رمان او همین حالا واقعیت شده است.|فعل sein در Konjunktiv II برابر wäre است.
""",
    "b1-l08-verben-praepositionen-gegen-um": """
Er kümmert sich _ die Kunden.|um/für/auf/über|او به مشتری‌ها رسیدگی می‌کند.|فعل sich kümmern حرف اضافهٔ um می‌گیرد.
Worüber berichtet der Reporter? – _ die neue Chefin.|Über/Für/Auf/Mit|خبرنگار دربارهٔ چه چیزی گزارش می‌دهد؟ – دربارهٔ رئیس جدید.|فعل berichten با über + Akkusativ می‌آید.
Ich freue mich auf die Party. – Ich freue mich _.|darauf/dafür/daran/damit|من منتظر مهمانی هستم. – من منتظر آن هستم.|برای اشاره به چیز، da(r) + حرف اضافه می‌آید: darauf.
Wir fahren _ den See herum.|um/gegen/über/auf|ما دور دریاچه می‌چرخیم.|ساختار um + Akkusativ + herum حرکت دورانی را نشان می‌دهد.
""",
}

REFERENCE_TABLES = {
    "b1-l08-sondern": {
        "headers": ["جملهٔ نفی‌شده", "sondern", "جایگزین درست"],
        "rows": [
            ["Die Party findet nicht drinnen statt,", "sondern", "draußen."],
            ["Die Musik kommt nicht aus dem Lautsprecher,", "sondern", "aus den Kopfhörern."],
            ["Wir akzeptieren keine Studentenausweise,", "sondern", "nur den Personalausweis."],
            ["Ich mag keine Discos,", "sondern", "Partys unter freiem Himmel."],
            ["Die Party ist nicht langweilig,", "sondern", "spannend."],
        ],
        "note_fa": "پیش از sondern همیشه یک نفی (nicht/kein) هست؛ جملهٔ دوم مثبت است و فعلش جایگاه دوم دارد.",
    },
    "b1-l08-passiv-perfekt-seitdem": {
        "headers": ["جملهٔ فعال", "Passiv Perfekt", "یادداشت"],
        "rows": [
            ["Die Drohne hat eine Haustür beschädigt.", "Eine Haustür ist von der Drohne beschädigt worden.", "مفعول جملهٔ فعال فاعل می‌شود."],
            ["Die Polizei hat den Besitzer gefunden.", "Der Besitzer ist von der Polizei gefunden worden.", "انجام‌دهنده با von + Dativ می‌آید."],
            ["Die Firma hat Pakete geliefert.", "Pakete sind geliefert worden.", "انجام‌دهنده حذف شده است."],
            ["Seitdem die Drohnen liefern, ...", "sind viele Haustüren beschädigt worden.", "seitdem جملهٔ وابسته می‌سازد و فعل به پایان می‌رود."],
        ],
        "note_fa": "در Passiv Perfekt همیشه worden می‌آید، نه geworden؛ فعل کمکی sein با فاعل هماهنگ می‌شود.",
    },
    "b1-l08-zwar-aber-als-ob": {
        "headers": ["جملهٔ اول با zwar", "جملهٔ دوم با aber", "معنی"],
        "rows": [
            ["Die Technik ist zwar praktisch,", "aber sie hat auch Gefahren.", "مزیت در برابر خطر"],
            ["Das klingt zwar praktisch,", "aber in der Realität sieht es anders aus.", "ظاهر در برابر واقعیت"],
            ["Ich bin zwar müde,", "aber ich lerne weiter.", "مانع در برابر ادامه دادن"],
            ["Drohnen können zwar Menschen retten,", "aber sie können auch gefährlich sein.", "دو جنبهٔ متضاد"],
        ],
        "note_fa": "zwar و aber هر دو جملهٔ اصلی می‌سازند؛ در جملهٔ als ob اما فعل به پایان می‌رود و Konjunktiv II می‌گیرد.",
    },
    "b1-l08-verben-praepositionen-gegen-um": {
        "headers": ["فعل", "حرف اضافه", "پرسش / نمونه"],
        "rows": [
            ["sich interessieren", "für + Akk.", "Wofür interessierst du dich? – Für Politik."],
            ["sich freuen", "auf + Akk.", "Worauf freust du dich? – Auf die Party."],
            ["achten", "auf + Akk.", "Worauf achtest du? – Auf die Qualität."],
            ["berichten", "über + Akk.", "Worüber berichtet er? – Über Drohnen."],
            ["sich kümmern", "um + Akk.", "Worum kümmert sie sich? – Um die Kunden."],
            ["gegen / um ... herum", "gegen + Akk. / um + Akk. + herum", "gegen einen Baum / um das Haus herum"],
        ],
        "note_fa": "برای شخص wen/wem و برای چیز wo(r) + حرف اضافه می‌آید؛ پاسخ کوتاه دربارهٔ چیز با da(r) + حرف اضافه است.",
    },
}

TOPICS = {
    8: (
        topic(
            "b1-l08-sondern",
            "نه این، بلکه آن — sondern",
            "در دعوت‌نامهٔ مهمانی در پارک، چند چیز رد و بعد جایگزین می‌شوند: مهمانی نه در داخل، بلکه در فضای باز؛ موسیقی نه از بلندگو، بلکه از هدفون. همهٔ این جمله‌ها با sondern ساخته شده‌اند.",
            "sondern وقتی می‌آید که جملهٔ اول چیزی را نفی کند و جملهٔ دوم جایگزین درست را بگوید؛ الگوی اصلی nicht/kein … sondern … است و پس از sondern دیگر nicht یا kein نمی‌آید.\n"
            "nicht فعل، صفت یا قید را نفی می‌کند: Die Musik kommt nicht aus dem Lautsprecher, sondern aus den Kopfhörern. ولی kein پیش از اسم نفی‌شده و هماهنگ با جنس و حالت می‌آید: keine Studentenausweise, sondern nur den Personalausweis.\n"
            "sondern را با aber اشتباه نگیر: اگر پیش از جمله هیچ نفی‌ای نیست و فقط دو خبر مثبت متضاد را کنار هم می‌گذاری، aber درست است: Die Party ist klein, aber sehr schön.\n"
            "ویرگول پیش از sondern می‌آید و فعل جملهٔ دوم جایگاه دوم خود را نگه می‌دارد: Die Party findet nicht drinnen, sondern draußen statt. / Ich mag keine Discos, sondern Partys unter freiem Himmel.",
            """
Die Party findet nicht drinnen, _ draußen statt.|sondern/aber/und/als|مهمانی نه در داخل، بلکه در فضای باز برگزار می‌شود.|پیش از جمله نفی وجود دارد و جایگزین درست می‌آید: sondern.
Wir akzeptieren keine Studentenausweise, _ nur den Personalausweis.|sondern/aber/oder/denn|ما کارت دانشجویی قبول نمی‌کنیم، بلکه فقط کارت شناسایی می‌پذیریم.|نفی با keine و جایگزین با sondern می‌آید.
Ich mag keine Discos, _ Partys unter freiem Himmel.|sondern/aber/denn/weil|من دیسکو دوست ندارم، بلکه مهمانی در فضای باز را دوست دارم.|الگوی keine … sondern … نفی اسم را با جایگزین عوض می‌کند.
Das ist nicht nur ein Spielzeug, sondern ein _ Gerät.|nützliches/nützliche/nützlichen/nützlicher|این فقط یک اسباب‌بازی نیست، بلکه یک دستگاه مفید است.|Gerät خنثی است و در Nominativ پس از ein پایانهٔ -es می‌گیرد: ein nützliches Gerät.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(8, 1),
        ),
        topic(
            "b1-l08-passiv-perfekt-seitdem",
            "Passiv Perfekt و seit(dem) — چه شده و از کی؟",
            "در گزارش رادیویی دربارهٔ پهپادها می‌شنویم چه اتفاقی افتاده است: بسته‌ها فرستاده شده‌اند، یک درِ خانه آسیب دیده و یک پهپاد در اتوبان با خودرو برخورد کرده است. راوی می‌گوید این وضع از چه زمانی ادامه دارد.",
            "Passiv Perfekt نتیجهٔ یک اقدام در گذشته را نشان می‌دهد و با sein (حال) + Partizip II + worden ساخته می‌شود: Eine Haustür ist beschädigt worden. فعل کمکی با فاعل هماهنگ می‌شود: Die Pakete sind geliefert worden.\n"
            "انجام‌دهنده با von + Dativ می‌آید و اگر مهم نباشد حذف می‌شود: Der Besitzer ist von der Polizei gefunden worden. / Das Museum ist 1903 gebaut worden.\n"
            "seitdem «از زمانی که» است و جملهٔ وابسته می‌سازد؛ فعل صرف‌شده به پایان می‌رود: Seitdem Drohnen Pakete liefern, testen immer mehr Firmen diesen Transport. اگر جملهٔ وابسته اول بیاید، جملهٔ اصلی بعد از ویرگول با فعل شروع می‌شود.\n"
            "worden شکل ویژهٔ Passiv از geworden است؛ در جملهٔ «Er ist Pilot geworden» تغییر وضعیت را می‌گوید، ولی در Passiv Perfekt همیشه worden می‌آید. این دو ساختار اغلب با هم می‌آیند: Seitdem das Gesetz gilt, sind Drohnenpiloten kontrolliert worden.",
            """
Eine Haustür _ bei der Zustellung beschädigt worden.|ist/hat/sind/wird|یک درِ خانه هنگام تحویل آسیب دیده است.|Passiv Perfekt با sein ساخته می‌شود: ist … worden.
Die Pakete sind per Drohne _ worden.|geliefert/liefern/lieferte/gebracht|بسته‌ها با پهپاد تحویل داده شده‌اند.|Partizip II فعل liefern برابر geliefert است.
Der Besitzer ist von der Polizei _ worden.|gefunden/finden/gefundet/gefand|مالک به‌سرعت توسط پلیس پیدا شد.|Partizip II فعل finden برابر gefunden است.
Seitdem die Drohnen Pakete _, testen immer mehr Firmen den Transport.|liefern/liefert/lieferten/geliefert|از زمانی که پهپادها بسته‌ها را تحویل می‌دهند، شرکت‌های بیشتری این روش را آزمایش می‌کنند.|در جملهٔ وابستهٔ seitdem فعل صرف‌شده در پایان می‌آید: liefern.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(8, 2),
        ),
        topic(
            "b1-l08-zwar-aber-als-ob",
            "zwar … aber و als ob — تضاد و انگار",
            "در گفت‌وگو دربارهٔ پهپادها مردم دو جنبه را کنار هم می‌گذارند: «ممکن است مفید باشد، اما…». بعضی هم احساس می‌کنند چیزی فقط شبیه واقعیت است: «انگار رمان اورول همین حالا واقعیت شده است».",
            "zwar … aber دو جنبهٔ مثبت و منفی را در دو جملهٔ اصلی به هم وصل می‌کند: zwar در جملهٔ اول و aber در آغاز جملهٔ دوم می‌آید و در هر دو جمله فعل جایگاه دوم دارد: Die Technik ist zwar praktisch, aber sie hat auch Gefahren.\n"
            "zwar اغلب بلافاصله پس از فعل صرف‌شده می‌آید، ولی می‌تواند جمله را هم آغاز کند: Zwar ist die Technik praktisch, aber sie hat auch Gefahren. بعد از aber فاعل پیش از فعل نمی‌آید؛ فعل بلافاصله پس از aber است.\n"
            "als ob یک مقایسهٔ غیرواقعی می‌سازد: جملهٔ وابسته با als ob شروع می‌شود، فعل به پایان می‌رود و در Konjunktiv II می‌آید: Er tut so, als ob er alles wüsste. شکل‌های پرکاربرد: wäre، hätte، würde + مصدر، könnte، müsste.\n"
            "als برای مقایسهٔ واقعی است: Sie spricht besser Deutsch als ich. als ob برای ظاهر غیرواقعی است: Es sieht so aus, als ob es gleich regnen würde. اگر بعد از als یک جملهٔ کامل با فعل در پایان بیاید، als به‌تنهایی هم همان معنای غیرواقعی را می‌دهد: Er tut so, als wäre er der Chef.",
            """
Die Technik ist _ praktisch, aber sie hat auch Gefahren.|zwar/sondern/trotzdem/denn|فناوری هرچند کاربردی است، اما خطرهایی هم دارد.|الگوی zwar … aber دو جنبهٔ متضاد را به هم وصل می‌کند.
Das klingt zwar praktisch, _ in der Realität sieht es anders aus.|aber/sondern/und/als|این هرچند کاربردی به نظر می‌رسد، اما در واقعیت متفاوت است.|جملهٔ دوم پس از zwar با aber آغاز می‌شود و فعل جایگاه دوم دارد.
Er tut so, als ob er der Chef _.|wäre/ist/war/wird|او طوری رفتار می‌کند که انگار رئیس است.|در جملهٔ als ob فعل در Konjunktiv II و در پایان می‌آید: wäre.
Es sieht so aus, als ob es gleich regnen _.|würde/wird/werden/wurde|طوری به نظر می‌رسد که انگار همین حالا باران می‌بارد.|مقایسهٔ غیرواقعی با als ob به Konjunktiv II نیاز دارد: regnen würde.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(8, 3),
        ),
        topic(
            "b1-l08-verben-praepositionen-gegen-um",
            "فعل + حرف اضافه و مسیر — worauf? wogegen?",
            "خبرنگار رادیو از مردم دربارهٔ پهپادها می‌پرسد: «Wofür interessieren Sie sich?» و مردم با «dafür» یا «für ihn» جواب می‌دهند. همزمان مسیر پرواز را توصیف می‌کنیم: gegen den Baum، um das Haus herum.",
            "بعضی فعل‌ها حرف اضافهٔ ثابت دارند و باید همراه آن حفظ شوند: sich interessieren für، sich freuen auf، achten auf، diskutieren mit، berichten über، erzählen von، sich beschweren über، kämpfen für، sich informieren über، sich kümmern um.\n"
            "برای پرسیدن دربارهٔ شخص از حرف اضافه + wen (Akkusativ) یا wem (Dativ) استفاده می‌کنیم: Auf wen freust du dich? – Auf meinen Bruder. / Mit wem diskutierst du? – Mit meinen Kollegen. پاسخ کوتاه می‌تواند ضمیر شخصی باشد: für ihn، mit ihnen.\n"
            "برای پرسیدن دربارهٔ چیز wo(r) + حرف اضافه می‌سازیم: Worauf freust du dich? – Auf die Party. / Worüber berichtet die Zeitung? – Über die neue Chefin. پاسخ کوتاه دربارهٔ چیز با da(r) + حرف اضافه می‌آید: darauf، darüber، davon، dafür، damit، darum.\n"
            "برای مسیر، gegen + Akkusativ برخورد یا حرکت به سمت چیزی را نشان می‌دهد: Die Drohne ist gegen einen Baum geflogen. و um + Akkusativ + herum یعنی دور چیزی: Die Drohne fliegt um das Haus herum. / Wir fahren um den See herum.",
            """
Ich interessiere mich _ Umweltpolitik.|für/auf/über/mit|من به سیاست محیط زیست علاقه دارم.|فعل sich interessieren حرف اضافهٔ für می‌گیرد.
Worauf freust du dich? – _ die Party.|Auf/An/Für/Über|منتظر چه چیزی هستی؟ – منتظر مهمانی.|پاسخ به worauf با auf + Akkusativ می‌آید.
Die Drohne ist gegen einen Baum _.|geflogen/fliegen/flog/gefliegt|پهپاد به یک درخت برخورد کرده است.|gegen + Akkusativ برخورد را نشان می‌دهد و Partizip II geflogen است.
Die Drohne fliegt _ das Haus herum.|um/gegen/über/durch|پهپاد دور خانه می‌چرخد.|ساختار um + Akkusativ + herum حرکت دورانی را می‌سازد.
            """,
            drills=DRILLS,
            tables=REFERENCE_TABLES,
            supplement=(8, 4),
        ),
    ),
}

# b1_topic_spec may be imported after this module, so its bottom merge would see
# no tables. Publish them to the shared map explicitly.
_SHARED_TABLES.update(REFERENCE_TABLES)
