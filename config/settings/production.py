"""Production settings.

Deploying is a separate, explicitly authorised step (spec 26, phase C).
This module already enforces the production baseline so ``manage.py check
--deploy`` is meaningful, but it refuses to run half-configured.
"""
from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F401,F403
from .base import env_bool, env_int, env_list, env_str

DEBUG = False

_secret = env_str("DJANGO_SECRET_KEY")
if not _secret or _secret == "dev-only-not-secret":
    raise ImproperlyConfigured(
        "DJANGO_SECRET_KEY must be set to a real generated secret in production."
    )
SECRET_KEY = _secret

_hosts = env_list("DJANGO_ALLOWED_HOSTS", [])
if not _hosts:
    raise ImproperlyConfigured("DJANGO_ALLOWED_HOSTS must list the production hostnames.")
ALLOWED_HOSTS = _hosts

CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS", [])

_use_https = env_bool("DJANGO_USE_HTTPS", True)
SECURE_SSL_REDIRECT = _use_https
# the liveness probe must stay plain HTTP (the container healthcheck hits it)
SECURE_REDIRECT_EXEMPT = [r"^healthz/?$"]
SESSION_COOKIE_SECURE = _use_https
CSRF_COOKIE_SECURE = _use_https

SECURE_HSTS_SECONDS = env_int("DJANGO_HSTS_SECONDS", 300)  # raise after HTTPS is verified
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https") if _use_https else None

_cache_url = env_str("DJANGO_CACHE_URL")
if _cache_url:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.redis.RedisCache",
            "LOCATION": _cache_url,
            "KEY_PREFIX": "deutsch",
        }
    }

EMAIL_BACKEND = env_str("DJANGO_EMAIL_BACKEND", "django.core.mail.backends.smtp.EmailBackend")

_static_origin = env_str("DJANGO_STATIC_ORIGIN")
if _static_origin:
    STATIC_URL = _static_origin
