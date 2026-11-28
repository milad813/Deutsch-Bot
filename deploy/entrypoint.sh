#!/bin/sh
# Container entrypoint: migrations + collectstatic, then gunicorn.
# The compose healthcheck probes the login page once gunicorn is listening.
set -e

python manage.py migrate --noinput
python manage.py collectstatic --noinput

exec gunicorn config.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers 2 \
    --threads 4 \
    --timeout 60 \
    --access-logfile -
