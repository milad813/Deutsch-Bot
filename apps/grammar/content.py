"""Authored A1 grammar notes (spec 14.3)."""

NOTES = [
    {
        "slug": "verb-position",
        "lesson": "stell-dich-vor",
        "order": 10,
        "title_fa": "جایگاه فعل در جمله",
        "summary_fa": "در جملهٔ خبری فعل در جایگاه دوم است؛ در پرسش بله/خیر جایگاه اول.",
        "body_fa": (
            "در جملهٔ خبری آلمانی، فعل صرف‌شده همیشه در جایگاه دوم می‌آید. فاعل می‌تواند قبل یا بعد از فعل باشد، "
            "اما فعل جایگاه دوم را ترک نمی‌کند.\n\n"
            "برای پرسش بله/خیر، فعل به جایگاه اول می‌رود و فاعل بعد از آن می‌آید. این دو الگو را با هم تمرین کن."
        ),
        "examples": [
            {"de": "Ich wohne in Berlin.", "fa": "من در برلین زندگی می‌کنم."},
            {"de": "Wohnst du in Berlin?", "fa": "در برلین زندگی می‌کنی؟"},
            {"de": "Am Montag habe ich Zeit.", "fa": "دوشنبه وقت دارم."},
        ],
    },
    {
        "slug": "haben-sein",
        "lesson": "meine-familie",
        "order": 20,
        "title_fa": "haben و sein در حال ساده",
        "summary_fa": "دو فعل پرکاربرد A1: داشتن و بودن؛ صرف ich/du/er-sie-es را جدا کن.",
        "body_fa": (
            "haben یعنی «داشتن» و sein یعنی «بودن». در فارسی گاهی هر دو با «است» ترجمه می‌شوند، "
            "پس به معنای جمله دقت کن.\n\n"
            "ich habe، du hast، er/sie/es hat — ich bin، du bist، er/sie/es ist. "
            "برای خانواده و شغل بیشتر از haben و sein استفاده می‌کنیم."
        ),
        "examples": [
            {"de": "Ich habe einen Bruder.", "fa": "یک برادر دارم."},
            {"de": "Er ist Lehrer.", "fa": "او معلم است."},
            {"de": "Wir haben zwei Kinder.", "fa": "ما دو فرزند داریم."},
        ],
    },
    {
        "slug": "akkusativ-artikel",
        "lesson": "meine-familie",
        "order": 30,
        "title_fa": "آرتیکل در Akkusativ",
        "summary_fa": "برای مفعول مستقیم، der → den و ein → einen می‌شود؛ die و das تغییر نمی‌کنند.",
        "body_fa": (
            "وقتی اسم مفعول مستقیم جمله است (پس از فعل‌هایی مثل haben، kaufen، möchten)، آرتیکل مذکر تغییر می‌کند: "
            "der به den و ein به einen تبدیل می‌شود.\n\n"
            "آرتیکل مؤنث (die/eine) و خنثی (das/ein) در Akkusativ ثابت می‌مانند. جمع نیز die می‌ماند."
        ),
        "examples": [
            {"de": "Ich habe einen Bruder.", "fa": "یک برادر دارم."},
            {"de": "Ich habe eine Schwester.", "fa": "یک خواهر دارم."},
            {"de": "Ich kaufe den Apfel.", "fa": "سیب را می‌خرم."},
        ],
    },
]
