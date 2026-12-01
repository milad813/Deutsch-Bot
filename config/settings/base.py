"""Base settings shared by every environment.

Everything environment-specific comes from environment variables (loaded
from the repository ``.env`` when present). No credentials live in this file.
"""
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent.parent

load_dotenv(BASE_DIR / ".env")


def env_str(key: str, default: str | None = None) -> str | None:
    value = __import__("os").environ.get(key)
    return value if value not in (None, "") else default


def env_bool(key: str, default: bool = False) -> bool:
    raw = __import__("os").environ.get(key)
    if raw is None or raw == "":
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def env_list(key: str, default: list[str]) -> list[str]:
    raw = __import__("os").environ.get(key)
    if not raw:
        return list(default)
    return [item.strip() for item in raw.split(",") if item.strip()]


def env_int(key: str, default: int) -> int:
    raw = __import__("os").environ.get(key)
    try:
        return int(raw) if raw else default
    except ValueError:
        return default


SECRET_KEY = env_str("DJANGO_SECRET_KEY", "dev-only-not-secret")

DEBUG = env_bool("DJANGO_DEBUG", False)

ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", ["localhost", "127.0.0.1"])

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Local apps (spec 4.2 — Phase A subset; further apps arrive with their phase)
    "apps.accounts.apps.AccountsConfig",
    "apps.curriculum.apps.CurriculumConfig",
    "apps.content.apps.ContentConfig",
    "apps.exercises.apps.ExercisesConfig",
    "apps.learning.apps.LearningConfig",
    "apps.reviews.apps.ReviewsConfig",
    "apps.mistakes.apps.MistakesConfig",
    "apps.api.apps.ApiConfig",
    "apps.grammar.apps.GrammarConfig",
    "apps.placement.apps.PlacementConfig",
    "apps.speaking.apps.SpeakingConfig",
    "apps.ai.apps.AiConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "apps.api.middleware.ApiRequestIdMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "apps.accounts.middleware.UserTimezoneMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "apps.accounts.security_headers.SecurityHeadersMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "apps.accounts.context_processors.user_timezone",
                "apps.accounts.context_processors.navigation",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

# PostgreSQL is the primary database (spec 4.1). SQLite is only used by the
# legacy-migration tooling in Phase C, never as the app database.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": env_str("POSTGRES_DB", "deutsch"),
        "USER": env_str("POSTGRES_USER", "deutsch"),
        "PASSWORD": env_str("POSTGRES_PASSWORD", "deutsch_dev"),
        "HOST": env_str("POSTGRES_HOST", "127.0.0.1"),
        "PORT": env_str("POSTGRES_PORT", "5432"),
        # Transactions are managed explicitly in the learning services; the
        # request boundary must not hide missing transaction blocks.
        "ATOMIC_REQUESTS": False,
        "CONN_MAX_AGE": 60,
        "OPTIONS": {},
    }
}

AUTH_USER_MODEL = "accounts.User"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 10}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# The UI language is Persian; German content is handled per-element (lang/dir).
LANGUAGE_CODE = "fa"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- Sessions & baseline hardening (spec 24.1) ---
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_AGE = 60 * 60 * 24 * 14  # two weeks; revision management comes with sessions page
CSRF_COOKIE_SAMESITE = "Lax"
CSRF_FAILURE_VIEW = "apps.accounts.views.csrf_failure"
X_FRAME_OPTIONS = "DENY"
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin"

LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "curriculum:today"
LOGOUT_REDIRECT_URL = "curriculum:home"

# --- Product defaults (spec 3.2) ---
DEFAULT_USER_TIMEZONE = env_str("DEFAULT_USER_TIMEZONE", "Asia/Tehran")

# --- Celery / Redis (scaffold; Phase A has no queued tasks yet) ---
REDIS_URL = env_str("REDIS_URL", "redis://127.0.0.1:6379/0")
CELERY_BROKER_URL = REDIS_URL
CELERY_RESULT_BACKEND = REDIS_URL
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_ACCEPT_CONTENT = ["json"]  # never accept pickle payloads (spec 24.1)
CELERY_TIMEZONE = "UTC"
CELERY_TASK_TRACK_STARTED = True

# --- Review scheduling policy (spec 12) ---
# rule_based v0 is an explicitly labelled placeholder used only for the Phase-A
# vertical slice. The maintained py-fsrs adapter replaces it in Phase B; this
# must never be presented as FSRS.
# SRS engine (spec 12.2): the maintained py-fsrs implementation through a
# versioned adapter. desired_retention 0.90 is the initial default and is
# admin-adjustable; no per-user "exactly 90%" claim is ever shown.
REVIEW_SCHEDULER_POLICY = {
    "algorithm": "fsrs",
    "version": "py-fsrs-6.3.2",       # library version recorded on every card
    "first_interval_days": 1,         # first due date after the initial lesson
    "desired_retention": 0.90,
    "enable_fuzzing": True,           # tests disable this for determinism
    # result → FSRS rating, versioned mapping (spec 12.3): independent
    # success is at most Good in the initial learning session; Hard is never
    # an escape hatch for a real wrong; assisted/revealed/skip never produce
    # independent success.
    "rating_map_version": "v1",
    "rating_map": {
        "correct_independent": "Good",
        "partially_correct": "Hard",
        "correct_assisted": "Hard",
        "incorrect": "Again",
        "revealed": "Again",
        "skipped": "Again",
    },
}

# Mistakes resolution policy (spec 13) — versioned thresholds.
MISTAKE_RESOLUTION_POLICY = {
    "version": "v1",
    "min_successes": 2,            # independent successes on separate days
    "min_hours_after_start": 24,   # at least one ≥24h after remediation start
    "recheck_hours": 24,           # when a freshly recorded error becomes due again
}

# Cache-backed throttles (see apps.accounts.throttle). Counters are per
# IP+username for login and per user/IP for API mutations.
LOGIN_THROTTLE = {"limit": 8, "window": 300}
API_ATTEMPT_THROTTLE = {"limit": 120, "window": 60}
AI_REQUEST_THROTTLE = {"limit": 6, "window": 60}
PASSWORD_RESET_THROTTLE = {"limit": 5, "window": 900}

# Encrypts the shared OpenAI-compatible API key. Leave empty to derive from
# DJANGO_SECRET_KEY; set an explicit Fernet key in production.
AI_CREDENTIALS_KEY = env_str("AI_CREDENTIALS_KEY", "")

# Web Push (optional): absent keys hide the reminder feature gracefully.
VAPID_PUBLIC_KEY = env_str("VAPID_PUBLIC_KEY", "")
VAPID_PRIVATE_KEY = env_str("VAPID_PRIVATE_KEY", "")
VAPID_SUBJECT = env_str("VAPID_SUBJECT", "mailto:admin@localhost")

# Subscription endpoints must belong to a known push service and resolve
# publicly; anything else is rejected before the server POSTs to it.
PUSH_ENDPOINT_HOSTS = env_list(
    "PUSH_ENDPOINT_HOSTS",
    [
        "fcm.googleapis.com",
        ".push.services.mozilla.com",
        ".notify.windows.com",
        ".push.apple.com",
    ],
)

# Proxy hops allowed to supply X-Forwarded-For (CIDRs). Fail-closed: empty
# list means the header is never trusted.
TRUSTED_PROXY_IPS = env_list("DJANGO_TRUSTED_PROXIES", [])

# Pagination for the vocabulary bank and long lists.
VOCAB_PAGE_SIZE = 100

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "console": {"format": "%(asctime)s %(levelname)s %(name)s %(message)s"},
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "console"},
    },
    "root": {"handlers": ["console"], "level": env_str("LOG_LEVEL", "INFO")},
    "loggers": {
        "django.request": {
            "handlers": ["console"],
            "level": "WARNING",
            "propagate": False,
        },
    },
}
