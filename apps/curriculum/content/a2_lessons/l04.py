"""Lektion 4 — Die Ferienwohnung: inline DATA for the A2 aggregators."""

from ..a2_deep.l04 import WORKBOOK as DEEP_WORKBOOK

DATA = {
    "number": 4,
    "audio": (
        ("1", "Aufgabe 1 · Haustausch", 0,
         "کارلا و برند دربارهٔ چه راهی برای تعطیلات حرف می‌زنند؟",
         ("تبادل خانه با یک خانواده در کانادا", "خرید بلیت هواپیما", "اجارهٔ ماشین در برلین"),
         "برند اول چه واکنشی به پیشنهاد تبادل خانه نشان می‌دهد؟",
         ("verrückt", "Das ist verrückt", "verrückt!")),
        ("3_6", "Aufgabe 3 und 6 · Küche kunterbunt", 0,
         "یاکوب و اولیویا در آشپزخانه چه چیزی می‌بینند؟",
         ("وسایلی که جای عجیبی گذاشته شده‌اند", "آشپزخانهٔ خالی و تمیز", "غذای آماده روی میز"),
         "قاشق و چنگال کجا آویزان هستند؟",
         ("über dem Tisch", "über dem Tisch.", "Tisch")),
    ),
    "workbook_tracks": {(4, 2): ("9", "Track 18 · D9 Diktat", "18-d9.mp3")},
    "lesson": (
        "برای تعطیلات یک خانه پیدا کنم، امکانات و اجاره‌اش را بفهمم، موقعیتش را بگویم و وسایل را سر جایشان بگذارم.",
        "Die Ferienwohnung",
        "Nila sucht für die Ferien eine Wohnung in Berlin. Sie liest eine Anzeige: Die Wohnung ist ab ersten "
        "August frei und liegt im Süden von Berlin. Es gibt zwei Zimmer, eine Küche und ein Bad, aber keinen "
        "Aufzug. Die Miete ist hoch, deshalb ruft sie den Vermieter an. Am Abend spricht sie mit Leo über die "
        "Wohnung und überlegt, was sie wohin stellt.",
        ("نیلا دنبال چه چیزی است؟", "یک خانهٔ تعطیلات در برلین", "یک شغل جدید", "یک بلیت قطار"),
        ("خانه از چه زمانی خالی است؟ به آلمانی بنویس.", "ab ersten August", "ersten August", "ab 1. August"),
        "Wohnungsanzeige",
        "Ferienwohnung in Berlin-Steglitz\n2 Zimmer, Küche, Bad, Balkon · 70 m²\nMiete: 980 Euro pro Woche\n"
        "Ab ersten August frei\nU-Bahn-Station direkt vor dem Haus\n"
        "Bäckerei, Gemüsehändler und Supermarkt in der Nähe\nKein Aufzug · Garage vorhanden\n"
        "Kontakt: 0176 240 58 30",
        ("این آگهی چه چیزی را معرفی می‌کند؟", "یک خانهٔ اجاره‌ای", "یک هتل", "یک رستوران"),
        ("اجارهٔ هفتگی چند یورو است؟", "980", "980 Euro", "neunhundertachtzig"),
        "Ich miete eine Ferienwohnung im Süden von Berlin. Es gibt zwei Zimmer und einen Balkon, aber keinen Aufzug.",
        ("Guten Tag. Ich habe Ihre Anzeige gelesen.", "Ab wann ist die Wohnung denn frei?", "Wie hoch ist die Miete?"),
    ),
    "translation": (
        "نیلا برای تعطیلات دنبال یک خانه در برلین می‌گردد. آگهی‌ای می‌خواند: خانه از اول اوت خالی است و در جنوب برلین قرار دارد. دو اتاق، آشپزخانه و حمام دارد، ولی آسانسور ندارد. اجاره بالاست، برای همین به صاحب‌خانه زنگ می‌زند. شب با لئو دربارهٔ خانه حرف می‌زند و فکر می‌کند چه چیزی را کجا بگذارد.",
        "خانهٔ تعطیلات در برلین-اشتگلیتس. دو اتاق، آشپزخانه، حمام، بالکن · ۷۰ متر مربع. اجاره: هفته‌ای ۹۸۰ یورو. خالی از اول اوت. ایستگاه مترو درست جلوی خانه. نانوایی، سبزی‌فروش و سوپرمارکت نزدیک. آسانسور ندارد · گاراژ دارد. تماس: 0176 240 58 30.",
    ),
    "spoken_models": (
        "Ich miete eine Ferienwohnung in Berlin. Sie liegt im Süden, hat zwei Zimmer und einen Balkon. Es gibt keinen Aufzug.",
        "Ich stelle die Flasche in den Kühlschrank und lege den Schlüssel auf den Schrank.",
    ),
    "sounds": (
        "تکیهٔ واژه در اسم‌های خانه",
        "این واژه‌ها را بلند بخوان و بخش پرتکیه را واضح‌تر بگو.",
        ("Anzeige", "Gemüsehändler", "Quadratmeter", "Spülmaschine"),
    ),
    "grammar_refs": (6, 9, 10, 11),
    "workbook": tuple(DEEP_WORKBOOK),
    "scene": (
        "خانهٔ تعطیلات در برلین",
        """
Haustausch,Haustausch|Beim Haustausch tauschen wir unsere Wohnung.|در تبادل خانه ما خانه‌هایمان را عوض می‌کنیم.
Anzeige,frei|Ich habe die Anzeige gelesen: Die Wohnung ist ab ersten August frei.|آگهی را خواندم: خانه از اول اوت خالی است.
Wie hoch ist die Miete?,Miete|Wie hoch ist die Miete für die Wohnung?|اجاره‌بهای این خانه چقدر است؟
Quadratmeter,Stock|Die Wohnung hat 70 Quadratmeter und liegt im ersten Stock.|خانه ۷۰ متر مربع دارد و در طبقهٔ اول است.
Stadtplan,direkt|Der Stadtplan liegt auf dem Küchentisch, und die U-Bahn ist direkt vor dem Haus.|نقشهٔ شهر روی میز آشپزخانه است و مترو درست جلوی خانه.
Bäckerei,Gemüsehändler|In der Nähe gibt es eine Bäckerei und einen Gemüsehändler.|نزدیک نانوایی و سبزی‌فروش هست.
Schlafsofa,Doppelbett|Im Wohnzimmer steht ein Schlafsofa, im Schlafzimmer ein Doppelbett.|در پذیرایی مبل تخت‌خواب‌شو و در اتاق خواب تخت دونفره است.
Teppich,Pflanze|Der Teppich liegt unter dem Tisch, die Pflanze steht neben der Tür.|فرش زیر میز است و گیاه کنار در.
Küchenschrank,Teller|Die Teller stehen im Küchenschrank.|بشقاب‌ها در کمد آشپزخانه هستند.
stellen,legen|Ich stelle die Flasche auf den Tisch und lege das Brot auf den Tisch.|بطری را روی میز می‌گذارم و نان را روی میز می‌گذارم.
hängen,über|Das Bild hängt über dem Sofa.|تابلو بالای مبل آویزان است.
Wohnungsschlüssel,Nachbarin|Den Wohnungsschlüssel bekomme ich von der Nachbarin.|کلید خانه را از همسایه می‌گیرم.
""",
    ),
    "recap": (
        "Nila mietet eine Ferienwohnung im Süden von Berlin. Es gibt zwei Zimmer, eine Küche und einen Balkon, "
        "aber keinen Aufzug. Die U-Bahn-Station ist direkt vor dem Haus. Am Abend stellt sie die Flasche in den "
        "Kühlschrank und legt den Stadtplan auf den Küchentisch.",
        (
            ("آسانسور دارد یا نه؟", "آسانسور ندارد/بالکن دارد/گاراژ ندارد/آسانسور دارد", "در متن آمده: aber keinen Aufzug."),
            ("بطری را کجا می‌گذارد؟", "در یخچال/روی میز/زیر تخت/بالای کمد", "جملهٔ «stellt ... in den Kühlschrank» جواب را می‌دهد."),
        ),
    ),
    "more_examples": """
vermieten,Kosten|Sie vermietet ihre Wohnung im Sommer; die Kosten sind im Preis enthalten.|او خانه‌اش را تابستان اجاره می‌دهد؛ هزینه‌ها در قیمت لحاظ شده‌اند.
Aufzug,Tür|Der Aufzug ist kaputt, und die Tür ist offen.|آسانسور خراب است و در باز است.
Geschirr,Spülmaschine|Das Geschirr steht im Küchenschrank; die Spülmaschine läuft schon.|ظروف در کمد آشپزخانه هستند؛ ماشین ظرفشویی از قبل روشن است.
verstecken,unter|Die Kinder verstecken den Schlüssel unter dem Sofa.|بچه‌ها کلید را زیر مبل پنهان می‌کنند.
""",
}
