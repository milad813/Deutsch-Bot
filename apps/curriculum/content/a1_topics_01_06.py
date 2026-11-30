from .a1_topic_spec import topic


TOPICS = {
    1: (
        topic("subjects-verbs", "فاعل و صرف فعل در زمان حال", "روز اول کلاس است. نیلا خودش و همکلاسی‌اش را معرفی می‌کند و از مربی رسمی سؤال می‌پرسد.",
              "اول فاعل را پیدا کن. در فعل‌های باقاعده پسوندهای ich → -e، du → -st، er/sie → -t و Sie → -en را به ریشه اضافه کن. مثلاً ich wohne و du wohnst.\nدر sein صورت‌ها را جدا یاد بگیر: ich bin، du bist، er/sie ist، Sie sind. sprechen با du و er/sie تغییر واکه دارد: sprichst، spricht. برای خواسته از ich möchte، du möchtest و Sie möchten استفاده کن.",
              """
Ich _ Nila.|heiße/heißt/heißen/heißt du|اسم من نیلاست.
Du _ in Bonn.|wohnst/wohne/wohnt/wohnen|تو در بن زندگی می‌کنی.
Sie (Frau Roth) _ Deutsch.|spricht/spreche/sprichst/sprechen|خانم روت آلمانی صحبت می‌کند.
_ Sie einen Kaffee?|Möchten/Möchtest/Möchte/Möchtet|مایلید یک قهوه بخورید؟
              """, supplement=(1, 1)),
        topic("articles", "آرتیکل معرفه در Nominativ", "روی میز کلاس، چند شیء و برچسبشان افتاده است. اسم را همراه آرتیکل به خاطر بسپار.",
              "در حالت فاعلی، آرتیکل معرفهٔ اسم مذکر der، مؤنث die و خنثی das است. جنس دستوری را همراه خود واژه یاد بگیر.\nder Tisch، die Tür و das Buch هرکدام یک واحد یادگیری‌اند. در جمع معرفه از die استفاده می‌شود: die Bücher.",
              """
_ Tisch ist groß.|Der/Die/Das/Den|میز بزرگ است.
_ Tür ist offen.|Die/Der/Das/Dem|در باز است.
_ Buch ist neu.|Das/Der/Die/Den|کتاب نو است.
_ Bücher sind hier.|Die/Der/Das/Den|کتاب‌ها اینجا هستند.
              """, supplement=(1, 2)),
        topic("sentences", "جملهٔ خبری و دو نوع پرسش", "در فرم ثبت‌نام، پذیرش اول یک سؤال باز و بعد یک سؤال بله یا خیر می‌پرسد.",
              "در جملهٔ خبری، فعل صرف‌شده در جایگاه دوم است. یک گروه مانند نام یک نفر هم می‌تواند جایگاه اول را پر کند.\nدر پرسش باز، کلمهٔ پرسشی اول و فعل دوم است: Wo wohnst du? در پرسش بله یا خیر فعل اول می‌آید: Wohnst du in Bonn?",
              """
_ du in Bonn?|Wohnst/Wohne/Wohnen/Wohnt|آیا در بن زندگی می‌کنی؟
_ wohnen Sie?|Wo/Woher/Wie viel/Wer|کجا زندگی می‌کنید؟
_ heißt du?|Wie/Was/Wo/Wer|اسم تو چیست؟
Ich _ aus Wien.|komme/kommen/kommst/kommt|من اهل وینم.
              """, supplement=(1, 4)),
        topic("aus-in", "مبدأ با aus و محل با in", "همکلاسی‌ات اهل شیراز است و حالا در هامبورگ زندگی می‌کند.",
              "Woher? یعنی «از کجا؟». برای مبدأ، aus را پیش از شهر یا کشور بگذار.\nWo? یعنی «کجا؟». برای محل زندگی، از in استفاده کن. بیشتر نام شهرها و کشورها در این الگو آرتیکل ندارند: aus Iran، in Berlin.",
              """
Sara kommt _ Shiraz.|aus/in/auf/um|سارا اهل شیراز است.
Jetzt wohnt sie _ Hamburg.|in/aus/um/mit|او حالا در هامبورگ زندگی می‌کند.
_ kommst du?|Woher/Wo/Wann/Wer|اهل کجایی؟
_ wohnst du?|Wo/Woher/Wann/Wer|کجا زندگی می‌کنی؟
              """, supplement=(1, 3)),
    ),
    2: (
        topic("regular-verbs", "صرف فعل‌های باقاعده", "دوستت می‌خواهد بداند اعضای خانواده‌ات چه می‌کنند.",
              "پسوند فعل را از فاعل بگیر: ich -e، du -st، er/sie -t، wir/sie/Sie -en و ihr -t.\nدر بعضی ریشه‌ها مانند arbeit- یک e به تلفظ کمک می‌کند: du arbeitest، er arbeitet، ihr arbeitet.",
              """
Mein Bruder _ in Köln.|wohnt/wohne/wohnst/wohnen|برادرم در کلن زندگی می‌کند.
Wir _ Deutsch.|lernen/lerne/lernt/lernst|ما آلمانی یاد می‌گیریم.
Du _ heute.|arbeitest/arbeit/arbeiten/arbeitet|تو امروز کار می‌کنی.
Ihr _ in Berlin.|arbeitet/arbeitest/arbeiten/arbeite|شما در برلین کار می‌کنید.
              """, supplement=(2, 3)),
        topic("jobs-in", "ساخت اسم مؤنث با -in", "در دیدار خانوادگی، شغل افراد را معرفی می‌کنی.",
              "در بسیاری از نام‌های شغلی و نقش‌ها، شکل مؤنث با -in ساخته می‌شود: der Lehrer → die Lehrerin.\nاسم آلمانی را با حرف بزرگ بنویس. بعضی واژه‌ها تغییر واکه هم دارند: der Koch → die Köchin. جمع شکل مؤنث معمولاً -innen دارد: die Lehrerinnen.",
              """
Mia ist _.|Lehrerin/Lehrerinnen/Lehreren/Lehrern|میا معلم زن است.
Laras Mutter ist _.|Ärztin/Ärzte/Ärzten/Ärztinnen|مادر لارا پزشک زن است.
Nina ist _.|Studentin/Studentinnen/Studentinen/Studentinst|نینا دانشجوی زن است.
Sara ist _.|Köchin/Köchinnen/Koche/Köche|سارا آشپز زن است.
Eva ist _.|Verkäuferin/Verkäuferinnen/Verkäufern/Verkäuferinen|اِوا فروشندهٔ زن است.
Aylin ist _.|Journalistin/Journalistinnen/Journalisten/Journalistinen|آیلین روزنامه‌نگار زن است.
Mina ist _.|Ingenieurin/Ingenieurinnen/Ingenieure/Ingenieurinnenen|مینا مهندس زن است.
Pia ist _.|Schauspielerin/Schauspielerinnen/Schauspielern/Schauspielerinen|پیا بازیگر زن است.
              """),
        topic("ein-kein", "معرفی و نفی اسم با ein و kein", "در عکس خانوادگی یک نفر را به دوستت معرفی می‌کنی.",
              "در Nominativ برای مذکر و خنثی ein و برای مؤنث eine را به‌کار ببر. در جمع آرتیکل نامعین نداریم.\nاگر وجود یا هویت یک اسم نامعین را نفی می‌کنی، kein، keine، kein و برای جمع keine را به‌کار ببر: Das sind keine Freunde.",
              """
Das ist _ Freund.|ein/eine/einen/einem|این یک دوست مرد است.
Das ist _ Freundin.|eine/ein/einen/einer|این یک دوست زن است.
Das ist _ Kind.|kein/keine/keinen/keinem|این بچه نیست.
Das sind _ Eltern.|keine/kein/keinen/keinem|این‌ها والدین نیستند.
              """, supplement=(2, 2)),
        topic("possessives", "مالکیت با mein، dein، sein و ihr", "پشت یک عکس می‌نویسی چه کسی برادر یا خواهر چه کسی است.",
              "ریشه را با مالک انتخاب کن: ich → mein، du → dein، er → sein و sie → ihr.\nپایان را با اسم بعدی هماهنگ کن. در Nominativ مذکر و خنثی پایان ندارند و مؤنث و جمع -e می‌گیرند: mein Bruder، meine Schwester، meine Eltern.",
              """
Das ist _ Bruder. (ich)|mein/meine/meinen/meinem|این برادر من است.
Das ist _ Schwester. (du)|deine/dein/deinen/deinem|این خواهر توست.
Das ist _ Kind. (er)|sein/seine/seinen/seinem|این فرزند اوست (مالک مرد).
Das sind _ Eltern. (sie)|ihre/ihr/ihren/ihrem|این‌ها والدین او هستند (مالک زن).
              """, supplement=(2, 3)),
    ),
    3: (
        topic("food-verbs", "صرف sein، haben و فعل‌های با تغییر واکه", "پیش از صبحانه بررسی می‌کنی هرکس چه دارد و چه می‌خورد.",
              "برای sein، شکل‌های bin، bist و ist را بشناس. برای haben از habe، hast و hat استفاده کن.\nدر essen، شکل du isst و er/sie isst را با wir essen مقایسه کن. در nehmen نیز du nimmst و er/sie nimmt در برابر wir nehmen می‌آیند.",
              """
Du _ Brot.|isst/esse/essen/esst|تو نان می‌خوری.
Er _ zwei Äpfel.|hat/habe/hast/haben|او دو سیب دارد.
Nina _ einen Tee.|nimmt/nehme/nehmen/nimmst|نینا یک چای برمی‌دارد.
Wir _ satt.|sind/bin/bist/ist|ما سیر هستیم.
              """, supplement=(3, 2)),
        topic("imperative", "درخواست و دستور با du و Sie", "در آشپزخانه با دوستت خودمانی و با مشتری رسمی حرف می‌زنی.",
              "در درخواست خودمانی به یک نفر، معمولاً فاعل du حذف می‌شود: Komm! فعل‌های مهم essen و nehmen می‌شوند Iss! و Nimm!\nدر درخواست رسمی فعل اول و Sie بعد از آن می‌آید: Nehmen Sie bitte Platz! bitte لحن را مؤدبانه‌تر می‌کند.",
              """
_ bitte das Brot! (du)|Nimm/Nimmt/Nimmst/Nehmen du|لطفاً نان را بردار.
_ langsam! (du, essen)|Iss/Isst/Esst/Essen du|آهسته بخور.
_ bitte Wasser! (Sie)|Trinken Sie/Trink du/Trinkt Sie/Trinkst Sie|لطفاً آب بنوشید.
_ bitte hier! (Sie, warten)|Warten Sie/Warte du/Wartet Sie/Wartest Sie|لطفاً اینجا صبر کنید.
              """, supplement=(3, 3)),
        topic("plural", "مفرد، جمع و اسم بدون آرتیکل", "در بازار از یک سیب، چند سیب و مقداری آب حرف می‌زنی.",
              "جمع را همراه اسم یاد بگیر: ein Apfel → zwei Äpfel، eine Tomate → zwei Tomaten. بعضی جمع‌ها تغییر واکه دارند.\nبرای خوراکی یا نوشیدنی به‌صورت مقدار نامعین و برای جمع کلی، می‌توانی اسم را بدون آرتیکل بیاوری: Ich trinke Wasser. Wir essen Äpfel.",
              """
Ich kaufe zwei _.|Äpfel/Apfel/Äpfels/Apfeln|دو سیب می‌خرم.
Wir brauchen drei _.|Tomaten/Tomate/Tomates/Tomat|به سه گوجه نیاز داریم.
Sie trinkt gern _.|Wasser/ein Wassern/eine Wasser/einen Wasser|او دوست دارد آب بنوشد.
Zum Frühstück esse ich gern _.|Brot/einen Brot/eine Brot/eines Brot|برای صبحانه دوست دارم نان بخورم.
              """, supplement=(3, 1)),
        topic("food-questions", "جای فعل و سؤال در خرید", "در بازار، فروشنده هم قیمت را می‌گوید و هم دربارهٔ مقدار سفارش سؤال می‌پرسد.",
              "در جملهٔ خبری فعل در جایگاه دوم است: Heute kaufe ich Brot. با شروع از Heute، فاعل بعد از فعل می‌آید.\nبرای پرسش بله یا خیر با فعل شروع کن. برای سؤال دربارهٔ قیمت، مقدار یا چیز، اول عبارت پرسشی را بگذار: Wie viel kostet das?",
              """
Heute _ ich Tomaten.|kaufe/kaufst/kaufen/kauft|امروز گوجه می‌خرم.
_ Sie Tee?|Trinken/Trinkt/Trinkst/Trinke|آیا چای می‌نوشید؟
Wie viel _ das Brot?|kostet/kosten/koste/kostest|قیمت نان چقدر است؟
Was _ du zum Frühstück?|isst/esse/esst/essen|برای صبحانه چه می‌خوری؟
              """, supplement=(3, 4)),
    ),
    4: (
        topic("work-verbs", "تغییر واکه و فعل‌های جداشدنی", "همکارت برنامهٔ صبح را می‌گوید. فعل fahren و بخش جداشدنی aufstehen را پیدا کن.",
              "در فعل‌هایی مثل fahren، واکه با du و er/sie عوض می‌شود: du fährst، sie fährt. با wir صورت fahren می‌آید.\nدر جملهٔ خبریِ زمان حال، پیشوند جداشدنی در انتها می‌آید: Leo steht um sieben Uhr auf. برای پرسش هم پیشوند آخر می‌ماند.",
              """
Du _ heute nach Bonn.|fährst/fahre/fahrt/fahren|تو امروز به بن می‌روی.
Mira _ um sieben Uhr auf.|steht/stehe/stehst/stehen|میرا ساعت هفت از خواب بلند می‌شود.
Ich rufe meine Kollegin _.|an/ein/auf/aus|به همکارم تلفن می‌کنم.
Wann _ ihr auf?|steht/stehst/stehe/stehen|کی از خواب بلند می‌شوید؟
              """, supplement=(4, 4)),
        topic("man-nicht", "فاعل عمومی man و نفی با nicht", "روز اول کار، دربارهٔ قانون‌های دفتر سؤال می‌کنی.",
              "برای گفتن اینکه «آدم معمولاً چه می‌کند» از man استفاده کن. صرف فعل مثل er/sie است: Hier arbeitet man im Team.\nnicht یک عمل یا بخش مشخص جمله را نفی می‌کند: Ich arbeite heute nicht. برای نفی شغل پس از als می‌تواند مستقیماً قبل از آن بیاید: nicht als Lehrer.",
              """
Hier _ man im Team.|arbeitet/arbeite/arbeitest/arbeiten|اینجا آدم گروهی کار می‌کند.
In der Bibliothek spricht _ leise.|man/mann/du/wir|در کتابخانه آدم آهسته حرف می‌زند.
Ich arbeite heute _.|nicht/kein/keine/nein|امروز کار نمی‌کنم.
Ich arbeite _ als Koch.|nicht/kein/keinen/nein|من به‌عنوان آشپز کار نمی‌کنم.
Lara kommt heute _.|nicht/kein/keine/keinen|لارا امروز نمی‌آید.
In der Schule lernt _ Deutsch.|man/mann/ich/wir|آدم در مدرسه آلمانی یاد می‌گیرد.
Heute fahre ich _ mit dem Bus.|nicht/kein/keine/keinen|امروز با اتوبوس نمی‌روم.
Hier darf _ telefonieren.|man/mann/du/wir|اینجا می‌شود تلفن زد.
              """),
        topic("accusative", "آرتیکل‌های مفعول مستقیم در Akkusativ", "برای میز کار یک نمایشگر می‌خواهی و به چاپگر نیاز نداری.",
              "پس از فعل‌هایی مثل brauchen، مفعول را پیدا کن. در مذکر der → den، ein → einen و kein → keinen می‌شود.\nدر مؤنث، خنثی و جمع، آرتیکل معرفه در این درس همان die، das و die است. شکل‌های eine، ein و keine را هم در مثال‌ها مقایسه کن.",
              """
Ich brauche _ Bildschirm. (unbestimmt)|einen/ein/eine/einem|به یک نمایشگر نیاز دارم.
Ich nehme _ Tisch. (bestimmt)|den/der/dem/das|همان میز را برمی‌دارم.
Sie braucht _ Drucker.|keinen/keine/kein/keinem|او به چاپگر نیاز ندارد.
Wir kaufen _ Lampe. (unbestimmt)|eine/einen/ein/einem|یک چراغ می‌خریم.
              """, supplement=(4, 3)),
        topic("work-prepositions", "شغل و قرار با als، für، bei و um", "در معرفی کاری می‌گویی چه شغلی داری، کجا کار می‌کنی و جلسه چه ساعتی است.",
              "als نقش یا شغل را معرفی می‌کند: als Technikerin. bei محل کار یا سازمان را می‌رساند: bei einer Bank. für نشان می‌دهد کاری برای چه کسی یا چه هدفی است و Akkusativ می‌گیرد.\nبرای ساعت دقیق از um استفاده کن: um neun Uhr. این جمله جواب Um wie viel Uhr? است.",
              """
Ich arbeite _ Technikerin.|als/um/mit/aus|به‌عنوان تکنسین کار می‌کنم.
Mira arbeitet _ einer Bank.|bei/für/als/um|میرا در یک بانک کار می‌کند.
Der Termin ist _ neun Uhr.|um/am/im/bei|قرار ساعت نه است.
Der Computer ist _ den neuen Kollegen.|für/bei/mit/aus|رایانه برای همکار جدید است.
              """, supplement=(4, 1)),
    ),
    5: (
        topic("free-time-verbs", "فعل‌های جداشدنی و تغییر واکه در اوقات فراغت", "برای برنامهٔ یکشنبه، دربارهٔ دیدن تلویزیون و ملاقات دوستان حرف می‌زنی.",
              "در fernsehen و mitkommen، قسمت جداشدنی به آخر جمله می‌رود: Wir sehen abends fern.\nدر بعضی فعل‌ها ریشه با du و er/sie تغییر می‌کند: du siehst و sie sieht، اما wir sehen.",
              """
Nora _ heute fern.|sieht/sehe/siehst/sehen|نورا امروز تلویزیون می‌بیند.
Du _ heute deinen Freund.|triffst/treffe/trefft/treffen|تو امروز دوستت را می‌بینی.
Wir kommen heute _.|mit/mits/mitte/miten|ما امروز همراهتان می‌آییم.
_ ihr heute fern?|Seht/Siehst/Sieht/Sehe|امروز تلویزیون می‌بینید؟
              """, supplement=(5, 1)),
        topic("modal-bracket", "können، müssen و جملهٔ دوپاره", "قرار بازی داری. یکی می‌تواند بیاید و دیگری مجبور است کار کند.",
              "können توانایی یا امکان و müssen الزام را نشان می‌دهد. اول شخص و سوم شخص مفرد شکل یکسان دارند: ich/er kann و ich/er muss.\nدر جملهٔ خبری فعل مدال صرف‌شده در جایگاه دوم و مصدر در انتهاست: Heute kann ich kommen. در پرسش بله یا خیر فعل مدال اول می‌آید.",
              """
Ich _ heute kommen.|kann/kannst/könnt/können|من می‌توانم امروز بیایم.
Du _ heute arbeiten.|musst/muss/müssen/müsst|تو باید امروز کار کنی.
Nora kann gut _.|schwimmen/schwimmt/schwimmst/geschwommen|نورا خوب می‌تواند شنا کند.
_ ihr heute lernen?|Müsst/Muss/Musst/Müssen|آیا امروز باید درس بخوانید؟
              """, supplement=(5, 3)),
        topic("direction-in", "مقصد با in + Akkusativ", "از خانه بیرون می‌روی. دوستت می‌پرسد مقصدت کجاست.",
              "Wohin? دربارهٔ مقصد می‌پرسد. برای رفتن به داخل یک مکان، در مثال‌های این بخش in + Akkusativ به‌کار می‌رود.\nمذکر in den، مؤنث in die و خنثی in das است. ins شکل کوتاه in das است. قید حرکت به‌تنهایی دلیل انتخاب Akkusativ نیست؛ مقصد را پیدا کن.",
              """
Wir gehen heute _ Park.|in den/im/in dem/in der|امروز به پارک می‌رویم.
Mia geht _ Bibliothek.|in die/in der/im/in dem|میا به کتابخانه می‌رود.
Ich gehe _ Kino.|ins/im/in der/in den|به سینما می‌روم.
_ gehst du jetzt?|Wohin/Woher/Wer/Wie viele|حالا به کجا می‌روی؟
              """, supplement=(5, 2)),
        topic("weekday", "روز هفته با am", "با دوستانت در گروه پیام‌رسان روز دیدار را مشخص می‌کنی.",
              "برای یک روز مشخص هفته از am استفاده کن: am Montag. سؤال آن Wann? است.\nam Wochenende هم همین الگو را دارد. ساعت دقیق با um می‌آید: am Samstag um zehn Uhr.",
              """
Wir spielen _ Montag.|am/im/um/aus|دوشنبه بازی می‌کنیم.
Mina kommt _ Samstag.|am/im/um/mit|مینا شنبه می‌آید.
Ich arbeite _ Wochenende.|am/im/um/für|آخر هفته کار می‌کنم.
Treffen wir uns _ Freitag um neun?|am/im/um/aus|جمعه ساعت نه همدیگر را ببینیم؟
              """, supplement=(5, 4)),
    ),
    6: (
        topic("ja-nein-doch", "پرسش بله یا خیر و پاسخ ja، nein، doch", "دوستت فکر می‌کند در خانه‌ات بالکن نیست. حرفش را تصحیح می‌کنی.",
              "در پرسش بله یا خیر فعل اول می‌آید. برای سؤال مثبت پاسخ تأییدی ja و پاسخ منفی nein است.\nدر سؤال منفی، doch فرض منفی را رد می‌کند: Hast du keinen Balkon? — Doch, ich habe einen. اگر فرض منفی درست است، nein می‌آید.",
              """
Ist das Zimmer hell? — _, sehr hell.|Ja/Nein/Doch/Nicht|آیا اتاق روشن است؟ بله، خیلی روشن است.
Hast du keinen Balkon? — _, ich habe einen.|Doch/Nein/Nicht/Kein|بالکن نداری؟ چرا، دارم.
Ist die Küche groß? — _, sie ist klein.|Nein/Ja/Doch/Kein|آیا آشپزخانه بزرگ است؟ نه، کوچک است.
Hast du kein Sofa? — _, ich habe keins.|Nein/Ja/Doch/Nicht|مبل نداری؟ نه، ندارم.
              """, supplement=(6, 4)),
        topic("definite-dative", "مکان ثابت و آرتیکل معرفه در Dativ", "در جابه‌جایی خانه، روی نقشه مشخص می‌کنی هر وسیله کجاست.",
              "Wo? دربارهٔ موقعیت ثابت می‌پرسد. in و auf در این کاربرد با Dativ می‌آیند. der و das به dem و die مؤنث به der تبدیل می‌شود.\nدر جمع از den استفاده کن و معمولاً به اسم -n اضافه کن، مگر شکل جمع خودش به -n یا -s ختم شود. im یعنی in dem.",
              """
Die Lampe steht in _ Küche.|der/die/dem/den|چراغ در آشپزخانه است.
Das Buch liegt auf _ Tisch.|dem/den/der/die|کتاب روی میز است.
Der Sessel steht _ Wohnzimmer.|im/ins/in die/in den|صندلی راحتی در نشیمن است.
Die Kissen liegen auf _ Stühlen.|den/dem/der/die|کوسن‌ها روی صندلی‌ها هستند.
              """, supplement=(6, 2)),
        topic("es-gibt", "معرفی امکانات با es gibt + Akkusativ", "برای دوستت پیام می‌فرستی و امکانات محله را معرفی می‌کنی.",
              "es gibt یعنی «وجود دارد». اسم پس از آن مفعول Akkusativ است: Es gibt einen Park. شکل gibt برای جمع هم ثابت می‌ماند.\nبرای نبودن یک چیز از kein استفاده کن: Es gibt keinen Bahnhof. اگر مکان را اول بیاوری، فعل در جایگاه دوم و es بعد از آن قرار می‌گیرد.",
              """
Hier gibt es _ Park.|einen/einem/einer/eines|اینجا یک پارک است.
Dort gibt es _ Bahnhof.|keinen/keinem/keiner/keines|آنجا ایستگاه قطار نیست.
In der Straße _ es zwei Cafés.|gibt/geben/gibst/gebt|در خیابان دو کافه هست.
Es gibt _ Schule. (unbestimmt)|eine/ein/einen/einem|یک مدرسه هست.
              """, supplement=(6, 1)),
    ),
}
