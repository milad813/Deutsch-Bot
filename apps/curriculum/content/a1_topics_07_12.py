from .a1_topic_spec import topic


TOPICS = {
    7: (
        topic("calendar-date", "تاریخ با am و عدد ترتیبی", "مینا نوبت سفارت، تولد دوستش و تاریخ آغاز کلاس را در تقویم می‌نویسد.",
              "برای پاسخ به Wann? با یک تاریخ، از am + عدد ترتیبی + ماه استفاده کن. am سوم ماه را به شکل am dritten نشان می‌دهد، چون am کوتاه‌شدهٔ an dem است و عدد ترتیبی پایان -en می‌گیرد.\nمعمولاً تا ۱۹ شکل -ten و از ۲۰ شکل -sten می‌آید. اولین، سومین، هفتمین و هشتمین را جدا حفظ کن: ersten، dritten، siebten، achten. im Mai فقط ماه را می‌گوید.\nدر پیام کاری «Der Kurs beginnt im März» فقط ماه را می‌فهمی. وقتی روز شروع هم مهم است، بگو «Der Kurs beginnt am siebten März». اگر ساعت مشخص است، آن را جدا با um اضافه کن: am siebten März um neun Uhr.",
              """
Die Einladung gilt ab heute. Der Termin ist am _ Mai.|dritten/drei/dritte/drittes|دعوت‌نامه از امروز اعتبار دارد. قرار سوم مه است.
Ich habe am _ Juni Geburtstag.|ersten/eins/erste/einsten|تولدم اول ژوئن است.
Das Konzert ist am _ August.|zwanzigsten/zwanzig/zwanzigste/zwanzigten|کنسرت بیستم اوت است.
Der Kurs beginnt am _ März.|siebten/sieben/siebente/siebte|کلاس هفتم مارس شروع می‌شود.
Der Bus fährt erst am _ Mai wieder.|achten/acht/achte/achtsten|اتوبوس تازه هشتم مه دوباره حرکت می‌کند.
Wir treffen uns am _ Juli.|einundzwanzigsten/einundzwanzig/einundzwanzigste/einundzwanzigten|بیست‌ویکم ژوئیه همدیگر را می‌بینیم.
Der Laden öffnet am _ Januar.|zweiten/zwei/zweite/zweisten|فروشگاه دوم ژانویه باز می‌شود.
Die Prüfung ist am _ April.|neunzehnten/neunzehn/neunzehnte/neunzehnsten|آزمون نوزدهم آوریل است.
              """),
        topic("indefinite-dative", "مکان ثابت با in و auf + Dativ", "قطار نزدیک بن است. میلا در قطار به دنیا آمده است. در فرم بیمارستان می‌پرسند: Wo ist Mila geboren?",
              "از خودت بپرس این جمله موقعیت را می‌گوید یا مقصد را. در Wo ist Mila geboren? مکان را می‌گوییم. پس in و auf در اینجا Dativ می‌گیرند.\nبا اسم نامعین مذکر یا خنثی einem و با اسم مؤنث einer بگذار: in einem Zug، in einem Krankenhaus، auf einer Insel. به جنس اسم نگاه کن: der Zug، das Krankenhaus، die Insel.\nدو مسافر دربارهٔ قطار حرف می‌زنند: Wo ist Mila geboren? — In einem Zug. Wohin fährt der Zug? — Nach Bonn. در پاسخ اول، قطار مکان تولد است. در پرسش دوم، بن مقصد حرکت قطار است. از روی خود حرف اضافه حالت را حدس نزن؛ اول نقش عبارت را بفهم.",
              """
Mila ist in _ Zug geboren.|einem/einen/einer/eines|میلا در یک قطار به دنیا آمده است.|پرسش Wo? مکان تولد را می‌خواهد. Zug مذکر است و بعد از in مکانی، einem می‌گیرد.
Noah ist in _ Krankenhaus geboren.|einem/ein/einer/eines|نوآ در یک بیمارستان به دنیا آمده است.|Krankenhaus خنثی است و در مکان ثابت پس از in به einem نیاز دارد.
Lina ist auf _ Insel geboren.|einer/eine/einem/einen|لینا در یک جزیره به دنیا آمده است.|Insel مؤنث است. در مکان ثابت، eine در Dativ به einer تبدیل می‌شود.
Der Koffer liegt auf _ Bett.|einem/ein/einer/eines|چمدان روی یک تخت است.|liegen در این جمله موقعیت ثابت را می‌رساند. Bett خنثی است، پس auf einem Bett می‌گوییم.
Mina wartet in _ Bäckerei.|einer/eine/einem/einen|مینا در یک نانوایی منتظر است.|مینا در یک مکان منتظر است. Bäckerei مؤنث است و آرتیکل نامعین در Dativ یک r می‌گیرد.
Wir sind gerade auf _ Flughafen.|einem/einen/einer/eines|الان در یک فرودگاه هستیم.|Flughafen مذکر و محل حضور ماست. پس auf einem Flughafen می‌گوییم.
Meine Jacke liegt auf _ Couch.|einer/einem/eine/einen|کاپشنم روی یک کاناپه است.|Couch مؤنث است. چون موقعیت کاپشن را می‌گوییم، auf einer Couch درست است.
Ich sitze in _ Café am Fenster.|einem/ein/einer/eines|در یک کافه کنار پنجره نشسته‌ام.|Café خنثی است و نشستن کنار پنجره مکان را نشان می‌دهد. in einem Café درست است.
              """),
        topic("past-sein", "گذشتهٔ sein با war و waren", "در عکس دیروز همه چتر دارند. امروز آفتابی است. می‌خواهی تفاوت دو روز را تعریف کنی.",
              "برای بیان وضعیت گذشته، sein را به شکل war صرف کن: ich/er/sie/es war، du warst، wir/sie/Sie waren و ihr wart.\nجایگاه فعل در جملهٔ خبری دوم است: Gestern war es kalt. در سؤال بله یا خیر فعل اول است: Warst du zu Hause?\nیک پیام هواشناسی را در دو زمان بخوان. «Heute ist es sonnig» وضع امروز را می‌گوید. «Gestern war es windig» دربارهٔ دیروز است. واژهٔ gestern زمان را نشان می‌دهد و صورت war را باید با es ببینی. اگر موضوع دو نفر باشد، بگو «Gestern waren die Kinder im Park».",
              """
Gestern _ es kalt.|war/waren/warst/wart|دیروز هوا سرد بود.|es سوم‌شخص مفرد است و گذشتهٔ sein آن war است. چون gestern اول است، war پیش از es می‌آید.
Ich _ am Samstag krank.|war/waren/warst/wart|شنبه بیمار بودم.|گذشتهٔ sein با ich به شکل war می‌آید.
Du _ gestern im Büro.|warst/war/waren/wart|دیروز در دفتر بودی.|صورت گذشتهٔ sein با du، warst است.
Wir _ am Meer.|waren/war/warst/wart|کنار دریا بودیم.|فاعل wir جمع است و با waren می‌آید.
Wo _ ihr gestern?|wart/war/waren/warst|دیروز کجا بودید؟|با ihr از wart استفاده کن. فعل در سؤال با Wo بعد از واژهٔ پرسشی می‌آید.
Die Kinder _ im Park.|waren/war/warst/wart|بچه‌ها در پارک بودند.|Die Kinder جمع است و شکل گذشتهٔ sein برای آن waren است.
Frau Stein, _ Sie auch dort?|waren/war/warst/wart|خانم اشتاین، شما هم آنجا بودید؟|در خطاب رسمی، Sie چه برای یک نفر و چه برای چند نفر با waren می‌آید.
Heute ist es sonnig, aber gestern _ es windig.|war/waren/warst/wart|امروز آفتابی است، ولی دیروز باد می‌آمد.|در بخش دوم، gestern زمان گذشته را می‌رساند و es با war می‌آید.
              """),
        topic("regular-perfect", "Perfekt فعل‌های باقاعده با haben", "هوا بارانی بوده است و همه در خانه ماندند. لئو می‌گوید چه کارهایی انجام داده.",
              "برای کارهای انجام‌شده در این نمونه‌ها، haben صرف می‌شود و Partizip II در پایان می‌آید: Ich habe gestern gekocht.\nدر الگوی ساده، ge- + ریشه + -t می‌سازد: machen → gemacht. ریشهٔ arbeit- برای تلفظ -et می‌گیرد: gearbeitet. در بعضی پیشوندها ge- نمی‌آید، مثلاً bezahlt.\nبرای بازگویی یک روز، اول زمان و شخص را پیدا کن. در «Gestern hat Mina im Supermarkt eingekauft» عبارت زمان اول است، hat دوم و eingekauft آخر. اگر سؤال بپرسی، hat جلو می‌آید: «Hat Mina eingekauft?»",
              """
Mina hat Suppe _.|gekocht/kocht/kochen/gekochen|مینا سوپ پخته است.|Partizip II فعل kochen از ge، ریشهٔ koch و پایان t ساخته می‌شود.
Ich _ gestern gearbeitet.|habe/hast/hat/haben|دیروز کار کردم.|با فاعل ich فعل کمکی haben به habe صرف می‌شود.
Wir haben Fußball _.|gespielt/spielen/spielst/gespielen|فوتبال بازی کردیم.|spielen در Perfekt به gespielt تبدیل می‌شود و در پایان می‌آید.
_ du die Rechnung bezahlt?|Hast/Hab/Haben/Habt|قبض را پرداخت کردی؟|سؤال بله یا خیر با فعل کمکی آغاز می‌شود و haben با du شکل hast دارد.
Nora hat im Supermarkt _.|eingekauft/einkauft/einkaufen/geinkauft|نورا در سوپرمارکت خرید کرد.|در فعل جداشدنی einkaufen، ge میان ein و kauf می‌آید: eingekauft.
Ihr _ viel gelernt.|habt/habe/hast/hat|خیلی درس خواندید.|فعل کمکی haben برای ihr به شکل habt صرف می‌شود.
Am Abend hat es _.|geregnet/regnet/regnen/geregnen|عصر باران بارید.|Partizip II فعل regnen با ge و پایان et ساخته می‌شود: geregnet.
Sie (Mia und Noah) _ gestern Musik gehört.|haben/habe/hast/hat|آن‌ها دیروز موسیقی گوش کردند.|فاعل دو نفر است. برای sie جمع فعل کمکی haben را بگذار.
              """),
    ),
    8: (
        topic("mit-dative", "وسیله با mit + Dativ", "در پیام به همکارت می‌گویی با چه وسیله‌ای به اداره می‌آیی.",
              "در جواب Wie? برای وسیله از mit + Dativ استفاده کن.\nder و das به dem و die مؤنث به der تبدیل می‌شود: mit dem Zug، mit der U-Bahn. برای پیاده رفتن zu Fuß می‌گوییم.",
              """
Ich fahre mit _ Bus.|dem/den/der/die|با اتوبوس می‌روم.
Mina kommt mit _ U-Bahn.|der/die/dem/den|مینا با مترو می‌آید.
Wir fahren mit _ Fahrrad.|dem/das/der/den|با دوچرخه می‌رویم.
Sie reist mit _ Zug.|dem/den/der/die|او با قطار سفر می‌کند.
              """, supplement=(8, 1)),
        topic("object-pronouns", "ضمیرهای Akkusativ", "دو نفر دربارهٔ وسیلهٔ محبوبشان حرف می‌زنند و برای جلوگیری از تکرار اسم، ضمیر می‌آورند.",
              "وقتی اسم مفعول مستقیم را جایگزین می‌کنی، حالت و جنس را حفظ کن: der Bus → ihn، die Bahn → sie، das Rad → es.\nبرای افراد: ich → mich، du → dich، wir → uns، ihr → euch. مثلاً Ich sehe dich.",
              """
Der Bus kommt. Ich sehe _.|ihn/er/ihm/es|اتوبوس می‌آید. آن را می‌بینم.
Das Fahrrad ist neu. Ich nehme _.|es/ihn/sie/ihm|دوچرخه نو است. آن را برمی‌دارم.
Nora, ich sehe _.|dich/dir/du/du dich|نورا، تو را می‌بینم.
Kommst du mit? Ich hole _ ab.|dich/dir/du/ihn|همراه می‌آیی؟ دنبالت می‌آیم.
              """, supplement=(8, 2)),
        topic("and-but", "وصل کردن با und و aber", "برای رفتن به محل کار دو گزینه را از نظر سرعت و هزینه مقایسه می‌کنی.",
              "und دو نکته را کنار هم می‌آورد. aber تضاد یا محدودیت را نشان می‌دهد.\nپس از und و aber، در یک جملهٔ خبری مستقل همان ترتیب معمول را نگه دار: Der Zug ist schnell, aber er ist teuer.",
              """
Der Zug ist schnell, _ er ist teuer.|aber/denn/oder/obwohl|قطار سریع است، ولی گران است.
Ich kaufe ein Ticket _ einen Kaffee.|und/denn/obwohl/weil|یک بلیت و یک قهوه می‌خرم.
Das Rad ist alt, _ es ist bequem.|aber/obwohl/weil/sondern|دوچرخه قدیمی است، اما راحت است.
Die Straße ist lang _ breit.|und/weil/denn/obwohl|خیابان بلند و پهن است.
              """, supplement=(8, 3)),
        topic("route-uber", "مسیر با über + Akkusativ", "برای کسی که از ایستگاه می‌آید توضیح می‌دهی از روی پل و از میدان رد شود.",
              "در راهنمایی مسیر، über می‌تواند گذشتن از روی پل یا عبور از میدان را نشان دهد. در این کاربرد، اسم بعد از über در Akkusativ است.\nder Platz → über den Platz، die Brücke → über die Brücke و das Feld → über das Feld.",
              """
Gehen Sie über _ Platz.|den/dem/das/der|از میدان عبور کنید.
Wir gehen über _ Brücke.|die/der/dem/den|از روی پل می‌گذریم.
Der Weg führt über _ Feld.|das/dem/den/der|راه از میان زمین می‌گذرد.
Fahren Sie über _ Bahnübergang.|den/dem/das/der|از تقاطع خط آهن عبور کنید.
              """, supplement=(8, 4)),
    ),
    9: (
        topic("want-like", "خواستن با wollen و دوست داشتن با mögen", "در بازارچه با دوستت دربارهٔ خرید و غذای موردعلاقه‌تان صحبت می‌کنی.",
              "mögen علاقه به اسم را بیان می‌کند: ich mag Tee. شکل du magst و wir mögen را با هم مقایسه کن.\nwollen خواسته یا قصد را بیان می‌کند: ich will gehen، wir wollen gehen. فعل اصلی به شکل مصدر در پایان می‌آید.",
              """
Ich _ Schokolade.|mag/magst/mögen/mögt|شکلات دوست دارم.
Du _ Kaffee.|magst/mag/mögen/mögt|تو قهوه دوست داری.
Wir _ auf den Flohmarkt gehen.|wollen/will/willst/wollt|می‌خواهیم به بازارچه برویم.
_ ihr tanzen?|Wollt/Will/Willst/Wollen|می‌خواهید برقصید؟
              """, supplement=(9, 1)),
        topic("compounds", "ترکیب دو اسم و جنس اسم مرکب", "در بازارچه برای وسایل برچسب قیمت می‌نویسی.",
              "در اسم مرکب، بخش آخر هسته است. جنس واژه از همان بخش می‌آید: der Tisch → der Küchentisch.\nمعمولاً اجزای ترکیب را به هم می‌نویسیم. بعضی ترکیب‌ها حرف پیوند دارند، مثل Geburtstag: Geburt + s + Tag.",
              """
_ Küchentisch ist alt.|Der/Die/Das/Den|میز آشپزخانه قدیمی است.
_ Haustür ist offen.|Die/Der/Das/Den|در خانه باز است.
_ Bücherregal ist voll.|Das/Der/Die/Den|قفسهٔ کتاب پر است.
Das ist mein _.|Geburtstag/Geburt Tag/Taggeburt/Geburttag|این روز تولد من است.
              """, supplement=(9, 2)),
        topic("or-because", "انتخاب با oder و دلیل با denn", "برای قرار شام گزینه می‌دهی و علت انتخابت را توضیح می‌دهی.",
              "oder میان دو گزینه انتخاب می‌دهد: Tee oder Kaffee? denn برای جملهٔ قبلی دلیل می‌آورد.\nپس از denn ترتیب جملهٔ خبری را نگه دار: Ich bleibe hier, denn ich bin müde. فعل bin در جایگاه دوم بخش خودش است.",
              """
Möchtest du Tee _ Kaffee?|oder/denn/weil/obwohl|چای می‌خواهی یا قهوه؟
Ich bleibe hier, _ ich bin müde.|denn/weil/obwohl/dass|اینجا می‌مانم، چون خسته‌ام.
Gehen wir ins Kino _ ins Café?|oder/denn/weil/obwohl|به سینما برویم یا کافه؟
Ich trinke Wasser, denn ich _ Durst.|habe/hast/hat/haben|آب می‌نوشم، چون تشنه‌ام.
              """, supplement=(9, 4)),
    ),
    10: (
        topic("travel-perfect", "Perfekt بی‌قاعده و فعل‌های با sein", "از تعطیلات برگشته‌ای و برای همکار توضیح می‌دهی چه دیدی و چطور رفتی.",
              "صورت Partizip II بی‌قاعده را همراه فعل یاد بگیر: sehen → gesehen، essen → gegessen، fahren → gefahren.\nبسیاری از فعل‌های جابه‌جایی در این کاربرد با sein می‌آیند: Ich bin gefahren. فعل sehen و essen با haben می‌آیند: Ich habe gegessen.",
              """
Wir _ nach Bonn gefahren.|sind/haben/ist/habt|به بن رفتیم.
Ich habe den Film _.|gesehen/geseht/sehe/sehen|فیلم را دیدم.
Sie (Mia) _ gestern angekommen.|ist/sind/hat/haben|میا دیروز رسید.
Du hast dort _.|gegessen/geesst/essen/isst|تو آنجا غذا خوردی.
              """, supplement=(10, 3)),
        topic("would", "آرزو با würde و مصدر", "دوستت می‌پرسد اگر دستت باز باشد تعطیلات را کجا می‌گذرانی.",
              "würde gern برای بیان خواسته استفاده می‌شود: Ich würde gern reisen.\nبا du شکل würdest و با wir شکل würden می‌آید. مصدر در انتها می‌ماند. در پرسش W-Frage فعل صرف‌شده دوم است.",
              """
Ich _ gern in Wien wohnen.|würde/würdest/würden/würdet|دوست داشتم در وین زندگی کنم.
Du _ gern am Meer bleiben.|würdest/würde/würdet/würden|دوست داشتی کنار دریا بمانی.
Wir _ gern länger bleiben.|würden/würdest/würdet/würde|دوست داشتیم بیشتر بمانیم.
Wohin würdest du gern _?|reisen/reist/gereist/reise|دوست داشتی به کجا سفر کنی؟
              """, supplement=(10, 1)),
        topic("welch-im", "انتخاب با welch- و زمان با im", "برای سفر، از میان چند شهر و فصل گزینه انتخاب می‌کنید.",
              "در سؤال فاعلی، پایان welch- را با اسم هماهنگ کن: welcher Monat، welche Stadt، welches Hotel و welche Tage.\nبرای ماه یا فصل، im به کار ببر: im Mai، im Herbst. تاریخ کامل با am و ساعت با um می‌آید.",
              """
_ Stadt ist schön?|Welche/Welcher/Welches/Welchen|کدام شهر زیباست؟
_ Hotel ist günstig?|Welches/Welcher/Welche/Welchen|کدام هتل ارزان است؟
_ Monat ist am besten?|Welcher/Welche/Welches/Welchen|کدام ماه از همه بهتر است؟
_ August machen wir Urlaub.|Im/Am/Um/Auf|در ماه اوت تعطیلات می‌رویم.
              """, supplement=(10, 4)),
        topic("travel-prepositions", "مقصد سفر با in، auf و nach", "روی نقشه مقصد یک شهر، یک کشور دارای آرتیکل و یک جزیره را پیدا می‌کنی.",
              "با شهرها و بیشتر کشورهای بدون آرتیکل، برای مقصد nach می‌آید. برای کشور مؤنث دارای آرتیکل می‌گوییم in die Schweiz.\nبرای رفتن به یک جزیره: auf eine Insel. برای ماندن روی آن: auf einer Insel. مقصد و مکان ثابت را از سؤال Wohin? و Wo? تشخیص بده.",
              """
Wir fahren _ Wien.|nach/in der/auf die/bei|به وین می‌رویم.
Mia fährt _ Schweiz.|in die/in der/nach die/auf die|میا به سوئیس می‌رود.
Wir fahren _ eine kleine Insel.|auf/nach/bei/aus|به یک جزیرهٔ کوچک می‌رویم.
Wir schlafen auf _ kleinen Insel.|einer/eine/einem/einen|در یک جزیرهٔ کوچک می‌خوابیم.
              """, supplement=(10, 2)),
    ),
    11: (
        topic("permission", "اجازه و ممنوعیت با dürfen", "در باشگاه می‌پرسی کجا اجازه داری تمرین کنی و کجا خوردن ممنوع است.",
              "dürfen اجازه را نشان می‌دهد. صرف اصلی: ich/er darf، du darfst، wir/sie dürfen، ihr dürft.\nnicht dürfen یعنی اجازه نداشتن و با nicht müssen به معنی مجبور نبودن فرق دارد. مصدر اصلی آخر جمله است.",
              """
Ich _ hier trainieren.|darf/darfst/dürft/dürfen|اجازه دارم اینجا تمرین کنم.
_ du hier fotografieren?|Darfst/Darf/Dürft/Dürfen|اینجا اجازه داری عکس بگیری؟
Die Kinder _ hier nicht essen.|dürfen/darf/darfst/dürft|بچه‌ها اجازه ندارند اینجا غذا بخورند.
Ihr dürft hier nicht _.|rauchen/raucht/geraucht/rauchst|اینجا اجازه ندارید سیگار بکشید.
              """, supplement=(11, 3)),
        topic("dative-verbs", "فعل‌های Dativ و ضمیرهای متممی", "دوستت از درد دست می‌گوید و تو می‌پرسی چه چیزی کمکش می‌کند.",
              "ضمیر Dativ در این درس یعنی mir، dir، ihm، ihr، uns، euch، ihnen و Ihnen.\nفعل‌هایی مثل helfen و gefallen برای شخص Dativ می‌خواهند. در Der Sport gefällt mir، ورزش فاعل است و mir شخصی است که خوشش می‌آید.",
              """
Der Sport gefällt _. (ich)|mir/mich/ich/mein|از این ورزش خوشم می‌آید.
Ich helfe _. (du)|dir/dich/du/dein|به تو کمک می‌کنم.
Der Rücken tut _ weh. (er)|ihm/ihn/er/sein|پشتش درد می‌کند.
Was fehlt _? (Sie)|Ihnen/Sie/euch/ihr|چه مشکلی دارید؟
              """, supplement=(11, 1)),
        topic("group-imperative", "دستور به چند نفر با Imperativ ihr", "مربی در کلاس ورزش به چند نفر با هم دستور می‌دهد.",
              "برای مخاطب چندنفرهٔ خودمانی، شکل فعل ihr را بگذار و خود ihr را حذف کن: Ihr kommt → Kommt!\nبرای فعل جداشدنی، بخش جداشدنی در انتها می‌آید: Steht bitte auf! bitte درخواست را نرم‌تر می‌کند.",
              """
_ bitte langsam! (ihr)|Lauft/Lauf/Laufen/Läuft|لطفاً آهسته بدوید.
_ jetzt auf! (ihr)|Steht/Steh/Stehen/Stehst|حالا بلند شوید.
_ Wasser! (ihr)|Trinkt/Trink/Trinken/Trinkst|آب بنوشید.
_ euch hin! (ihr)|Setzt/Setz/Setzen/Setzst|بنشینید.
              """, supplement=(11, 2)),
        topic("our-place", "مالکیت با unser و مکان با bei و zu", "هم‌تیمی‌ها دربارهٔ مربی خودشان و رفتن پیش پزشک حرف می‌زنند.",
              "unser یعنی «مال ما». در Nominativ: unser Trainer، unsere Ärztin، unser Team، unsere Freunde.\nbei + Dativ محل حضور را می‌گوید و zu + Dativ مقصدِ شخص را. beim Arzt یعنی bei dem Arzt و zum Arzt یعنی zu dem Arzt.",
              """
_ Trainer heißt Tim.|Unser/Unsere/Unseren/Unserem|مربی ما تیم نام دارد.
_ Ärztin ist heute da.|Unsere/Unser/Unseren/Unserem|پزشک ما امروز اینجاست.
Ich bin schon _ Arzt.|beim/zum/bei den/ins|من همین حالا پیش پزشک هستم.
Ich gehe jetzt _ Arzt.|zum/beim/zu den/bei die|حالا پیش پزشک می‌روم.
              """, supplement=(11, 4)),
    ),
    12: (
        topic("past-haben", "گذشتهٔ haben با hatte", "همکارت می‌پرسد چرا هفتهٔ پیش در جلسه نبودی. دربارهٔ وقت و شیفت‌های گذشته حرف می‌زنی.",
              "برای «داشتن» در گذشته: ich/er hatte، du hattest، wir/sie hatten و ihr hattet.\nدر جملهٔ خبری فعل صرف‌شده در جایگاه دوم است: Gestern hatte ich keine Zeit. در پرسش بله یا خیر، فعل اول می‌آید.",
              """
Gestern _ ich einen Termin.|hatte/hattest/hatten/hattet|دیروز قرار داشتم.
_ du am Montag frei?|Hattest/Hatte/Hatten/Hattet|دوشنبه تعطیل بودی؟
Wir _ wenig Zeit.|hatten/hatte/hattest/hattet|وقت کمی داشتیم.
Ihr _ früher eine Pause.|hattet/hatte/hattest/hatten|قبلاً فرصت استراحت داشتید.
              """, supplement=(12, 2)),
        topic("should", "توصیه و دستور نقل‌شده با sollen", "دوستت می‌خواهد بداند مربی چه گفته و چه کاری از او خواسته است.",
              "sollen برای گفتن توصیه، مأموریت یا حرف فرد دیگری به کار می‌رود. شکل ich/er soll، du sollst، wir/sie sollen و ihr sollt است.\nsollen را صرف کن و کار موردنظر را با مصدر آخر جمله بیاور: Der Arzt sagt, ich soll mehr schlafen.",
              """
Ich _ mehr schlafen.|soll/sollst/sollt/sollen|به من گفته‌اند بیشتر بخوابم.
Du _ heute früher gehen.|sollst/soll/sollt/sollen|به تو گفته‌اند امروز زودتر بروی.
Wir sollen morgen früher _.|kommen/kommt/kam/kommst|قرار است فردا زودتر بیاییم.
_ ihr hier warten?|Sollt/Soll/Sollst/Sollen|به شما گفته‌اند اینجا منتظر بمانید؟
              """, supplement=(12, 3)),
        topic("name-genitive", "مالکیت با Genitiv نام‌ها", "در دفتر، کارت‌ها و وسایل همکاران را به صاحبانشان برمی‌گردانی.",
              "برای مالکیتِ یک نام، معمولاً s را مستقیم به نام اضافه کن و عبارت را قبل از اسم بگذار: Mias Laptop.\nاگر خود نام به صدای s ختم شود، برای الگوی این درس فقط آپاستروف بگذار: Max’ Tasche. برای شکل عادی مانند Mina، Minas می‌نویسیم.",
              """
Das ist _ Laptop.|Mias/Mia/Miaen/Miaes|این لپ‌تاپ میاست.
Hier liegt _ Tasche.|Max’/Maxs/Maxes/Maxen|کیف مکس اینجاست.
_ Büro ist im zweiten Stock.|Lenas/Lena/Lenaen/Lenaes|دفتر لنا در طبقهٔ دوم است.
Das ist _ Schlüssel.|Toms/Tom/Tomen/Tomes|این کلید تام است.
Ich sehe _ Auto.|Annas/Anna/Annaen/Annaes|ماشین آنا را می‌بینم.
Das ist _ Plan.|Leos/Leo/Leoen/Leoes|این برنامهٔ لئوست.
_ Fahrrad ist neu.|Lukas’/Lukass/Lukases/Lukasen|دوچرخهٔ لوکاس نو است.
Wir feiern _ Geburtstag.|Miras/Mira/Miraen/Miraes|تولد میرا را جشن می‌گیریم.
              """),
        topic("before-after", "ترتیب زمانی با vor و nach", "نوبت دکتر و قرار قهوه را بین ساعت‌های کاری می‌گذاری و باید معلوم باشد کدام اول است.",
              "vor رویدادی را نشان می‌دهد که کار پیش از آن انجام می‌شود و nach رویدادی را نشان می‌دهد که کار پس از آن انجام می‌شود.\nدر این کاربرد هر دو Dativ می‌گیرند: vor dem Kurs، nach der Arbeit. مذکر و خنثی dem و مؤنث der می‌گیرند.",
              """
Nach _ Arbeit gehe ich nach Hause.|der/die/dem/den|بعد از کار به خانه می‌روم.
Vor _ Kurs kaufe ich Brot.|dem/den/der/die|قبل از کلاس نان می‌خرم.
Wir treffen uns nach _ Essen.|dem/das/den/der|بعد از غذا همدیگر را می‌بینیم.
_ der Pause arbeiten wir weiter.|Nach/Nachdem/Aus/Zu|پس از استراحت به کار ادامه می‌دهیم.
              """, supplement=(12, 2)),
    ),
}
