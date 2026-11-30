# استقرار تولیدی — deutsch.miladpaykar.ir

الگوی استقرار همان الگوی `garage-deploy` میزبان است: stack مستقل Docker
(`db` + `web` + `gateway`) که gateway آن با گواهی داخلی روی شبکهٔ خصوصی
`deutsch-frontend` می‌نشیند و edge caddy مشترک میزبان (`/srv/atrin/edge`)
با گواهی root صادرات‌شده آن را تأیید و برای اینترنت با Let's Encrypt ترمینیت می‌کند.

## ساختار روی سرور

```
~/deutsch/repo/            ← سورس وب‌اپ (همین پوشه)
~/deutsch/repo/deploy/     ← docker-compose.yml + Caddyfile + .env
/srv/atrin/edge/           ← edge caddy مشترک (block دامنهٔ این پروژه + deutsch-ca.pem)
```

## مراحل (روی سرور)

```bash
cd ~/deutsch/repo/deploy
cp .env.example .env      # رمزها را پر کن (openssl rand -hex 32)
docker network create deutsch-frontend
docker compose build
docker compose up -d
# migrate/collectstatic در entrypoint کانتینر web اجرا می‌شوند.
# حساب مدیر و محتوا:
docker compose exec web python manage.py createsuperuser --noinput  # با DJANGO_SUPERUSER_* یا از shell
docker compose exec web python manage.py seed_a1_curriculum
# گواهی داخلی gateway را برای edge صادر کن:
docker exec deutsch-deploy-gateway-1 cat /data/caddy/pki/authorities/local/root.crt \
  | tee /srv/atrin/edge/deutsch-ca.pem > /dev/null
# سپس block دامنه در /srv/atrin/edge/Caddyfile اضافه شده و edge بازسازی می‌شود:
cd /srv/atrin/edge && ATRIN_PUBLIC_HOST=demo.atrinfoolad.com docker compose up -d
```

## به‌روزرسانی نسخه (فقط با تأیید صریح)

اول سورس وب‌اپ را روی سرور همگام کن؛ فایل‌های محلی `.env`، `backups/`،
`staticfiles/` و `media/` را با سورس جایگزین نکن:

```bash
rsync -av --exclude '.env' --exclude 'backups/' --exclude 'staticfiles/' \
  --exclude 'media/' --exclude '.venv/' --exclude 'node_modules/' \
  ./ "$DEPLOY_USER@$DEPLOY_HOST:~/deutsch/repo/"
```

سپس اسکریپت آپدیت را فقط با تأیید صریح اجرا کن:

```bash
cd ~/deutsch/repo
DEPLOY_AUTHORIZED=1 sh deploy/update.sh
```

اسکریپت قبل از build یک dump غیرخالی از PostgreSQL و یک archive معتبر و
غیرخالی از volume رسانه در `deploy/backups/` می‌سازد. نام فایل‌ها با `mktemp`
یکتا ساخته می‌شود تا اجرای هم‌زمان یا تکرار در یک ثانیه backup قبلی را بازنویسی
نکند. اگر backup دیتابیس یا رسانه خالی، خراب یا ناموفق باشد، هیچ build/up انجام نمی‌شود. پس از up، سلامت
سرور را بررسی کن:

```bash
curl --fail https://deutsch.miladpaykar.ir/healthz/
curl --fail https://deutsch.miladpaykar.ir/today/
```

برای rollback، سورس یا image نسخهٔ قبل را بازیابی کن و دوباره
`docker compose up -d` بزن. فقط اگر مهاجرت داده ناسازگار بوده، دیتابیس را از
جدیدترین فایل `deploy/backups/deutsch-*.sql` بازیابی کن. برای بازیابی رسانه،
پس از تأیید صریح و انتخاب backup، web را متوقف کن، archive را داخل volume
`media` باز کن و دوباره سرویس را بالا بیاور:

```bash
cd ~/deutsch/repo/deploy
MEDIA_BACKUP=media-YYYYMMDDTHHMMSS.tar.gz  # نام فایل انتخاب‌شده در deploy/backups
docker compose stop web
docker compose run --rm --no-deps --user root --entrypoint sh \
  -v "$PWD/backups:/backup:ro" web \
  -c 'tar -xzf "/backup/$1" -C /app/media' sh "$MEDIA_BACKUP"
docker compose up -d web
```

بازیابی مستقیم، فایل‌های موجود را با محتوای snapshot جایگزین می‌کند؛ فایل‌هایی
که بعد از snapshot ساخته شده‌اند باقی می‌مانند. برای بازگشت دقیق volume نیاز به
جایگزینی کنترل‌شدهٔ volume و backup جداگانهٔ وضعیت فعلی است. اسکریپت rollback
خودکار انجام نمی‌دهد و اجرای آن در این مرحله مجاز نیست.

## نصب روی گوشی

در گوشی، نشانی HTTPS دامنه را باز کن. در منوی حساب، «نصب برنامه» راهنمای
اندروید و آیفون را نشان می‌دهد. در Chrome گزینهٔ «Install app» و در Safari
مسیر «Share → Add to Home Screen» را هم می‌توانی از منوی خود مرورگر باز کنی.
در آیفون، اگر «Open as Web App» نمایش داده شد، آن را روشن کن. اجرای آیکن
برنامه به صفحهٔ «امروز» می‌رسد و با حساب عادی برنامه کار می‌کند.

بعد از انتشار، `curl --fail -I https://deutsch.miladpaykar.ir/sw.js` باید
پاسخ ۲۰۰ با نوع جاوااسکریپت بدهد. نشانی HTTP شبکهٔ محلی روی گوشی برای نصب
کامل کافی نیست. جلسات و رسانه‌های خصوصی به اتصال نیاز دارند.

## نکتهٔ DNS

`deutsch.miladpaykar.ir` در Cloudflare فقط-DNS است و مستقیم به 185.191.79.93
می‌رسد؛ اگر `deutsch.miladpaykar.ir` proxied (ابر نارنجی) بماند، صدور گواهی
Let's Encrypt در edge ممکن است شکست بخورد — در آن صورت رکورد را DNS-only کن.

## یادآور روزانه (اختیاری، Web Push)

برای اعلان مرورگر، سه متغیر را در `.env` سرور بگذار: `VAPID_PUBLIC_KEY`،
`VAPID_PRIVATE_KEY` و اختیاری `VAPID_SUBJECT`. بدون این کلیدها یادآور فقط
به‌صورت بنر داخل صفحهٔ «امروز» نمایش داده می‌شود و اشتراک push غیرفعال است.

ارسال زمان‌بندی‌شده بدون Celery انجام می‌شود؛ روی هاست یک cron هر ۵ دقیقه:

```
*/5 * * * * cd /path/to/deploy && docker compose exec -T web python manage.py send_reminders
```

دستور برای هر کاربر یک‌بار در روز (به تاریخ محلی خودش) رکورد `ReminderDelivery`
می‌سازد و فقط اگر امروز فعالیتی ثبت نشده باشد اعلان می‌فرستد. برای آزمون دستی:
`manage.py send_reminders --dry-run --now=2026-05-01T08:30:00+03:30`.
