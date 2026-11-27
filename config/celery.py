"""Celery application scaffold.

Phase A has no queued tasks; this exists so the background-worker topology
(spec 4.1) is wired before the first real task lands in a later phase.
"""
import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.local")

app = Celery("deutsch_webapp")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
