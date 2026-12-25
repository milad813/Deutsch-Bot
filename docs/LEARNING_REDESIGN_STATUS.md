# وضعیت بازطراحی یادگیری (LEARNING_REDESIGN_STATUS)

> این سند پس از هر فاز به‌روزرسانی می‌شود. مبنای کار: `docs/DEEPSEEK_LEARNING_ROADMAP.md`.

## خلاصهٔ اجرایی

- فاز ۰: تکمیل شد (تست رگرسیون + توقف اعلام «کامل» بر اساس پوشش فعالیت).
- فاز ۱: در حال اجرا — هستهٔ سیاست در `apps/learning/course_progress.py`.
- سطوح A1/A2/B1، تمام ۳۶ درس و کل واژگان دست‌نخورده باقی مانده است.
- هیچ deploy، push، reset، stash یا حذف کار محلی انجام نشده است.

## Baseline

- تاریخ: 2026-12-24 (Asia/Tehran)
- HEAD: `5af3a21` + تغییرات ذخیره‌نشدهٔ مالک (۴۸ فایل tracked/untracked پیش از شروع؛ جزئیات با `git status`).
- دیتابیس تست: PostgreSQL محلی روی 127.0.0.1:5433 (docker compose service `db`؛ برای تست‌ها ساخته شد `test_<NAME>`، دیتابیس توسعه لمس نشد).
- `manage.py check --settings=config.settings.test`: بدون خطا.
- Baseline `pytest tests/test_a1_course.py -x -q`: ۱۷ passed (پیش از تغییرات این نشست).

## استقرار روی سرور (2026-12-24)

- درخواست صریح مالک: «روی سرور آپدیتش کن».
- سرور: `garage-vps` → `~/deutsch/repo` (بدون git؛ کپی فایل‌ها).
- ۷۴ فایل تغییرِ همین نشست/مالک (شامل تغییرات ازپیش‌موجود tracked و untracked) با tarball منتقل شد؛
  فایل‌های `.env`، media، staticfiles، node_modules و `.venv` دست‌نخورده.
- بکاپ پیش از استقرار: `~/deutsch/backup-before-learning-redesign-20261224.sql.gz` (pg_dump، 4.5MB، gzip سالم)
  + `~/deutsch/learning-redesign-20261224/previous-source.tar.gz` (فایل‌های بازنویسی‌شده).
- ایمیج قبلی با تگ `deutsch-app:before-learning-redesign-20261224` نگه داشته شد؛ اسکریپت
  `server_deploy_learning.sh` در صورت خطا rollback خودکار دارد.
- `docker compose build web` + `manage.py check` + `migrate --check` → OK؛ هیچ migration جدیدی
  لازم نبود. فقط سرویس web با `--no-deps --force-recreate` بازسازی شد؛ db/gateway بدون تغییر.
- بررسی پس از استقرار: `/healthz/` → 200، صفحهٔ اصلی → 200، `pilot_content.validate_content() == []`،
  `course-progress-v1` داخل کانتینر بارگذاری شد؛ `docker compose ps` → web healthy، db healthy.
- rollback: `docker tag deutsch-app:before-learning-redesign-20261224 deutsch-app:local` و
  بازگردانی `previous-source.tar.gz` سپس `docker compose up -d --no-deps --force-recreate web`.

## فاز ۰ — رگرسیون و حفاظت از رفتار موجود

### تست‌های افزوده
- `tests/test_learning_redesign_phase0.py::test_all_wrong_coverage_is_activity_not_achievement`
  - با fixture واقعی `roadmap_a1` (۱۲ درس + `import_vocabulary_csv`)، ۶۴ واژهٔ درس ۱ و ۴ موضوع گرامری.
  - همهٔ آیتم‌ها از سرویس‌های عمومی (`present_activity`, `submit_attempt`, `advance`,
    `observe_activity`, `finish`) با گزینهٔ غلط پاسخ داده می‌شوند؛ هیچ ردیفی مستقیماً به‌روزرسانی نمی‌شود.
  - قبل از تغییر: در خط `study["done"] is False` شکست می‌خورد (`done=True` با ۶۴/۶۴ نیازمند مرور).

### تغییرات فاز ۰
- `apps/learning/a1_course.py`: `study["done"]` دیگر از پوشش محاسبه نمی‌شود؛ `coverage_complete`،
  `legacy_coverage_only=True`، `checkpoint_achieved=False`، `needs_support`، `policy_version` اضافه شد.
- `templates/curriculum/_a1_path.html`, `_a1_lesson.html`: برچسب‌های «یادگرفته/کامل» به
  «واژه‌های تمرین‌شده»، «پاسخ درست بدون راهنما»، «نیازمند مرور»، «سنجش درس انجام شد» تغییر کردند.
- `apps/learning/summary_navigation.py`: وقتی پوشش کامل ولی نیاز مرور هست، primary به
  recovery (`vocab-repair`) می‌رود.
- `apps/curriculum/views.py` + `templates/curriculum/_today_body.html`: Today یک اقدام
  recovery قابل‌تاپ نمایش می‌دهد (بدون متوقف‌کردن ناوبری دستی).
- `tests/test_a1_course.py:319`: رشتهٔ قدیمی «واژه‌های یادگرفته» به برچسب جدید
  «پاسخ درست بدون راهنما» به‌روزرسانی شد (تست برای برچسب قدیمی بود نه رفتار؛ رفتار در تست فاز ۰ پوشش داده شد).
- `tests/test_learning_redesign_phase0.py`: تست رگرسیون جدید.

### مصرف‌کنندگان `done` / وضعیت (تحقیق فاز ۰)
- `apps/learning/a1_course.py` (تعریف `study` و `progress`) — منبع قدیمی.
- `apps/curriculum/views.py`: `today` (pending + a1_today)، `_path_page` (a1_completed/a1_all).
- `apps/curriculum/a1_views.py`: `lesson_context` (completed/running/quiz ready).
- `apps/curriculum/selectors.py`: `starten_exam_available` شاخهٔ progress.
- `apps/learning/completion.py`: خلاصهٔ پایان جلسه (`a1_quiz`).
- `apps/learning/summary_navigation.py`: اقدام بعدی از summary.
- `templates/curriculum/_a1_path.html`, `_a1_lesson.html`, `_today_body.html`.
- تلاش‌ها: `Attempt` + `AttemptEvaluation` (غیرقابل‌تغییر) و `Presentation` (شناسهٔ بازنمایش).

### نتیجه‌ها (فاز ۰)
- `pytest tests/test_learning_redesign_phase0.py -x -q`: قبل از اصلاح FAIL (`done=True`)، بعد PASS.
- `pytest tests/test_a1_course.py tests/test_a1_map.py -q`: پس از به‌روزرسانی برچسب در تست
  (اجرا مجدد در پایان فاز ۱ ثبت می‌شود).
- Screenshot 360×800/390×844: ابزار مرورگر در این محیط فعال نبود؛ تأیید شد انجام نشده
  (به‌عنوان check ناموجود ثبت می‌شود). Query count پایهٔ Today/map ثبت نشده؛ در فاز ۷ اندازه‌گیری می‌شود.

### محدودیت‌های شناخته‌شده
- برای محتوای قدیمی (بدون checkpoint تألیفی) «تسلط» اعلام نمی‌شود و `done=False` می‌ماند —
  این عمدی است تا فاز ۲/۶ checkpoint واقعی اضافه شود.
- `starten_exam_available` شاخهٔ progress پس از این تغییر برای کاربران قبلی که فقط پوشش
  کامل داشتند دیگر exam را از این شاخه باز نمی‌کند (باید در فاز ۱ با شاخهٔ مجوز صریح/آرشیو
  بازبینی شود؛ regression test مربوطه اضافه می‌شود).

### rollback
- `git diff -- apps/learning/a1_course.py apps/learning/summary_navigation.py templates/curriculum/_a1_path.html templates/curriculum/_a1_lesson.html templates/curriculum/_today_body.html apps/curriculum/views.py tests/test_a1_course.py tests/test_learning_redesign_phase0.py`
  را برگردانید (هیچ migration یا دادهٔ ذخیره‌شده‌ای در فاز ۰ تغییر نکرد).

### گام بعدی دقیق
- فاز ۱: تکمیل `course_progress.py` (adapter، migration افزایشی برای provenance خوانا)
  و تست‌های سیاست: all wrong, mixed, assisted-only, skip/reveal, immediate repair,
  repeated contexts, missing evidence, 2/4 vs 3/4, full success, delayed failure,
  switched level, previously unlocked accounts.

## فاز ۱ — جداسازی فعالیت، دستیابی و نگهداری

### فایل‌های تغییرکرده تا این لحظه
- `apps/learning/course_progress.py` (جدید): سیاست نسخه‌دار `course-progress-v1` با
  توابع خالص `evaluate_checkpoint`, `objective_state`, `summarize`, `first_responses`,
  `ProgressPolicy` و adapter دسته‌ای `lesson_evidence`, `evidence_from_attempt`.
- `apps/learning/a1_course.py`: `progress` سازگاری باقی می‌ماند و فیلدهای جدید را عرضه می‌کند.

### تصمیم‌های خط‌مشی (pilot defaults)
- `checkpoint_size=4`, `min_correct=3`, `min_contexts=2`, `require_transfer=True`.
- checkpoint با پاسخ کمتر از ۴ یا دارای skipped/unavailable: `complete=False`، هرگز pass.
- `correct_assisted`، reveal، skip، unavailable هرگز موفقیت مستقل حساب نمی‌شوند.
- پاسخ مستقل = اولین پاسخ برای `presentation` با `result=correct_independent` و بدون
  هیچ help flag؛ repair جایگزین نتیجهٔ checkpoint نمی‌شود.
- پنجره‌های تأخیری: [24h,72h) و [168h,240h) UTC از اولین checkpoint قبول‌شده.

### تست‌ها (تا این لحظه)
- `pytest tests/test_learning_redesign_phase0.py -x -q`: PASS.

### گام بعدی دقیق
- افزودن تست‌های سیاست فاز ۱ و migration افزایشی provenance (فیلدها/جداول لازم)،
  اتصال checkpoint pilot در فاز ۲.

## فاز ۲ — پایلوت موبایل A1 درس ۱

### وضعیت: implemented + locally verified (در حال تکمیل جزئیات)

- پرچم درس: `apps/learning/pilot.py` — `PILOT_LESSONS = {("A1", 1): "a1-l1-meeting-classmate"}` و
  `ENABLED_LESSONS`؛ فقط درس ۱ سطح A1 فعال است؛ سایر درس‌ها روی مسیر قدیمی می‌مانند.
- محتوا: `apps/learning/pilot_content.py` — ۱۵ کارت آموزشی (گفت‌وگوی ۳ نوبتی + الگوهای heißen/aus/in/wo/woher
  + پاسخ‌ها + اختیاری علاقه)، ۱۱ تمرین چهارگزینه‌ای (۱ اختیاری)، سنجش اولیه ۱۲ سؤالی (۴ سؤال برای هر هدف،
  ۴ بافت متفاوت، ۱ سؤال انتقال تازه برای هر هدف)، سنجش جبرانی ۱۲ سؤالی کاملاً تازه، ۳ سؤال probe یک‌روزه و
  ۳ سؤال probe هفت‌روزه. `validate_content()` کیفیت چهار گزینه/یک پاسخ/توضیح فارسی هر گزینه را کنترل می‌کند.
- جریان: `apps/learning/pilot_flow.py` — `start`, `publish_task`, `progress_snapshot`, `summary`, `attach_summary`.
  همهٔ جلسه‌ها از طریق `SessionActivity`/`Attempt`/`AttemptEvaluation`/`Presentation` ثبت می‌شوند؛
  متادیتای سنجش در `payload["checkpoint_meta"]` (سمت سرور، بدون ارسال به کلاینت) قرار می‌گیرد.
- API: مسیرهای `curriculum:pilot_start` و `curriculum:pilot_report`؛ همهٔ دکمه‌ها POST + CSRF با fallback بدون JS.
- UI: بخش پایلوت در `_a1_lesson.html`؛ رندر کارت‌های پایلوت در `partials/observation.html`؛ گزارش
  `_pilot_report.html`؛ Today action (`a1_today.pilot`)، summary پایلوت در `partials/summary.html`.
- سیاست `needs_support` اصلاح شد: فقط شکست checkpoint یا شکست تأخیری، نه صرفاً یک اشتباه تمرین.

### تست‌های فاز ۲
`tests/test_pilot_lesson1.py`: دروازه‌های محتوا، حلقهٔ تمرین tap-only و resume، سنجش همه‌غلط →
recovery با آیتم‌های تازه → قبولی، یادگیرندهٔ قوی → قبولی + probe یک‌روزه، خلاصه و ناوبری.
همه pass شدند همراه با تست‌های فاز ۰/۱ و `test_a1_course.py`, `test_a1_map.py`, `test_a1_exam.py`.

### محدودیت‌های شناخته‌شده فاز ۲
- بازبینی انسانی معنایی آلمانی/فارسی و تست یادگیرندهٔ واقعی انجام نشده (pending).
- تست مرورگر واقعی/دستگاه فیزیکی انجام نشده؛ فقط Django test client.
- گفت‌وگوی encounter سؤال درک با ۴ گزینه دارد و پاسخ‌دادنش نمره ثبت نمی‌کند.

## فاز ۳ — تمرین تطبیقی و یک سیاست اقدام بعدی

### آنچه پیاده شد
- `apps/learning/next_action.py`: تک‌حل‌کنندهٔ اقدام بعدی `NextAction(action, target, reason,
  user_label, fallback)`؛ اولویت: جلسهٔ باز → بازیابی هدفمند → مرور/یادآوری موعددار →
  هدف هسته‌ای تمام‌نشده/تمرین → سنجش تازه → درس بعدی؛ آخرین درس → نمونه‌آزمون (نه قبولی جعلی).
  مسیر قدیمی (بدون checkpoint) اقدامات legacy (vocab-repair/درس بعدی) را حفظ می‌کند.
- `apps/curriculum/views.py::resolve_today_action` + Today HTML و API `next_action` از یک
  resolver استفاده می‌کنند؛ lesson context هم `pilot` action دارد؛ summary از
  `pilot_flow.summary` استفاده می‌کند. دکمهٔ «ادامه به درس بعد» بدون ثبت قبولی اضافه شد.
- پذیرش placement: `accepted_unit` در resolver؛ جلسهٔ باز قدیمی‌تر از placement پیشنهاد
  درس تعیین سطح را می‌دهد با توضیح (بدون بازگشت خاموش به درس ۱).
- `apps/learning/vocabulary_roles.py`: نقش هر واژه (هسته‌ای/پشتیبان فهم/گسترش) از
  `LessonVocabulary.role` (authored) یا طبقه‌بندی خودکار با علامت `authored=False`؛
  `choose_round` (۸ تعامل، ۳ هدف جدید، سهمیهٔ رزرو برای پیشرفت، پایان زودهنگام) و ترتیب
  فاصله‌دار با `min_gap=2`. هیچ واژه‌ای حذف نمی‌شود؛ ارزش‌های state قبلی و واژه‌نامه دست‌نخورده.

### تست‌های فاز ۳
`tests/test_next_action.py`: wrong-only → recovery، جلسهٔ باز → resume، due review قبل از
درس جدید، قوی → سنجش/یادآوری، عدم نشت بین سطح‌ها، پذیرش placement، هم‌خوانی Today با
lesson detail، درس آخر → نمونه‌آزمون. همه PASS.

### محدودیت‌ها / گام‌های بعدی فاز ۳
- `choose_round` هنوز به مسیر مسیر-واژگان پایلوت وصل نشده (تمرین ثابت ۱۱ سوالی)؛ اتصال
  گام بعدی است.
- فاز ۴: اتصال گزارش retention به UI/API و بهبود مسیر گزارش.

## فاز ۴ — مرور، حفظ و گزارش

### آنچه پیاده شد
- `apps/learning/course_progress.py`: پنجره‌های تأخیری [24h,72h) و [168h,240h) UTC از اولین
  سنجش قبول‌شده؛ `_delayed` شمارش eligible/successes/due/missed/assisted/unavailable/late/pending؛
  `first_responses` برای حذف پاسخ‌های تکراری بر اساس presentation؛ پاسخ assistance هرگز
  وارد eligible نمی‌شود؛ repair نتیجهٔ probe را عوض نمی‌کند.
- `apps/learning/metrics.retention(user, days)` حالا از پاسخ‌های واقعی probe برای درس پایلوت
  می‌آید؛ بدون داده `None` (برچسب «دادهٔ کافی نداریم» در UI حفظ شده). FSRS دست‌نخورده و
  جدا از retention اندازه‌گیری‌شده است.
- `templates/curriculum/_progress_body.html`: نمایش «x درست از y سوال واجد شرایط · z موعددار»
  با برچسب صریح «نه پیش‌بینی FSRS». `templates/curriculum/_pilot_report.html` گزارش
  اهداف (هدف‌ها، سنجش، یادآوری‌ها، دادهٔ کافی نداریم) را نشان می‌دهد.

### تست‌ها
`tests/test_retention_reporting.py`: مرزهای دقیق پنجره (۲۴، ۷۲، ۱۶۸ ساعت)، تغییر timezone،
موفقیت تأخیری معتبر، probe موعددار/گذشته، خطای تأخیری + ترمیم (حفظ تاریخ و نیاز پشتیبانی)،
تکرار تکراری، بدون داده، assisted. همه PASS. `tests/test_dashboard.py` هم PASS.
- سایر تست‌های مرتبط: `test_pilot_lesson1.py` (گزارش pilot + delayed) و `test_course_progress_policy.py`.

### محدودیت‌ها
- FSRS/ReviewCard همچنان به‌عنوان زمان‌بند due عمل می‌کند؛ probe جدا از تمرین است اما
  «کنترل‌شده» نیست (محدودیت اعلام‌شده در UI).
- گزارش retention فعلاً فقط درس پایلوت A1 را می‌بیند.

## فاز ۵ — رابط موبایل، آفلاین و دسترس‌پذیری

### آنچه پیاده شد / بررسی شد
- گزینه‌های چهارگزینه‌ای پایلوت با کلاس `a1-options`/`a1-option` (تمام‌عرض، min-height 48px،
  `touch-action: manipulation`، focus visible، wrap بدون کلیپ) رندر می‌شوند؛ CSS جدید در
  `static/css/app.css` و `app.min.css` بازتولید شد (`npm run build:css`).
- `tests/test_pilot_offline_safety.py`: کلید پاسخ سنجش در HTML/JSON پیش از پاسخ نیست؛
  `vocabulary_round` برای سنجش پایلوت None است (بستهٔ آفلاین فقط تمرین با کلید محلی دارد).
  چهار گزینه و توضیح فارسی خطای گزینه ثبت می‌شود.
- بدون JS: فرم‌های POST + CSRF + redirect مسیر پایلوت کار می‌کنند (تست‌های Django client
  بدون JS اجرا شدند). میکروفون/ضبط/ورودی متنی در پایلوت وجود ندارد.
- `node --check static/js/app.js` بدون خطا؛ تست‌های `test_runner_template.py`,
  `test_runner_hooks.py`, `test_pwa.py`, `test_ui_foundation.py`, `test_dashboard.py` PASS.
- CSS/JS سرویس‌ورکر: صفحات مطالعه و پاسخ‌ها آفلاین کش نمی‌شوند (سوآکر تغییر نکرد).

### آنچه انجام نشد (صادقانه)
- تست خودکار مرورگر با شبیه‌سازی لمس، viewportهای 320/360/390/430/landscape و zoom 200٪
  اجرا **نشد**: Playwright/Selenium در محیط نصب نیست. Chrome 159 موجود است اما
  تست‌های E2E مرورگری نوشته/اجرا نشد. بنابراین هیچ ادعای «تست دستگاه فیزیکی» یا
  «تأیید بصری» نیست.
- بررسی دسترس‌پذیری با screen reader واقعی انجام نشد؛ فقط markup/ARIA/کلاس‌ها بررسی شد.
- تست آفلاین واقعی (قطع شبکه/مرورگر) انجام نشد؛ فقط تست‌های سطح سرور.

## فاز ۶ — تعیین سطح، مصالحهٔ محتوا و گسترش

### انجام‌شده
- `docs/LEARNING_CONTENT_RECONCILIATION.md`: بازتولید گزارش strict (A1=0، A2=316، B1=235
  غایب)، طبقه‌بندی خودکار اکتشافی هر واژه + هشدار «نیازمند بازبینی انسانی».
  فهرست کامل هر واژه در ۸ درس A2 و B1 L1 ثبت شد. هیچ محتوایی حذف/آسان‌تر/تست‌ضعیف‌تر نشد.
- `docs/LEARNING_COVERAGE_MATRIX.md`: ماتریس ۳۶ درس (پایلوت A1 L1 آماده؛ ۳۵ درس legacy
  با برچسب صریح «تألیف‌نشده»). اهداف فاز ۶ برای هر درس مستند شد.
- `apps/learning/pilot.py`: نقشهٔ per-lesson rollout با کلید مستقل هر درس.

### انجام‌نشده / نیاز انسانی
- تألیف A1 L2–L4 و بقیهٔ A1/A2/B1، بازبینی معنایی آلمانی/فارسی، تصمیم دربارهٔ گپ‌های
  A2/B1 و توسعهٔ placement به blueprint با ۱۰ آیتم (کد فعلی placement دست‌نخورده).
- placement فعلی (۱۰ سؤال، اختیاری، tap-only) پایین‌تر از پیشنهاد فاز ۶ ارتقا نیافت.

## فاز ۷ — تثبیت مهندسی و آماده‌سازی rollout

### انجام‌شده
- ماژول‌های متمرکز: `course_progress.py` (سیاست خالص + adapter دسته‌ای)، `evidence_store.py`
  (متادیتای نسخه‌دار)، `pilot.py`/`pilot_content.py`/`pilot_flow.py` (پرچم، داده، جریان)،
  `next_action.py` (تک‌حل‌کننده)، `vocabulary_roles.py` (نقش + انتخاب تطبیقی).
- حفظ wrapper `a1_course.progress` و کلیدهای جلسه/URLها؛ `summary_navigation` و
  `completion` پایلوت‌آگاه؛ API و HTML از یک resolver برای Today استفاده می‌کنند.
- migration افزایشی لازم **نبود**: متادیتا در `SessionActivity.payload` نسخه‌دار
  (`schema_version`, `policy_version`) و AttemptEvaluation غیرقابل‌تغییر استفاده شد؛
  `makemigrations --check --dry-run` = «No changes detected».
- fallback: با `ENABLED_LESSONS=set()` پایلوت خاموش می‌شود و مسیر قدیمی/legacy با
  سیاست حفاظتی (نبود ادعای کامل) کار می‌کند (`tests/test_learning_redesign_phase0.py`
  همین را با monkeypatch تأیید می‌کند).
- مستندات: این سند + ماتریس + مصالحه + ADR لازم نبود (تصمیم‌ها اینجا ثبت شد).
- هیچ push/deploy/reset/stash/data حذف نشد.

### انجام‌نشده
- اندازه‌گیری query count قبل/بعد Today/map روی fixture کوچک و بزرگ (فقط قبلی گزارش شد؛
  عدد نهایی ثبت نشد). `progress` قدیمی همچنان full scan دارد.
- بهینه‌سازی selectors، shadow-mode rollout، rollback script واقعی و README/ADR به‌روزرسانی.
- `test_deploy_prep.py::test_update_script_builds_and_checks_health_without_backups` روی این
  Windows به‌دلیل نبود `sh` (FileNotFoundError، پیش‌موجود محیطی) رد شد؛ بقیهٔ سوییت
  (بدون آن فایل) PASS بود.

## نتیجهٔ اجرای تست‌ها (این نشست)

- `manage.py check --settings=config.settings.test` → no issues.
- `manage.py makemigrations --check --dry-run --settings=config.settings.test` → No changes detected.
- `pytest tests/ -q --tb=line --ignore=tests/test_deploy_prep.py` → 100% PASS (اجرای پس‌زمینه، exit 0).
- `tests/test_deploy_prep.py::test_update_script_builds_and_checks_health_without_backups` → FAIL
  به‌دلیل نبود `sh` در Windows (پیش‌موجود، نه ناشی از تغییرات).
- تست‌های هدفمند جدید (همه PASS):
  `test_learning_redesign_phase0.py`, `test_course_progress_policy.py`, `test_pilot_lesson1.py`,
  `test_next_action.py`, `test_retention_reporting.py`, `test_pilot_offline_safety.py`.
- `manage.py content_coverage --self-study --strict` (A1) → خروج 0، غایب 0، واژه 831.
- A2 strict → خروج 1، غایب 316 (همان baseline؛ تغییری برای پنهان‌کردنش انجام نشد).
- `node --check static/js/app.js` → OK؛ `npm run build:css` → OK.
- `git diff --check` → بدون خطای whitespace.
- تست‌های legacy مرتبط: `test_a1_course.py`, `test_a1_map.py`, `test_a1_exam.py`,
  `test_course_level_routes.py`, `test_placement.py`, `test_grading.py`,
  `test_normalization.py`, `test_session_sequencing.py`, `test_runner_template.py`,
  `test_runner_hooks.py`, `test_pwa.py`, `test_ui_foundation.py`, `test_dashboard.py`,
  `test_a1_self_study.py`, `test_tutor_night.py` → PASS.

## گام بعدی دقیق (برای ادامه در نشست دیگر)

1. تألیف A1 L2–L4 در `pilot_content.py` با همان دروازه‌ها و افزودن به `PILOT_LESSONS`.
2. اتصال `vocabulary_roles.choose_round` به جریان تمرین پایلوت (فعلاً دور ثابت ۱۱ آیتمی).
3. تست E2E با Playwright (نصب‌نشده) روی viewportهای خواسته‌شده + تست آفلاین واقعی.
4. اندازه‌گیری query count قبل/بعد Today/map و بهینه‌سازی `a1_course.progress`.
5. ارتقای placement و افزودن ADR/README/rollout script.

## وضعیت پذیرش

| بند | وضعیت |
|---|---|
| فاز ۰ | implemented + locally verified |
| فاز ۱ | implemented + locally verified |
| فاز ۲–۴ | implemented + locally verified |
| فاز ۵–۷ | partially implemented (جزئیات در بالا) |
| Learner validation | pending (هیچ آزمون انسانی انجام نشده) |
| Deployed | بله — روی سرور محلی deutsch.miladpaykar.ir در 2026-12-24 (فقط web بازسازی شد؛ db/gateway دست‌نخورده) |
