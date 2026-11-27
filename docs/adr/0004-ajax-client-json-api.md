# ADR-0004: رابط JSON API و AJAX همراه با رندر سرور

وضعیت: پذیرفته‌شده · تاریخ: 2026-11-24

## زمینه

ADR-0003 فرم‌های POST کامل و PRG را برای مرحلهٔ A حفظ کرده بود. بازطراحی
Today، درس‌ها، پیشرفت، مرور، اشتباهات و تنظیمات نشان داد که شروع جلسه، ذخیرهٔ
تنظیمات و اقدام‌های دفترچهٔ اشتباهات نیازی به بارگذاری مجدد کل سند ندارند.
هم‌زمان قرارداد محصول به fallback بدون JavaScript، CSRF، مالکیت داده و پنهان‌ماندن
کلید پاسخ تا زمان تلاش کاربر وابسته است.

## تصمیم

- Django Templates و رندر سرور همچنان منبع truth برای HTML هستند؛ React/SPA اضافه نمی‌شود.
- APIهای فقط‌خواندنی و mutation در `/api/v1/` با Django خالص پیاده می‌شوند؛ DRF اضافه نمی‌شود.
- صفحه‌ها با `GET ?partial=1` یک envelope JSON شامل `html`، `title` و `nav_key` برمی‌گردانند.
- فرم‌های HTML با `method="post"` و action اصلی خود باقی می‌مانند. vanilla JavaScript با
  `data-ajax-form` و `data-api` همان فرم‌ها را به JSON تبدیل می‌کند.
- پاسخ mutation موفق شامل `ok`، `data`، `message_fa`، `redirect` و `ui` است؛ خطا شامل
  `code`، `message_fa`، `field_errors` و `request_id` است.
- ناوبری از History API، فوکوس `#main`، `aria-current` و skeleton تأخیری استفاده می‌کند.
  درخواست‌های کهنه کنار گذاشته می‌شوند و خطای partial به بارگذاری کامل fallback می‌کند.
- همهٔ mutationها POST-only، login-required و CSRF-protected هستند. ownership در سرویس
  بررسی می‌شود و خطا/شناسهٔ کاربر دیگر افشا نمی‌شود.
- snapshot جلسه، `is_correct`، `accepted`، `correct_option`، `require_article`، نگاشت
  canonical index توکن‌های ترتیب و hintهای نمایش‌نداده‌شده را به client نمی‌فرستد.
  رمزها در JavaScript، localStorage یا log قرار نمی‌گیرند.
- نسخه‌گذاری API با prefix `/api/v1/` انجام می‌شود؛ تغییر ناسازگار نیازمند `/api/v2/`
  یا دورهٔ migration صریح است. `state_version` فقط خروجی snapshot است و فیلد ورودی
  expected-version اختراع نشده است.

## گزینه‌های ردشده

- **React/SPA:** مزیت routing و state management دارد، اما برای این دامنه یک لایهٔ build و
  دو مسیر اجرایی جدید بدون کاهش واقعی پیچیدگی سرور اضافه می‌کند.
- **DRF:** serializer و viewsetهای عمومی برای endpointهای محدود و قرارداد response سفارشی
  فعلی بیش‌ازحد سنگین‌اند.
- **HTMX:** با فرم‌های سرور سازگار است، اما History API، fallbackهای JSON و خطاهای
  field-level این پروژه را با وابستگی و abstraction اضافی پیاده می‌کرد.

## پیامدها

- یک مسیر HTML کامل و یک مسیر JSON/partial وجود دارد؛ هر تغییر رابط باید در هر دو مسیر
  آزموده شود.
- تست‌های Django، source-contractهای JavaScript و بررسی مرورگر واقعی هم‌زمان لازم‌اند.
- بدون JavaScript همهٔ فرم‌ها همچنان POST + redirect می‌کنند؛ JavaScript فقط تجربه را
  پیشرفته‌تر می‌کند.
- partial HTML در پاسخ API مجاز است، اما نباید کلید پاسخ یا دادهٔ unpublished را داشته باشد.
- AJAX فرم‌ها duplicate-submit، timeout، بازگردانی markup دکمه و خطای دسترس‌پذیر فیلد دارند.
- نسخهٔ 1 API پایدار است؛ حذف فیلد یا تغییر معنی یک فیلد یک تغییر ناسازگار محسوب می‌شود.
