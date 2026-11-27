"""Test settings (pytest-django, real PostgreSQL).

pytest-django creates a dedicated ``test_<NAME>`` database; nothing here
touches the developer's data database.
"""
from .base import *  # noqa: F401,F403
from .base import env_bool

DEBUG = False

# Speed up password hashing in tests only.
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

DATABASES["default"]["CONN_MAX_AGE"] = 0

# Tests run synchronously; no queued tasks exist in Phase A.
CELERY_TASK_ALWAYS_EAGER = False

# Deterministic scheduling in tests: fuzzing off, minute-scale learning steps
# only (spec 12.3 — interval fuzz must be controllable in tests).
REVIEW_SCHEDULER_POLICY = {**REVIEW_SCHEDULER_POLICY, "enable_fuzzing": False}

# Throttle behavior is exercised explicitly with override_settings; keep the
# suite free of cross-test lockouts.
LOGIN_THROTTLE = {"limit": 1000, "window": 300}
API_ATTEMPT_THROTTLE = {"limit": 1000, "window": 60}
AI_REQUEST_THROTTLE = {"limit": 1000, "window": 60}
