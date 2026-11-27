# سند پیگیری پیاده‌سازی Deutsch-Bot Webapp

سند مرجع: `docs/DEUTSCH_WEBAPP_REBUILD_SPEC.fa.md` (نسخهٔ 1.0)

## معنی وضعیت‌ها

| وضعیت | معنی |
|---|---|
| planned | هنوز شروع نشده؛ فقط مدل داده در صورت ذکر دیده شده است. |
| in_progress | در حال ساخت؛ رفتارها هنوز کامل و آزموده نیستند. |
| implemented | کد کامل است و تست متناسب پاس شده؛ اگر پوشش واقعی نیست در ستون مدرک ذکر شده. |
| verified | implemented + اجرای موفق تست/بررسی ثبت‌شده در همین سند. |
| deferred | آگاهانه به مرحلهٔ بعد منتقل شده؛ با دلیل. |

قاعدهٔ سند: «implemented» با «verified» یکی نیست. تستی که اجرا نشده یا سرویس خارجی‌ای که امتحان نشده، پاس‌شده اعلام نمی‌شود.

## محیط فعلی پیاده‌سازی

- Python 3.13.0 (خط پایهٔ سند 3.12 بود؛ انتخاب در `docs/adr/0001-stack-baseline.md` ثبت شده)؛ Django **5.2.19** قفل‌شده در `requirements.txt`.
- PostgreSQL 17 و Redis 7 با Docker Compose (`docker-compose.yml`)، پورت میزبان 5433.
- تست‌ها با pytest-django روی PostgreSQL واقعی؛ مدارک اجرا در همین سند ذخیره می‌شود.

## آخرین اجرای ثبت‌شده

| چه چیزی | نتیجه | تاریخ |
|---|---|---|
| `pytest tests/` در ریشهٔ مخزن | **301 passed** (PostgreSQL واقعی، `test_deutsch`) | 2026-11-24 |
| `manage.py check` | بدون مشکل | 2026-11-25 |
| `pytest tests/` (ریشهٔ مخزن، پس از تغییر ساختار و واژه‌نامه) | **306 passed** (PostgreSQL واقعی، `test_deutsch`) | 2026-11-25 |
| `manage.py import_vocabulary_csv --clear-curriculum-vocabulary` | ۸۳۱ واژه در ۱۲ درس وارد شد؛ واژه‌های نمایشی قبلی و ۲۴ کارت مرور وابسته حذف شدند | 2026-11-25 |
| رندر `/vocabulary/`، جست‌وجو و partial | ۲۰۰ با ۸۳۱ واژه؛ دکمه‌های تلفظ و فیلتر فصل | 2026-11-25 |
| `node --check static/js/app.js` | بدون خطا | 2026-11-25 |
| Tailwind production build | موفق؛ خروجی نهایی `static/css/app.min.css` | 2026-11-24 |
| `sh -n deploy/update.sh` | بدون خطا؛ اجرای واقعی deploy انجام نشده | 2026-11-24 |
| `manage.py check --deploy` (production settings) | فقط 2 هشدار مستندشده: HSTS عمداً تا تأیید HTTPS خاموش، کلید dummy تست | 2026-11-12 |
| `scripts/smoke_lesson.py` (کل درس از مسیر HTTP واقعی) | **SMOKE OK** — لاگین تا جمع‌بندی شامل آزمون پایان درس | 2026-11-12 |
| مهاجرت‌ها | مایگریشن‌های مرحلهٔ B (fsrs_state، mistakes، stage، هدف روزانه) روی dev DB اعمال | 2026-11-12 |
| بازبینی بصری و AJAX | ناوبری بدون reload، runner کامل، hint/reveal، review/remediation، تنظیمات/هدف، اقدام اشتباهات، mobile/light/dark و fallback بدون JS در مرورگر واقعی | 2026-11-24 |
| Lighthouse Today — desktop و mobile snapshot | Accessibility / Best Practices / SEO / Agentic Browsing هر چهار **100**؛ ۳۶ audit پاس، ۰ خطا در هر اجرا | 2026-11-24 |
| `scripts/smoke_lesson.py --lesson zahlen-und-buchstabieren` | **SMOKE OK** — درس دوم هم کامل از مسیر HTTP | 2026-11-19 |
| بودجهٔ کوئری | صف مرور/شروع جلسه/weekly_activity با `CaptureQueriesContext` قفل شده | 2026-11-19 |
| قرارداد الگو + validator + بازانتشار builder | **۳۲۴ تست پاس**؛ ۱۰ الگوی همیشه‌غلط و ۴ الگوی دیگر تعمیر شد؛ `validate_curriculum` روی ۱۲ درس OK؛ اجرای دوبارهٔ builder بدون تغییر revision نمی‌سازد و با تغییر، revision تازه منتشر می‌کند | 2026-11-25 |
| سخت‌سازی فاز ۱ (بخشی) | **۳۳۶ تست پاس**؛ `create_account` با `validate_password`؛ تکرار خطا در دفترچه پاسخ/نوع/مرجع را تازه می‌کند؛ `next_check_at` فقط در انتظار بررسی تأخیری ست می‌شود؛ پایان جلسهٔ بی‌پاسخ کارت مرور نمی‌سازد؛ `X-Request-ID` روی همهٔ پاسخ‌ها و خطای API به JSON؛ empty-state واژه‌نامه بدون دستور dev | 2026-11-25 |
| فاز ۲–۴ (بخشی) | **۳۴۹ تست پاس**؛ `VocabularyChapter.lesson` + `sync_vocabulary_lessons` (dry-run/unlink/per-lesson) بانک ۸۳۱ واژه را با نقش review به درس‌ها وصل می‌کند؛ `ensure_cards_for_lesson(limit=)` کارت را تدریجی می‌سازد و `finish` از هدف روزانه استفاده می‌کند؛ `listening_choice` با TTS و برچسب صدای مصنوعی در ۵ درس؛ onboarding با `has_onboarded`، هدف/زمان/منطقه و مسیر رد کردن | 2026-11-25 |
| تکمیل فاز ۳–۴ و صدا | **۳۹۸ تست پاس**؛ تمرین گفتن (`apps/speaking`: ضبط/بازشنوی/حذف/خودارزیابی، رضایت صریح، پخش مالک‌محور، fallback متنی)، `finish(force)` واقعی، skeleton موجود + بنر آفلاین + فوکوس خطای ورود، حذف توکن‌های بی‌استفاده و `npm run build:css` | 2026-11-25 |
| امنیت/گرامر/تعیین‌سطح/PWA | rate-limit ورود و attempt API، بازیابی گذرواژه با ایمیل مدیر، مرجع گرامر (`seed_grammar`)، تعیین سطح اختیاری (`apps/placement`)، CSP/Referrer/Permissions و media، manifest + service worker + صفحهٔ offline، ایندکس‌های ActivityEvent/Attempt، `--dry-run` برای import مخرب | 2026-11-25 |

| مدیریت واژه‌ها + هوش مصنوعی | **418 تست پاس**؛ مدیریت واژه با همگام‌سازی دو لایه، پنهان‌سازی، import پیش‌نمایش/merge و export امن؛ «یاد گرفتم»/تعلیق کارت؛ TTS و خروجی دادهٔ شخصی؛ اتصال مشترک AI رمزنگاری‌شده + تست اتصال؛ explain/writing/ask/drill/roleplay با کش، سهمیه و rate-limit؛ `manage.py check`، migration check، `validate_curriculum` و `node --check` پاک | 2026-11-25 |
| واژه‌نامهٔ Starten Wir A2 | **۱۰۲۳ واژه در ۱۲ درس** از `data/startenA2Final.csv` (استخراج از Lernwortschatz صفحات ۱۵–۲۰۰ کتاب کار و بازبینی صفحه‌به‌صفحه) وارد شد؛ `/vocabulary/?book=starten-wir-a2` و جست‌وجو/فیلتر فصل ۲۰۰؛ ۳۷ تست واژه‌نامه پاس؛ ترجمه‌های فارسی ساده و مثال هم‌سطح A2 برای همهٔ ردیف‌ها | 2026-11-26 |

## الزام‌ها (R01–R20)

| شناسه | حوزه | اولویت | وضعیت | مدرک / توضیح |
|---|---|---|---|---|
| R01 | زیرساخت Django و حساب | P0 | implemented | اسکلت کامل وب‌اپ در ریشهٔ مخزن، PostgreSQL در Docker، User سفارشی UUID با نقش‌ها، ورود/خروج، invite-only بدون ثبت‌نام عمومی، `create_account`. تست: `test_views_access.py` (AC24)؛ audit کامل عملیاتی در مرحلهٔ C ادامه دارد |
| R02 | محتوا و درس | P0 | implemented | **نقشهٔ کامل A1 (۱۲ درس بند 7.2)** با builder داده‌محور (`apps/curriculum/content/`): هر درس ۵–۷ واژه، گفت‌وگو، ۸ تمرین یادگیری با hints، ۴ آیتم آزمون، variants و زنجیرهٔ پیش‌نیاز؛ seed idempotent (`seed_a1_curriculum`). درس مرجع به همین builder مهاجرت شد. **واژه‌نامهٔ مستقل Starten Wir A1** (۸۳۱ واژه در ۱۲ فصل) از CSV با `import_vocabulary_csv` ساخته می‌شود و در `/vocabulary/` قابل مرور و شنیدن است؛ واژه‌های نمایشی قبلی درس‌ها حذف شدند. پنل محتوا/validator → فاز بعدی |
| R03 | جلسه و پاسخ | P0 | verified | Session/Activity/Presentation/Attempt/Evaluation با state machine، idempotency و checkpoint. تست: `test_learning_flow.py` (AC01، AC02، AC09–AC14) |
| R04 | مرور | P0 | verified | ReviewCard جهت‌دار با یکتایی user+target+direction+skill؛ موتور واقعی **py-fsrs 6.3.2** با adapter نسخه‌دار (`apps/reviews/fsrs_adapter.py`)، بردار کارت سریالایز و در ReviewEvent لاگ؛ نگاشت نسخه‌دار نتیجه←رتبه (independent≤Good، wrong=Again). تست: `test_reviews.py` + `test_fsrs.py`. ADR-0002 بازنویسی شد |
| R05 | اشتباهات | P0 | implemented | `apps/mistakes`: ErrorInstance/ErrorCluster مشتق از attempt در همان تراکنش submit؛ وضعیت open→practicing→awaiting_delayed_check→resolved با سیاست نسخه‌دار (2 موفقیت مستقل روزهای جدا، یکی ≥24h)؛ صفحهٔ /mistakes با بایگانی/نادیده/گزارش برچسب نادرست؛ جلسهٔ ترمیم تازه (mode=remediation). تست: `test_mistakes.py` |
| R06 | خواندن، گرامر و شنیدن پایه | P0 | implemented (پخش صدا + شنیدن پایه) | خواندن گفت‌وگو + سؤال فهم، گرامر (بازچینی/تبدیل) در درس‌ها. **شنیدن P0** با `ExerciseKind.LISTENING_CHOICE` و TTS مرورگر در l01/l06/l09/l10/l11: متن آلمانی پیش از پاسخ پنهان است و برچسب «صدای رایانه‌ای» دارد؛ گزینه‌ها فقط معنی فارسی‌اند. فایل صوتی ضبط‌شده، چند گوینده و مسیر unavailable (AC16) مرحلهٔ بعد است |
| R07 | نوشتن | P0/P1 | implemented (P0) | ساخت جملهٔ هدایت‌شده و تکلیف انتقالی با الگو و بازخورد صرف/تکرار نمونه؛ تست `test_grading.py::test_production_*`. تصحیح متن آزاد P1 → مرحلهٔ D |
| R08 | صوت زبان‌آموز | P1 | implemented (بدون ASR) | `apps/speaking`: تسک گفتاری متصل به درس، ضبط با MediaRecorder (≤۹۰s/۱۰MB)، بازشنوی، حذف، خودارزیابی ۱–۵، `ConsentRecord` برای ذخیرهٔ صدا، `MediaAsset` خصوصی و پخش مالک‌محور (`/speaking/attempt/<id>/audio/`). رد میکروفن → پاسخ متنی (AC33). بدون ASR هیچ امتیاز تلفظ خودکاری ساخته نمی‌شود. تست: `test_speaking.py` |
| R09 | مکالمهٔ موقعیتی | P1 | planned | مرحلهٔ D |
| R10 | مکالمهٔ زنده و تلفظ تخصصی | P2 | planned | مرحلهٔ F |
| R11 | داشبورد و هدف روزانه | P0 | implemented | /today (hero هدف، مرور موعددار، اشتباهات باز، زنجیره) + /progress با سنجه‌های بند 16.2 از ledger واقعی: first/all_attempt_accuracy، تفکیک independent/assisted و skipped/unavailable، جدول ۷روز، streak روز محلی تهران؛ کمبود داده → برچسب «دادهٔ کافی نداریم» (AC40). تست: `test_dashboard.py`. heartbeat و retention واقعی → C/D |
| R12 | رابط فارسی/آلمانی و دسترس‌پذیری | P0 | verified | RTL/LTR با isolation (`class="de"` + dir/lang)، فونت Vazirmatn self-host با لایسنس OFL، توکن‌های مرکزی CSS، کیبورد äöüß و کنترل‌های لمسی. رابط صفحه‌ها با JSON API + AJAX و fallback POST+redirect بدون JavaScript کار می‌کند. Lighthouse Today در desktop/mobile هر چهار دسته ۱۰۰ و ۰ audit خطا؛ تست‌های AC30/AC39، AJAX، partial، runner و مرورگر واقعی. دستگاه واقعی Android/Safari هنوز آزموده نشده است |
| R13 | PWA پایه | P0 | implemented | `static/manifest.webmanifest`، service worker (app-shell cache-first، `/api/` network-first)، `static/offline.html` و ثبت SW فقط در non-DEBUG. تست: `test_pwa.py`. نصب واقعی روی دستگاه Android/Safari هنوز آزموده نشده است |
| R14 | بستهٔ درس آفلاین و همگام‌سازی | P1 | planned | مرحلهٔ E |
| R15 | تلگرام | P1 | removed | ربات تلگرام به درخواست صاحب پروژه در ۲۰۲۶-۱۱-۲۵ کاملاً حذف شد؛ نسخهٔ فعلی فقط وب‌اپ است. بازگشت احتمالی فقط به‌صورت adapter اختیاری طبق بند ۱۹ سند |
| R16 | پنل محتوا | P0 | implemented (بخشی) | `/vocabulary/manage/` برای نقش‌های محتوایی: افزودن/ویرایش/پنهان‌کردن با همگام‌سازی `VocabularyEntry` + `Lexeme/Sense/Example/WordForm` و لینک مرور؛ import CSV با پیش‌نمایش ردیف‌به‌ردیف/merge و export با محافظت فرمول. چرخهٔ انتشار/بازبینی رسمی و validator UI مرحلهٔ بعد است. تست: `test_vocabulary_manage.py` |
| R17 | پنل مدرس و کلاس | P2 | planned | مرحلهٔ F |
| R18 | مهاجرت قدیمی | P0 | planned | ابزار dry-run مرحلهٔ C؛ اجرای واقعی فقط با داده و اختیار |
| R19 | امنیت و عملیات | P0 | in_progress | ownership در HTML/API (AC24)، CSRF/SameSite/HttpOnly، پنهان‌ماندن کلید پاسخ و canonical index توکن‌های ترتیب، idempotency و بازیابی race شروع جلسه. **rate-limit ورود (lockout) و attempt API**، `X-Request-ID` + خطای JSON برای `/api/`، CSP/Referrer-Policy/Permissions-Policy، مسیر media و اعتبارسنجی رمز `create_account` اضافه شد. backup/restore واقعی سرور و monitoring هنوز انجام نشده‌اند. **اتصال AI اختیاری**: کلید Fernet-رمزنگاری‌شده، ماسک در UI، سهمیهٔ روزانه، rate-limit، timeout و کش؛ هیچ کلیدی در JS/لاگ نیست |
| R20 | ارزیابی آموزشی | P0/P1 | implemented (P0/P1) | آزمون پایان درس: آیتم‌های تازهٔ تألیف‌شده (LessonExercise.stage=assessment، 4 آیتم در درس مرجع)، بدون hint/reveal، نمرهٔ هر مهارت جدا از تمرین‌ها در جمع‌بندی. **تعیین سطح اختیاری** (`apps/placement`): ۱۰ آیتم گزینه‌ای از درس‌ها، نمره‌گذاری سمت سرور و پیشنهاد شروع (نه گواهی CEFR). تست: `test_learning_flow.py` + `test_placement.py` |

## سناریوهای پذیرش (AC01–AC40)

| شناسه | سناریو | وضعیت | مدرک |
|---|---|---|---|
| AC01 | کاربر جدید بدون کلید LLM — درس نمونه، پاسخ قطعی و مرور کار می‌کنند | verified | `test_learning_flow.py::test_ac01_full_lesson_without_llm` + `test_reviews.py` + smoke HTTP واقعی |
| AC02 | تأیید دیدن واژه — observation ثبت؛ independent success و mastery ثبت نمی‌شود | verified | `test_learning_flow.py::test_ac02_observation_is_not_a_correct_answer` |
| AC03 | پاسخ درست گزینه‌ای — state تولیدی/آرتیکل مستقل عقب نمی‌رود | implemented | کارت‌ها per-direction یکتا هستند و نتیجهٔ یک کارت فقط همان کارت را زمان‌بندی مجدد می‌کند (`apply_result` روی card واحد)؛ تست ساختاری در `test_reviews.py` |
| AC04 | استفاده از hint — assisted ثبت | verified | UI hint در همهٔ انواع تمرین (رویداد flow + شمارنده روی activity)، ارسال همراه hint → assisted. تست: `test_hints_reveal.py` + `test_grading.py` |
| AC05 | انتخاب نمایش پاسخ — revealed؛ مجازات غلط نمی‌گیرد | verified | دکمهٔ «نمی‌دانم — نمایش پاسخ»؛ پاسخ خالی + reveal → REVEALED (هرگز incorrect). تست: `test_hints_reveal.py::test_reveal_with_empty_answer_is_revealed_not_incorrect` |
| AC06 | پاسخ غلط — بازخورد مشخص، error instance و ترمیم | verified | ErrorInstance با نوع خطا (معنی/آرتیکل/املای بزرگ/ترتیب/صرف جدا)، پاسخ کاربر، صورت مرجع و توضیح. تست: `test_mistakes.py` |
| AC07 | درست‌زدن فوری بعد از خطا — resolved نمی‌شود | verified | موفقیت فوری فقط remediation را شروع می‌کند (practicing). تست: `test_mistakes.py::test_immediate_correct_after_error_only_starts_practicing` |
| AC08 | دو پاسخ مستقل با تأخیر — resolved می‌شود | verified | 2 موفقیت در روزهای محلی جدا + ≥24h پس از شروع ترمیم → resolved؛ تکرار هم‌روز شمارنده را باد نمی‌دهد. تست: `test_two_delayed_independent_successes_resolve` |
| AC09 | دوبار submit همان payload — یک attempt و پاسخ قبلی | verified | `test_ac09_duplicate_submit_returns_original` + idempotent finish |
| AC10 | همان id با payload متفاوت — conflict؛ دادهٔ قبلی محفوظ | verified | `test_ac10_same_key_different_payload_conflicts` |
| AC11 | submit در دو تب برای presentation یکسان — تنها یک پاسخ معتبر | verified | partial unique `unique_open_presentation_per_activity` + `test_ac11_two_tabs_same_presentation_single_valid_answer` |
| AC12 | پاسخ مربوط به presentation قبلی — رد بدون تغییر آمار | verified | `test_ac12_stale_presentation_and_old_order_rejected` |
| AC13 | refresh/بستن مرورگر — checkpoint و بازخورد بازیابی می‌شوند | verified | `test_ac13_refresh_restores_checkpoint_and_feedback` (GET بدون mutation) + snapshot سرور |
| AC14 | لغو وسط جلسه — کار محفوظ؛ آیتم‌های نداده غلط نمی‌شوند | verified | `test_ac14_cancel_preserves_done_work_and_never_grades_unanswered` + `test_finish_force_marks_unanswered_skipped` |
| AC15 | تمام پاسخ‌ها غلط/تنها یک واژه — پایان معنادار | implemented | پایان اجباری با skipped + گزارش آزمون جدا. تست: `test_finish_force_marks_unanswered_skipped` + smoke |
| AC16 | صدا موجود نیست — unavailable، جایگزین، بدون افت SRS | planned | مرحلهٔ B (مسیر unavailable در مدل/سرویس آماده) |
| AC17 | hint و ادامهٔ مکرر — فاصله و XP مصنوعی بالا نمی‌رود | implemented | assisted → Hard در نگاشت FSRS (موعدها باد نمی‌کنند)، XP اصلاً وجود ندارد، تکرار هم‌روز موفقیت در ترمیم شمرده نمی‌شود. تست: `test_fsrs.py` + `test_mistakes.py` |
| AC18 | midnight تهران و timezone — روز/streak طبق policy | implemented | streak بر اساس روز محلی (Asia/Tehran) و فعالیت آموزشی واقعی؛ امروزِ بی‌فعالیت زنجیرهٔ دیروز را قطع نمی‌کند. تست: `test_dashboard.py::test_streak_*` |
| AC19 | capitalization و ä/ö/ü/ß — مطابق answer policy | implemented | `test_typed_recall_lowercase_noun_soft_error`، `test_umlaut_substitution_not_auto_accepted`، تست‌های نرمال‌سازی |
| AC20 | sein/bin و fahren/fährt — تألیف‌شده، نه regex | implemented | مکانیزم accepted/require_article تألیف‌شده در grading؛ تمرین‌های ویژهٔ آن مرحلهٔ B |
| AC21 | مترادف/چند جواب معتبر — پذیرش؛ سؤال مبهم منتشر نمی‌شود | implemented (کلاینت) | accepted variants در policy؛ validator انتشار مرحلهٔ B |
| AC22 | AI timeout/429/JSON خراب | implemented | کلاینت AI خطاهای 401/404/429/5xx/timeout/JSON خراب را به کد پیام فارسی نگاشت می‌کند و ۵۰۰ نمی‌سازد؛ تست با transport جعلی در `test_ai.py` |
| AC23 | متن کاربر حاوی دستور به مدل | implemented | system prompt ثابت + delimiter `<<<CONTEXT>>>`/`<<<QUESTION>>>` + محدودیت طول + بدون ابزار/URL + رندر متنی خروجی؛ تست injection/طول در `test_ai.py` |
| AC24 | URL کاربر دیگر — رد، بدون افشا | verified | `test_views_access.py` (GET 404، POST رد، anonymous → login) |
| AC25 | logout و حساب دوم — دادهٔ حساب اول دیده نمی‌شود | planned | مرحلهٔ E |
| AC26 | اجرای دوبارهٔ import — شمار مقصد ثابت | planned | مرحلهٔ C |
| AC27 | تغییر محتوای سؤال حین جلسه — revision اصلی | implemented | snapshot محتوا در شروع جلسه + revision match در submit (`test_ac12`) |
| AC28 | کارت قدیمی — «آموخته» بدون evidence گزارش نمی‌شود | planned | مرحلهٔ B |
| AC29 | backup و restore | planned | اسکریپت backup دیتابیس/رسانه و راهنمای restore آماده و با fixture آزموده شد؛ restore واقعی در محیط جدا اجرا نشده و هنوز verified نیست |
| AC30 | کیبورد موبایل و RTL/LTR — قابل استفاده | verified | `test_ac30_german_answer_input_is_ltr_with_umlaut_keys` (dir=ltr، lang=de، کلیدهای äöüß)؛ تست دستگاه واقعی Android/Safari مرحلهٔ C |
| AC31 | قطع اینترنت و sync — بدون تکرار | planned | مرحلهٔ E |
| AC32 | event قدیمی پس از مرور دستگاه دیگر | planned | مرحلهٔ E |
| AC33 | رد مجوز میکروفون — پاسخ تایپی جایگزین | implemented | فرم گفتن بدون فایل صوتی، پاسخ متنی را می‌پذیرد؛ تست `test_speaking.py::test_typed_fallback_creates_attempt_without_audio` |
| AC34 | ASR اشتباه — برچسب‌دار | planned | ASR وجود ندارد؛ ادعای رونویس/امتیاز تلفظ نمی‌شود |
| AC35 | worker/job تکراری — duplicate-safe | planned | مرحلهٔ D |
| AC36 | یادآوری تکراری و blocked user | planned | مرحلهٔ E |
| AC37 | سؤال با کلید/رسانهٔ خراب — از امتیازدهی کنار می‌رود | implemented | `is_suspended` revision و `_published_revision` در ساخت جلسه؛ validator کامل مرحلهٔ B |
| AC38 | حذف صوت/account — retention policy | implemented (audio) | حذف هر ضبط، فایل `MediaAsset` و ردیف را پاک می‌کند (`speaking:delete` + تست)؛ حذف کامل حساب و purge خودکار طبق retention همچنان planned |
| AC39 | خواندن آلمانی با معنی فارسی و اعداد — جهت درست | verified | `test_ac39_german_dialog_isolated_from_persian_flow` + `class="de"` isolation در همهٔ قالب‌ها |
| AC40 | دادهٔ سنجه کم — برچسب کمبود داده، نه 0 جعلی | implemented | accuracy/breakdown بدون داده → None؛ UI «دادهٔ کافی نداریم»؛ retention تا فعال‌شدن probe مستقل صادقانه غیرقابل‌دسترس است. تست: `test_progress_page_labels_missing_data` |

## تاریخچهٔ به‌روزرسانی

| تاریخ | تغییر |
|---|---|
| 2026-11-25 | **مدیریت واژه‌ها، تنظیمات و هوش مصنوعی اختیاری**: ویرایش/افزودن/پنهان‌سازی واژه با همگام‌سازی Lexeme/Sense، import پیش‌نمایش/merge، export امن، «یاد گرفتم»/تعلیق کارت، TTS، خروجی دادهٔ شخصی، و اتصال مشترک AI رمزنگاری‌شده با explain/writing/ask/drill/roleplay. **۴۱۸ تست پاس**؛ هیچ مسیر یادگیری به AI وابسته نیست. |
| 2026-11-24 | **بازطراحی API + AJAX و UI/UX تکمیل شد**: صفحه‌ها و runner با JSON API/partial بدون reload کار می‌کنند و fallback بدون JavaScript حفظ شد؛ Today/courses/lesson/progress/reviews/mistakes/settings بازطراحی شدند. امنیت توکن‌های ترتیب، resume/race ترمیم و backup مسیر رسانه اصلاح شد. **۳۰۱ تست پاس**، Django/JS/CSS/shell check موفق، Lighthouse Today روی desktop/mobile هر چهار دسته ۱۰۰. deploy اجرا نشد و منتظر تأیید صریح + backup واقعی است. |
| 2026-11-11 | ایجاد سند؛ همهٔ موارد planned؛ گیت‌های مرحلهٔ A به in_progress. |
| 2026-11-19 | **دورهٔ کیفیت سه‌منظوره (جنگو/UI-UX/مدرس) اجرا شد**: امنیت (open redirect، timezone تهران با middleware، race جلسه‌ها با قید یکتایی، idempotency race، 500→4xx، نشتی prompt.tokens بسته شد)، کارایی (N+1ها، bulk_create/update، بودجهٔ کوئری با تست)، a11y/dark (contrast، token widget با ارسال غیرفعال، فوکوس بازخورد، 44px، تاریخ جلالی، فرم‌ها)، آموزشی (variants برای ترمیم با صورت تازه، مرور cloze در بافت، تمرین آرتیکل/صرف، پیشنهاد مرور مهارت ضعیف) و **۱۲ درس کامل A1** با builder جدید. 111 تست، smoke دو درس OK. |
| 2026-11-12 | **مرحلهٔ B تکمیل شد**: موتور واقعی FSRS (py-fsrs 6.3.2، ADR-0002 بازنویسی)، دفترچهٔ اشتباهات کامل با ترمیم (AC06–AC08)، UI و جریان hint/reveal (AC04/AC05/AC17)، آزمون پایان درس با آیتم تازه (AC15)، داشبورد /progress با سنجه‌های واقعی و streak تهران (AC18/AC40)، بازطراحی مدرن UI با dark mode و ناوبری موبایل. 83 تست پاس، SMOKE OK، بازبینی بصری روشن/تاریک. باقی: صوت/شنیدن (D)، heartbeat دقیق وقت فعال و retention واقعی (C/D)، PWA/مهاجرت/پشتیبان (C)، Playwright audit (C). |
| 2026-11-11 | **مرحلهٔ A تکمیل شد**: برش عمودی درس مرجع، 49 تست پاس (PostgreSQL واقعی)، smoke HTTP موفق. وضعیت R01–R04، R06، R07، R12 و ACهای گیت به implemented/verified با مدرک. محدودیت‌ها: شنیدن صوتی، hint/reveal در UI، داشبورد کامل، FSRS واقعی، Playwright و audit دسترس‌پذیری → مراحل بعدی. |
