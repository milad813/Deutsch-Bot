# Production image for the Deutsch webapp (spec 26 phase C).
# Static files are collected at container start into the shared `static`
# volume; the gateway Caddyfile serves /static/* from that read-only volume.
FROM public.ecr.aws/docker/library/python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt deploy/requirements-deploy.txt ./
RUN pip install --no-cache-dir -r requirements.txt -r requirements-deploy.txt

COPY . .

RUN useradd --system --home /app --shell /usr/sbin/nologin webapp \
    && mkdir -p /app/staticfiles /app/media \
    && chown -R webapp:webapp /app/staticfiles /app/media
USER webapp

EXPOSE 8000
ENTRYPOINT ["deploy/entrypoint.sh"]
