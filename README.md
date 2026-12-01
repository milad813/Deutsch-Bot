# Deutsch-Bot

وب‌اپ Django برای تمرین روزانهٔ آلمانی با توضیح فارسی. کد فعال پروژه در ریشهٔ مخزن است؛
ربات تلگرام سابق به‌طور کامل حذف شده است.

- مشخصات محصول: [`docs/DEUTSCH_WEBAPP_REBUILD_SPEC.fa.md`](docs/DEUTSCH_WEBAPP_REBUILD_SPEC.fa.md)
- معماری: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) · تصمیم‌ها: [`docs/adr/`](docs/adr)
- وضعیت پیاده‌سازی: [`docs/IMPLEMENTATION_STATUS.md`](docs/IMPLEMENTATION_STATUS.md)

## رابط API + AJAX

- صفحه‌ها با Django Templates رندر می‌شوند؛ React، DRF و HTMX استفاده نمی‌شود (ADR-0004).
- APIهای فقط‌خواندنی و actionها زیر `/api/v1/` هستند. صفحه‌ها با `GET ?partial=1`
  یک fragment HTML همراه title/nav_key برمی‌گردانند.
- ناوبری، شروع جلسه، runner، تنظیمات، هدف روزانه و اقدام‌های دفترچهٔ اشتباهات
  با vanilla JavaScript و CSRF انجام می‌شوند؛ بدون JavaScript، فرم‌ها همان POST + redirect را انجام می‌دهند.

## واژه‌نامه و پخش صدا

- `/grammar/` مرجع کوتاه گرامر A1 است (`seed_grammar` سه قاعدهٔ نمونه را به درس‌ها وصل می‌کند)؛
  `/placement/` یک تعیین سطح اختیاری ۱۰ سؤالی است که فقط «پیشنهاد شروع» می‌دهد، نه گواهی.
- **تمرین گفتن** (`apps/speaking`): هر درس می‌تواند یک تسک گفتاری داشته باشد. ضبط با
  MediaRecorder (حداکثر ۹۰ ثانیه / ۱۰ مگابایت)، بازشنوی، خودارزیابی و حذف؛ صدا فقط با
  رضایت صریح و به‌صورت خصوصی ذخیره می‌شود و از مسیر مالک‌محور پخش می‌شود. بدون ASR،
  هیچ امتیاز تلفظ خودکاری ساخته نمی‌شود؛ اگر میکروفن نباشد، پاسخ متنی جایگزین است.
- `data/startenA1Final.csv`، `data/startenA2Final.csv` و `data/startenB1Final.csv` منابع رسمی
  لیست واژه‌های Starten Wir A1 (۸۳۱ واژه)، A2 (۱۰۲۳ واژه) و B1 (واژه‌نامهٔ گوته، مرتب‌شده بر
  اساس ترتیب کتاب) هستند؛ هر کتاب ۱۲ درس دارد و صفحهٔ واژه‌نامه
  با انتخاب کتاب بین آن‌ها جابه‌جا می‌شود.
- صفحهٔ «واژه‌نامه» (`/vocabulary/`) واژه‌ها را به تفکیک درس، با جست‌وجو در آلمانی/فارسی/انگلیسی،
  جمع، صرف فعل، مثال و ترکیب نشان می‌دهد.
- کنار واژه‌ها، جمله‌ها، گزینه‌ها و گفت‌وگوها دکمهٔ بلندگو هست و تلفظ آلمانی با
  Web Speech API مرورگر پخش می‌شود (بدون سرویس بیرونی؛ صدای دستگاه لازم است).
- اگر ویراستار محتوا یا مدیر باشی، از `/vocabulary/manage/` می‌توانی واژه اضافه/ویرایش/پنهان کنی،
  CSV را با پیش‌نمایش ردیف‌به‌ردیف وارد کنی و خروجی امن CSV بگیری. «پنهان‌کردن» کارت‌ها و تاریخچه را
  حذف نمی‌کند. هر زبان‌آموز هم می‌تواند از صفحهٔ واژه‌نامه یک واژه را «یاد گرفتم» علامت بزند
  (کارت‌های خودش تعلیق می‌شوند) یا به مرور برگرداند؛ این کار آمار جعلی نمی‌سازد.
- در `/settings/` پخش خودکار تلفظ، صدای آلمانی/سرعت، خروجی JSON دادهٔ شخصی و (برای ویراستار)
  ابزارهای واژه‌نامه در دسترس‌اند.
- ورود/به‌روزرسانی واژه‌ها:

  ```bash
  .venv/Scripts/python manage.py import_vocabulary_csv
  .venv/Scripts/python manage.py import_vocabulary_csv data/startenA2Final.csv --level A2
  # یک‌بار برای حذف واژه‌های نمایشی قبلی و کارت‌های مرور وابسته:
  .venv/Scripts/python manage.py import_vocabulary_csv --clear-curriculum-vocabulary
  ```

## هوش مصنوعی (اختیاری)

- یک اتصال مشترک OpenAI-compatible (base URL + model + API key) در `/settings/` فقط برای مدیر
  قابل تنظیم است. کلید با Fernet رمزنگاری و در UI ماسک می‌شود؛ کلید هرگز به JS یا لاگ نمی‌رود.
  برای رمزنگاری پایدار، `AI_CREDENTIALS_KEY` را در `.env` تنظیم کن (وگرنه از `DJANGO_SECRET_KEY`
  مشتق می‌شود).
- قابلیت‌ها: توضیح خطای پاسخ، پرسشگر زمینه‌دار، تصحیح نوشته (فقط تمرین نوشتاری)، مکالمهٔ
  نقش‌آفرینی شش‌نوبتی از صفحهٔ درس، و تمرین تولید با واژه‌های موعددار از `/today` (یا `/ai/drill/`).
- همهٔ فراخوانی‌ها سمت سرور، همگام با timeout، سهمیهٔ روزانه، rate-limit و کش‌اند. خروجی AI
  برچسب دارد، در آزمون پایان درس ارائه نمی‌شود و هرگز نمره/FSRS/اشتباهات را تغییر نمی‌دهد.
  بدون تنظیم AI، همهٔ درس‌ها و مرورها مثل قبل کار می‌کنند.

## پیش‌نیازها

- Python 3.13 (خط پایهٔ سند 3.12 بود؛ 3.13 در محدودهٔ پشتیبانی Django 5.2 است — ADR-0001)
- Docker (برای PostgreSQL و Redis)
- Node.js فقط برای rebuild کردن CSS با Tailwind لازم است؛ خروجی ساخته‌شده در مخزن هست.

## راه‌اندازی محلی (Windows)

```powershell
# 1) سرویس‌های زیرساخت (PostgreSQL روی پورت 5433 — پورت 5432 آزاد بماند یا تنظیم کنید)
docker compose up -d

# 2) محیط مجازی و وابستگی‌های قفل‌شده
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt

# 3) پیکربندی
copy .env.example .env    # مقادیر پیش‌فرض برای محلی کافی است

# 4) مهاجرت‌ها و محتوای اولیه
.venv\Scripts\python manage.py migrate
# اول واژه‌نامهٔ کتابی را وارد کن: --clear-curriculum-vocabulary همهٔ LessonVocabulary و
# کارت‌های مرور وابسته را پاک می‌کند، پس باید پیش از seed درس‌ها اجرا شود.
.venv\Scripts\python manage.py import_vocabulary_csv --clear-curriculum-vocabulary
.venv\Scripts\python manage.py seed_a1_curriculum
.venv\Scripts\python manage.py seed_grammar
.venv\Scripts\python manage.py seed_speaking
.venv\Scripts\python manage.py validate_curriculum
# اتصال فصل‌های واژه‌نامه به درس‌ها برای ورود تدریجی به مرور (قابل تکرار؛ --dry-run دارد)
.venv\Scripts\python manage.py sync_vocabulary_lessons

# 5) حساب اول — ثبت‌نام عمومی وجود ندارد (invite-only)
.venv\Scripts\python manage.py create_account --username <user> --display-name "<name>" --role learner
#   یا برای محیط توسعه فقط: .venv\Scripts\python manage.py seed_reference_lesson --with-demo-user

# 6) اجرا
.venv\Scripts\python manage.py runserver 127.0.0.1:8010
```

سپس `http://127.0.0.1:8010` — ورود، صفحهٔ «امروز»، درس‌ها و واژه‌نامه.
هیچ سرویس بیرونی لازم نیست؛ همهٔ مسیرهای یادگیری قطعی‌اند و هوش مصنوعی اختیاری است.

`seed_reference_lesson --with-demo-user` گذرواژهٔ تصادفی می‌سازد و در همان اجرا چاپ می‌کند.
این حساب فقط برای محیط توسعه است.

## مسیر خصوصی Starten Wir A1

برای انتشار نسخهٔ ۶۰شبه، ۱۲ بستهٔ اصلی، رسانه‌های خصوصی و رونوشت‌های
مربوط به نسخهٔ ۲۰۲۲ کتاب را آماده کن. فایل‌های کتاب و رونوشت بیرون از Git
می‌مانند. [رونوشت رسمی Kursbuch](https://www.hueber.de/media/36/Starten_wir_A1_Transkriptionen_KB.pdf)

```powershell
# ساخت JSON خصوصی یک بار، با پایتونی که pdfplumber دارد
# اگر صوت‌های شخصی هنوز در media نیستند، SOURCE را در اسکریپت با پوشهٔ کتاب هماهنگ کن
.venv/Scripts/python scripts/import_starten_a1_media.py
python scripts/import_starten_a1_self_study_transcripts.py path/to/course-transcripts.pdf content_packs/starten_a1/self_study_transcripts.json
.venv/Scripts/python manage.py migrate
.venv/Scripts/python manage.py content_coverage --self-study --strict
.venv/Scripts/python manage.py import_vocabulary_csv --refresh-a1
.venv/Scripts/python manage.py seed_tutor_pack --self-study-root content_packs/starten_a1 --dry-run --strict-media
.venv/Scripts/python manage.py seed_tutor_pack --self-study-root content_packs/starten_a1 --strict-media
```

دستور آخر ۱۲ درس را با هم منتشر و واژه‌های کتاب را به شب‌ها وصل می‌کند.
برای مسیر بازطراحی‌شده همین دستور گروهی را هنگام به‌روزرسانی بسته‌ها اجرا کن.

## مسیر خصوصی Starten Wir A2

همان خط لوله با سطح `A2` و ریشهٔ جدا اجرا می‌شود. رونوشت‌های A2 لایهٔ متنی واقعی
دارند و با اسکریپت استخراج، به‌عنوان رونوشت کتاب ثبت می‌شوند.

```powershell
.venv/Scripts/python scripts/import_starten_a2_media.py
.venv/Scripts/python scripts/extract_starten_a2_transcripts.py
.venv/Scripts/python manage.py content_coverage --packs content_packs/starten_a2 --csv data/startenA2Final.csv --level A2 --self-study --strict
.venv/Scripts/python manage.py seed_tutor_pack --packs content_packs/starten_a2 --level A2 --course-slug starten-wir-a2 --dry-run --strict-media --csv data/startenA2Final.csv
.venv/Scripts/python manage.py seed_tutor_pack --packs content_packs/starten_a2 --level A2 --course-slug starten-wir-a2 --strict-media --csv data/startenA2Final.csv
.venv/Scripts/python scripts/audit_a2_rollout.py
.venv/Scripts/python manage.py audit_tutor_course --level A2 --strict-transcripts
```

قواعد گرامری A2 در `apps/curriculum/content/a2_topics_l*.py` و محتوای هر درس در
`a2_deep/lNN.py` و `a2_lessons/lNN.py` نگه‌داری می‌شود؛ بسته‌های خصوصی در
`content_packs/starten_a2` می‌مانند و خارج از Git هستند.

## مسیر خصوصی Starten Wir B1

همان خط لوله با سطح `B1`. رونوشت‌های B1 هم لایهٔ متنی تمیز دارند (UTF-8) و با اسکریپت
استخراج به‌عنوان رونوشت کتاب ثبت می‌شوند. واژگان از Wortliste رسمی گوته گرفته و بر اساس
ترتیب اولین ظهور در Kursbuch/Arbeitsbuch مرتب می‌شوند؛ واژه‌های خارج از کتاب با برچسب
«واژهٔ اضافی» در درس‌ها توزیع می‌شوند.

```powershell
.venv/Scripts/python scripts/parse_b1_wortliste.py
.venv/Scripts/python scripts/build_b1_vocabulary.py
.venv/Scripts/python scripts/validate_b1_vocabulary.py
.venv/Scripts/python scripts/import_starten_b1_media.py
.venv/Scripts/python scripts/extract_starten_b1_transcripts.py
.venv/Scripts/python manage.py content_coverage --packs content_packs/starten_b1 --csv data/startenB1Final.csv --level B1 --self-study --strict
.venv/Scripts/python manage.py seed_tutor_pack --packs content_packs/starten_b1 --level B1 --course-slug starten-wir-b1 --dry-run --strict-media --csv data/startenB1Final.csv
.venv/Scripts/python manage.py seed_tutor_pack --packs content_packs/starten_b1 --level B1 --course-slug starten-wir-b1 --strict-media --csv data/startenB1Final.csv
.venv/Scripts/python scripts/audit_b1_rollout.py
.venv/Scripts/python manage.py audit_tutor_course --level B1 --strict-transcripts
```

قواعد گرامری B1 در `apps/curriculum/content/b1_topics_l*.py` و محتوای هر درس در
`b1_deep/lNN.py` و `b1_lessons/lNN.py` نگه‌داری می‌شود؛ بسته‌های خصوصی در
`content_packs/starten_b1` می‌مانند و خارج از Git هستند.

## تست‌ها

تست‌ها روی PostgreSQL واقعی اجرا می‌شوند (pytest-django دیتابیس `test_deutsch` می‌سازد):

```bash
.venv/Scripts/python -m pytest tests/
.venv/Scripts/python manage.py validate_curriculum   # الگوهای پاسخ و کلیدها، بدون DB
```

## Smoke test (مسیر واقعی HTTP)

با سرور روشن:

```bash
.venv/Scripts/python scripts/smoke_lesson.py --username demo --password ...
```

کل درس را از لاگین تا صفحهٔ جمع‌بندی از مسیر ویوهای واقعی می‌راند و در پایان «SMOKE OK» چاپ می‌کند.

## CSS (Tailwind)

```bash
npm install          # فقط برای rebuild
npx @tailwindcss/cli -i static/css/app.css -o static/css/app.min.css --minify
```

`static/css/redesign.css` لایهٔ ظاهری است و مستقیماً بارگذاری می‌شود. فونت Vazirmatn
self-host شده (`static/fonts/`) — هیچ CDN بیرونی در UI نیست.

## ساختار

```
config/          settings (base/local/test/production), urls, celery
apps/
  accounts/      User سفارشی، نقش‌ها، ConsentRecord، ورود invite-only
  curriculum/    Course → Unit → Lesson → Objectives (+ seed درس مرجع و ۱۲ درس A1)
  content/       Lexeme/Sense/WordForm/Phrase/Example/Passage + واژه‌نامهٔ کتابی
  exercises/     Exercise/Revision/AnswerPolicy/Options + گریدر خالص
  learning/      Session/Activity/Attempt/Evaluation + سرویس‌های وضعیت
  reviews/       ReviewCard جهت‌دار، ReviewEvent، موتور FSRS
  mistakes/      دفترچهٔ اشتباهات
  grammar/       مرجع گرامر A1 متصل به درس
  placement/     تعیین سطح اختیاری (پیشنهاد شروع، نه گواهی)
  speaking/      تمرین گفتن: ضبط/بازشنوی/خودارزیابی با رضایت صریح
  api/           APIهای JSON و partialها
data/            Starten Wir A1 word list (CSV)
templates/       قالب‌های فارسی RTL (محتوای آلمانی dir=ltr lang=de)
static/          CSS توکن‌محور، فونت، آیکون‌ها، JS محدود
tests/           pytest روی PostgreSQL
scripts/         smoke_lesson.py
deploy/          Docker، Caddy، اسکریپت‌های استقرار
docs/            مشخصات، معماری، ADR و وضعیت پیاده‌سازی
```

## محدودیت‌های شناخته‌شده

- شنیدن با Web Speech API در قالب `listening_choice` به پنج درس اضافه شده است (l01/l06/l09/l10/l11)؛
  متن آلمانی پیش از پاسخ پنهان می‌ماند و برچسب «صدای رایانه‌ای» دارد.
- تمرین گفتن فقط ضبط/بازشنوی/خودارزیابی دارد؛ ASR، امتیاز تلفظ خودکار، رونویس خودکار و
  مکالمهٔ زنده انجام نمی‌شود و ادعا هم نمی‌شود. فایل صوتی ضبط‌شده و چند گوینده همچنان مرحلهٔ بعد است.
- مرور با py-fsrs 6.3.2 و adapter نسخه‌دار انجام می‌شود؛ پارامترهای شخصی‌شده فقط
  با دادهٔ کافی و holdout بهینه می‌شوند (ADR-0002).
- شنیدن صوتیِ ضبط‌شده، بانک خطای حرفه‌ای، پنل محتوا و همگام‌سازی آفلاین در مراحل بعدی‌اند.
