# معماری وب‌اپ (وضعیت فعلی)

خلاصهٔ معماری فعلی؛ جزئیات قرارداد در `../../docs/DEUTSCH_WEBAPP_REBUILD_SPEC.fa.md`
و تصمیم API/AJAX در `adr/0004-ajax-client-json-api.md` است.

## لایه‌ها

- **Views (thin):** پارس فرم + فراخوانی سرویس + ریدایرکت/رندر. هیچ منطق آموزشی داخل view نیست.
- **Services (command):** همهٔ انتقال وضعیت جلسه در `apps/learning/services.py` — تراکنش + row lock
  روی جلسه + `state_version` بهینه‌گرا. ادعا: idempotency کلید ارسال، یکتایی بازنمایش باز، رد پاسخ کهنه.
- **Grading (pure):** `apps/exercises/grading.py` و `normalization.py` — بدون DB و request، کاملاً
  unit-testable. دسته‌بندی نتیجه + ابعاد جدا (معنی/آرتیکل/املای بزرگ/ترتیب/نوعیت).
- **Reviews:** کارت‌های جهت‌دار (recognition/production) با یکتایی user+target+direction+skill؛
  موتور واقعی FSRS از طریق adapter نسخه‌دار py-fsrs (ADR-0002)؛ apply نتیجهٔ مرور در همان
  تراکنش attempt؛ بردار کارت روی کارت سریالایز و در ReviewEvent لاگ می‌شود.
- **Mistakes:** `apps/mistakes` — ErrorInstance از attempt ارزیابی‌شده مشتق می‌شود (در همان تراکنش
  submit). وضعیت‌ها open → practicing → awaiting_delayed_check → resolved با سیاست نسخه‌دار
  (دو موفقیت مستقل در روزهای جدا، یکی ≥24 ساعت پس از شروع ترمیم). جلسهٔ ترمیم (`mode=remediation`)
  همان آیتم‌های تألیف‌شده را تازه بازنمایی می‌کند.
- **Metrics:** `apps/learning/metrics.py` — همهٔ عددها از ledger بازسازی‌پذیرند (attempts/evaluations/
  events)؛ سنجهٔ بی‌داده با None برمی‌گردد و UI برچسب «دادهٔ کافی نداریم» نشان می‌دهد، نه صفر جعلی.
- **Grammar / Placement:** `apps/grammar` یادداشت‌های گرامر متصل به درس را سرو می‌کند
  (`seed_grammar`)؛ `apps/placement` یک تعیین سطح اختیاری و server-graded است که فقط
  «پیشنهاد شروع» می‌دهد و به SRS/streak/mistakes نمی‌نویسد.
- **Listening / unavailable:** `ExerciseKind.LISTENING_CHOICE` با TTS مرورگر؛ آیتم بدون صدا
  با `mark_unavailable` به `unavailable` می‌رود (خارج از accuracy و SRS) و کاربر گیر نمی‌کند.
- **Speaking:** `apps/speaking` تسک گفتاری و `SpeakingAttempt` را نگه می‌دارد؛ صدا با رضایت
  صریح (`ConsentRecord`) به‌صورت `MediaAsset` خصوصی ذخیره و فقط از مسیر مالک‌محور پخش می‌شود؛
  حذف، فایل و ردیف را پاک می‌کند. بدون ASR هیچ نمرهٔ تلفظی ساخته نمی‌شود.
- **AI (اختیاری):** `apps/ai` یک اتصال مشترک OpenAI-compatible را در `AIConfiguration`
  (کلید Fernet، فقط مدیر) نگه می‌دارد. `client.py` همگام با timeout/محدودیت پاسخ است،
  `prompts.py` داده را delimiter می‌کند، و `services.py` سهمیه/کش/مالکیت را اعمال می‌کند.
  خروجی فقط نمایشی است: هیچ attempt/کارت/خطا/سنجه‌ای از آن ساخته نمی‌شود و روی
  `assessment_item` ارائه نمی‌شود (ADR-0005).
- **مدیریت واژه‌نامه:** `apps/content/services.py` تنها مسیر نوشتن UI است و ردیف نمایشی را
  با Lexeme/Sense/Example/WordForm همگام می‌کند؛ ویرایش Lexeme مشترک را دست نمی‌زند،
  «حذف» در UI پنهان‌سازی است (`is_active`) و history/cards را نگه می‌دارد. import وب
  merge است و command بازسازی کامل را برای نگهداری محتوا نگه می‌دارد.

## لایهٔ CSS

- `static/css/app.css` (منبع Tailwind، ساختاری) و `static/css/redesign.css` (لایهٔ ظاهری،
  مستقیماً بارگذاری می‌شود) دو نقش جدا دارند: توکن‌های ساختاری در app.css و توکن‌های ظاهری
  در redesign.css. متغیرهای تکراری/بی‌استفاده حذف شده‌اند؛ توکن تازه را در یکی از دو لایه
  و با یک نام معنایی اضافه کن. ساخت با `npm run build:css`.

## لایهٔ نمایش، partial و API

- **App shell:** `templates/base.html`، `partials/nav_items.html` و
  `apps/accounts/navigation.py` نوار کناری/بالا/موبایل، `nav_key`، theme و کنترل‌های
  حساب را یکپارچه می‌کنند. `#main` هدف skip-link و فوکوس ناوبری AJAX است.
- **Selectors:** `apps/curriculum/selectors.py`، `apps/reviews/selectors.py` و
  `apps/mistakes/selectors.py` خواندن صفحه/API را قبل از slicing فیلتر و aggregation
  می‌کنند؛ viewها نازک می‌مانند و pagination/filterها بین HTML و API یکسان‌اند.
- **API:** `apps/api/` نسخهٔ 1 را با envelope موفق/خطا، CSRF، authentication و
  method guard ارائه می‌کند. `session_views.py` snapshot امن و HTML تازهٔ runner را
  برمی‌گرداند؛ actionهای مرور/اشتباهات هم از services موجود استفاده می‌کنند.
- **Partials:** هر صفحه یک wrapper و یک `_..._body.html` دارد. `?partial=1` همان body را
  با `title` و `nav_key` در JSON برمی‌گرداند، بنابراین full-page و AJAX از یک قالب استفاده
  می‌کنند.
- **Client:** `static/js/app.js` ناوبری History API، stale-response guard، skeleton،
  toast، فرم‌های عمومی و فرم‌های تخصصی runner را پیاده می‌کند. بدون JavaScript، action و
  method اصلی فرم‌ها همچنان POST + redirect می‌کنند.
- **Runner stages:** `apps/learning/services.py` از kind activity و mode جلسه
  `stage_key`، برچسب فارسی، position/count و فهرست مراحل می‌سازد؛ template تنها این
  metadata را مصرف می‌کند و منطق مرحله در view یا JavaScript تکرار نمی‌شود.

## قواعد ثابت

- پاسخ‌های مرجع (is_correct گزینه‌ها، accepted، require_article) فقط سمت سرور؛ snapshot صفحه هرگز
  شامل آن‌ها نیست (تست `test_snapshot_never_leaks_answer_keys`)؛ hintهای نمایش‌نداده‌شده هم سمت سرور می‌مانند.
- مشاهده («آماده‌ام») فقط `ActivityEvent` است؛ هرگز result/XP/شواهد مستقل نمی‌سازد.
- راهنما (hint) رویداد flow است؛ ارسالِ همراه hint «با کمک» ارزیابی می‌شود و هرگز موفقیت مستقل نیست.
- «نمی‌دانم — نمایش پاسخ» → revealed؛ جریمهٔ غلط ندارد ولی خطا در دفترچه ثبت می‌شود.
- محتوای جلسه در لحظهٔ شروع snapshot می‌شود؛ ویرایش بعدی جلسهٔ فعال را عوض نمی‌کند.
- شافل گزینه‌ها/توکن‌ها در لحظهٔ `present` روی Presentation ثبت و تا پایان آیتم ثابت می‌ماند.
- توکن‌های ترتیب فقط `token_id` و متن را به client می‌فرستند؛ نگاشت canonical index در
  `SessionActivity.payload["token_order_map"]` می‌ماند و ارسال باید یک جایگشت دقیق از
  شناسه‌های opaque باشد. fallback بدون JS Positionهای نمایشی را سرور به همان شناسه‌ها ترجمه می‌کند.
- آیتم بی‌پاسخ در پایان/لغو = `skipped` یا بدون تغییر — هرگز `incorrect`.
- الگوی پاسخ authored: جای خالی فقط بین anchorهای ثابت؛ جای خالی انتهایی تنها با
  `slots == len(segments)` یا `slot_separators` صریح. هر جای خالی کران‌دار است
  (`slot_max_words`/`trailing_max_words`، پیش‌فرض ۳) تا پاسخ بی‌ساختار قبول نشود؛
  الگوی نامعتبر در `validate_curriculum` و builder خطا می‌دهد.
- builder با تغییر prompt/policy/options/hints یک revision جدید منتشر می‌کند و
  revision قدیمی را برای جلسه‌های snapshot‌شده دست‌نخورده نگه می‌دارد؛ اجرای دوبارهٔ
  بدون تغییر هیچ revision نمی‌سازد.
- آزمون پایان درس: آیتم‌های تازهٔ تألیف‌شده (stage=assessment) با سیاست بدون کمک؛ نمرهٔ هر مهارت
  در جمع‌بندی جدا از شمار تمرین‌ها گزارش می‌شود و در SRS/کارت‌ها دخالت نمی‌کند.

## محتوا و builder

محتوای آموزشی به‌صورت دادهٔ نسخه‌دار در `apps/curriculum/content/a1/*` تألیف می‌شود (هر درس یک ماژول با
SPEC dict) و `content/builder.py` کل زنجیرهٔ درس را idempotent می‌سازد: درس → اهداف → واژگان
(lexeme/sense/wordform/example یا phrase) → گفت‌وگو → تمرین‌ها با policy/options/hints/variants.
کلیدهای source تمرین per-lesson هستند (`seed:a1:v1:<slug>:e1`). کل نقشهٔ A1 (۱۲ درس بند 7.2) با
`manage.py seed_a1_curriculum` ساخته می‌شود؛ درس مرجع هم از همین builder می‌گذرد.

## آینده (نقشهٔ مدل داده)

مدل‌های P1/P2 (MediaAsset با owner/visibility، Rubric، ConsentRecord) از الان وجود دارند ولی
مسیر محصولی‌شان در مراحل بعد باز می‌شود؛ دکمهٔ بی‌عملی برای آن‌ها در UI نیست.
