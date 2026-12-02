"""Lektion 5 — Leben und Arbeiten: inline DATA for the B1 aggregators.

The two listening tracks are Kursbuch exercises with verified book
transcripts (``A_2_3`` and ``B_10``); the transcript selector keeps the
publisher's heading plus its zero-based occurrence in the transcript.
"""

DATA = {
    "number": 5,
    "audio": (
        (
            "A_2_3", "Aufgabe 2 und 3", 0,
            "این گفت‌وگو دربارهٔ چیست؟",
            ("شغل جدید لئون به‌عنوان Hundesitter", "قیمت بلیت قطار", "دستور پخت غذا"),
            "لئون قبلاً در کجا کار می‌کرد؟",
            ("im Büro", "in einem Büro", "Büro"),
        ),
        (
            "B_10", "Aufgabe 10", 0,
            "مادینا برای چه چیزی تماس گرفته است؟",
            ("کارآموزی و آموزش حرفه‌ای در یک مهدکودک", "خرید بلیت هواپیما", "سفارش غذا در رستوران"),
            "مادینا مدرک تحصیلی‌اش را در کجا گرفته است؟",
            ("an der Deutschen Schule in Kairo", "Deutsche Schule in Kairo", "in Kairo"),
        ),
    ),
    "lesson": (
        "خودم را در یک موقعیت کاری معرفی کنم، از تجربه و مهارت‌هایم بگویم، صفت‌ها را "
        "بدون آرتیکل درست صرف کنم و با «nicht nur … sondern auch» و «sowohl … als auch» "
        "دربارهٔ کار و زندگی حرف بزنم.",
        "Ein neuer Anfang",
        "Seit acht Jahren arbeitet Mina in einem Büro. Die Stelle ist sicher, aber sie langweilt sich. "
        "«Ich möchte nicht nur am Computer sitzen, sondern auch mit Menschen arbeiten», sagt sie. "
        "Deshalb macht sie ein Praktikum in einer Kita. Schon nach zwei Wochen merkt sie: "
        "Sie ist nicht nur geduldig, sondern auch sehr kreativ. Die Kinder mögen ihre ruhige, "
        "freundliche Art. In der Kita arbeitet sie sowohl mit Kindern als auch mit Eltern. "
        "Nach dem Praktikum beginnt sie eine Ausbildung als Erzieherin. "
        "«Es ist nicht immer leicht», sagt Mina. «Aber ich habe endlich das Gefühl, dass meine Arbeit Sinn hat.» "
        "In ihrer Freizeit kümmert sie sich um ihr kleines Hündchen Luna. "
        "Mit ihm geht sie jeden Morgen eine kleine Runde durch den Park. "
        "«Ein Hund braucht nicht nur Futter, sondern auch Zeit und Geduld», sagt sie und lacht. "
        "«Zum Glück habe ich beides.»",
        (
            "این متن دربارهٔ چیست؟",
            "مینا و تغییر شغلش از دفتر به مهدکودک",
            "سفر مینا به هامبورگ",
            "خرید یک خانه در حومهٔ شهر",
        ),
        ("مینا بعد از کارآموزی چه چیزی شروع می‌کند؟ به آلمانی بنویس.", "eine Ausbildung als Erzieherin", "Ausbildung als Erzieherin", "eine Ausbildung"),
        "Stellenanzeige: Erzieherin / Erzieher",
        "Kita Sonnenblume sucht Verstärkung\n"
        "Wir sind eine kleine, lebendige Kita in Augsburg und suchen ab September "
        "eine Erzieherin / einen Erzieher.\n"
        "Ihre Aufgaben:\n"
        "– Betreuung und Förderung von Kindern zwischen zwei und sechs Jahren\n"
        "– Planung von Spiel- und Sportangeboten\n"
        "– Zusammenarbeit mit Eltern und Kolleginnen\n"
        "Das bringen Sie mit:\n"
        "– abgeschlossene Ausbildung als Erzieherin / Erzieher\n"
        "– Geduld, Kreativität und Freude an der Arbeit mit Kindern\n"
        "– gute Kommunikation und Teamfähigkeit\n"
        "Wir bieten:\n"
        "– eine unbefristete Stelle mit 30–35 Stunden pro Woche\n"
        "– ein nettes Team und ein gutes Betriebsklima\n"
        "– regelmäßige Fortbildungen\n"
        "Bewerbung an: bewerbung@kita-sonnenblume.de\n"
        "Wir freuen uns auf Sie!",
        (
            "این آگهی چه شغلی را معرفی می‌کند؟",
            "مربی مهدکودک (Erzieherin / Erzieher)",
            "رانندهٔ اتوبوس",
            "برنامه‌نویس کامپیوتر",
        ),
        ("چند ساعت در هفته کار است؟ به آلمانی بنویس.", "30–35 Stunden", "30 bis 35 Stunden", "30-35 Stunden"),
        "در یک تماس تلفنی برای یک دورهٔ کارآموزی در مهدکودک درخواست بده. "
        "بگو چه کاری می‌خواهی بکنی، چه تجربه‌ای داری و چه ویژگی‌هایی داری. "
        "از «Ich wollte fragen, ob …»، «sowohl … als auch» و «nicht nur … sondern auch» استفاده کن.",
        ("Was möchten Sie bei uns machen?", "Welche Erfahrung haben Sie?", "Wann könnten Sie anfangen?"),
    ),
    "translation": (
        "هشت سال است مینا در یک دفتر کار می‌کند. شغلش امن است، ولی حوصله‌اش سر می‌رود. "
        "می‌گوید: «نمی‌خواهم فقط پشت کامپیوتر بنشینم، بلکه می‌خواهم با مردم هم کار کنم.» "
        "برای همین در یک مهدکودک کارآموزی می‌کند. همین بعد از دو هفته متوجه می‌شود که "
        "نه تنها صبور، بلکه بسیار خلاق هم هست. بچه‌ها از رفتار آرام و مهربانش خوششان می‌آید. "
        "او در مهدکودک هم با بچه‌ها و هم با والدین کار می‌کند. بعد از کارآموزی، دورهٔ آموزش مربی مهدکودک را شروع می‌کند. "
        "مینا می‌گوید: «همیشه آسان نیست، ولی بالاخره حس می‌کنم کارم معنی دارد.» "
        "در وقت آزادش از سگ کوچکش لونا مراقبت می‌کند. هر صبح با او یک دور کوچک در پارک می‌زند. "
        "می‌گوید و می‌خندد: «سگ نه تنها غذا، بلکه وقت و صبر هم لازم دارد. خوشبختانه هر دو را دارم.»",
        "آگهی استخدام: مربی مهدکودک. مهدکودک سوننبلومه به دنبال نیروی کمکی است. "
        "ما یک مهدکودک کوچک و سرزنده در آوگسبورگ هستیم و از سپتامبر یک مربی (زن/مرد) می‌خواهیم. "
        "وظایف شما: مراقبت و پرورش کودکان دو تا شش سال، برنامه‌ریزی فعالیت‌های بازی و ورزش، همکاری با والدین و همکاران. "
        "شرایط شما: دورهٔ کامل آموزش مربی مهدکودک، صبر، خلاقیت و علاقه به کار با کودکان، ارتباط خوب و توان کار تیمی. "
        "ما ارائه می‌دهیم: یک شغل دائمی با ۳۰ تا ۳۵ ساعت در هفته، تیم مهربان و جو کاری خوب، دوره‌های آموزشی منظم. "
        "درخواست به: bewerbung@kita-sonnenblume.de. منتظر شما هستیم!",
    ),
    "spoken_models": (
        "Ich arbeite seit drei Jahren als Erzieherin in einer kleinen Kita. Am Morgen begrüße ich die Kinder, "
        "wir frühstücken zusammen und gehen danach in den Garten. Besonders wichtig ist mir, dass die Kinder "
        "nicht nur spielen, sondern auch etwas lernen. Ich arbeite sowohl mit Kindern als auch mit Eltern, "
        "und jeden Donnerstag haben wir Teambesprechung. Die Arbeit ist manchmal anstrengend, aber ich bin gern hier.",
        "Guten Tag, mein Name ist Mina Ahmadi. Ich wollte fragen, ob es möglich wäre, bei Ihnen ein Praktikum "
        "zu machen. Ich interessiere mich sowohl für die Arbeit mit Kindern als auch für die Planung von Angeboten. "
        "Ich habe bereits ein kleines Hündchen zu Hause und viel Geduld. Könnten wir einen Termin vereinbaren?",
    ),
    "sounds": (
        "پایانهٔ -chen",
        "نمونه‌ها را بلند بخوان؛ «ch» در -chen نرم است مثل «ich» و نه مثل «k». تکیه روی بخش پیش از پسوند می‌ماند.",
        ("das Mädchen", "das Hündchen", "das Häuschen", "das Brötchen", "das Kätzchen"),
    ),
    "grammar_refs": (None, None, None, None),
    "workbook": (
        (74, "Adjektivendungen nach Nullartikel", "تمرین B5: جدول صفت‌های بدون آرتیکل را در Nominativ، Akkusativ و Dativ کامل کن و پایانه‌ها را با آرتیکل معین مقایسه کن."),
        (79, "nicht nur … sondern auch", "تمرین C7 و C8: جمله‌ها را با nicht nur … sondern auch کامل کن و به پرسش‌ها با همین الگو پاسخ بده."),
        (82, "sowohl … als auch", "تمرین D7 و D9: جمله‌های ناقص را با sowohl … als auch کامل کن و جمله‌های nicht nur … sondern auch را بازنویسی کن."),
        (71, "Nomen mit -chen", "تمرین A4b و A5a: اسم پایهٔ واژه‌های -chen را پیدا کن و دیالوگ‌ها را با شکل کوچک‌شدهٔ اسم‌ها کامل کن."),
    ),
    "scene": (
        "در مهدکودک و دفتر کار",
        """
die Bewerbung,Bewerbung|Ich schicke meine Bewerbung per E-Mail.|من درخواست کارم را با ایمیل می‌فرستم.
der Lebenslauf,Lebenslauf|Für die Stelle brauche ich einen Lebenslauf.|برای این شغل به رزومه نیاز دارم.
das Anschreiben,Anschreiben|Im Anschreiben erkläre ich, warum ich die Stelle möchte.|در نامهٔ همراه توضیح می‌دهم چرا این شغل را می‌خواهم.
das Praktikum,Praktikum|Ich mache ein Praktikum in einer Kita.|من در یک مهدکودک کارآموزی می‌کنم.
die Ausbildung,Ausbildung|Nach dem Praktikum beginnt sie eine Ausbildung.|بعد از کارآموزی او دورهٔ آموزش حرفه‌ای را شروع می‌کند.
die Stelle,Stelle|Die Stelle ist unbefristet.|این شغل دائمی است.
der Betrieb,Betrieb|Der Betrieb hat hundert Mitarbeiter.|شرکت صد کارمند دارد.
die Kita,Kita|Die Kita betreut Kinder von zwei bis sechs Jahren.|مهدکودک از کودکان دو تا شش سال مراقبت می‌کند.
die Erzieherin,Erzieherin|Die Erzieherin plant die Angebote für die Kinder.|مربی مهدکودک فعالیت‌های کودکان را برنامه‌ریزی می‌کند.
der Erzieher,Erzieher|Der Erzieher arbeitet sowohl mit Kindern als auch mit Eltern.|مربی هم با کودکان و هم با والدین کار می‌کند.
die Betreuung,Betreuung|Die Betreuung der Kinder ist ihre Hauptaufgabe.|مراقبت از کودکان وظیفهٔ اصلی اوست.
das Betriebsklima,Betriebsklima|Ein gutes Betriebsklima ist wichtig.|جو کاری خوب مهم است.
die Fortbildung,Fortbildung|Sie nimmt regelmäßig an Fortbildungen teil.|او به‌طور منظم در دوره‌های آموزشی شرکت می‌کند.
der Kollege,Kollege|Mein Kollege hilft mir beim Einstieg.|همکارم در شروع کار به من کمک می‌کند.
das Gehalt,Gehalt|Das Gehalt ist fair.|حقوق منصفانه است.
die Erfahrung,Erfahrung|Sie hat viel Erfahrung mit Kindern.|او تجربهٔ زیادی با کودکان دارد.
""",
    ),
    "recap": (
        "Mina arbeitet seit acht Jahren im Büro, ist aber nicht mehr zufrieden. "
        "Sie macht ein Praktikum in einer Kita und beginnt danach eine Ausbildung als Erzieherin. "
        "In ihrer Freizeit kümmert sie sich um ihr Hündchen Luna. "
        "Die Kita sucht Erzieherinnen und Erzieher für 30–35 Stunden pro Woche.",
        (
            ("مینا چرا شغل دفتری را ترک می‌کند؟", "چون می‌خواهد با مردم کار کند / از کار دفتری خسته شده", "در متن آمده: Ich möchte nicht nur am Computer sitzen, sondern auch mit Menschen arbeiten."),
            ("آگهی چند ساعت کار در هفته دارد؟", "۳۰ تا ۳۵ ساعت", "در آگهی آمده: 30–35 Stunden pro Woche؛ ۳۰–۳۵ ساعت در هفته."),
        ),
    ),
    "more_examples": """
das Vorstellungsgespräch,Vorstellungsgespräch|Im Vorstellungsgespräch erzählt sie von ihrer Erfahrung.|او در مصاحبهٔ کاری از تجربه‌اش می‌گوید.
die Qualifikation,Qualifikation|Für diese Stelle ist eine gute Qualifikation nötig.|برای این شغل صلاحیت خوب لازم است.
die Kenntnisse,Kenntnisse|Sie hat gute Kenntnisse im Bereich Kommunikation.|او دانش خوبی در حوزهٔ ارتباط دارد.
das Netzwerk,Netzwerk|Ein gutes Netzwerk hilft bei der Jobsuche.|شبکهٔ ارتباطی خوب در پیدا کردن کار کمک می‌کند.
die Vorschrift,Vorschrift|Bitte beachten Sie die Vorschriften im Betrieb.|لطفاً مقررات شرکت را رعایت کنید.
das Hündchen,Hündchen|Das Hündchen wartet jeden Morgen im Flur.|سگ کوچک هر صبح در راهرو منتظر است.
""",
}
