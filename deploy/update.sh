#!/bin/sh
set -eu

cd "$(dirname "$0")"

if [ "${DEPLOY_AUTHORIZED:-}" != "1" ]; then
  echo "Deployment requires explicit authorization: DEPLOY_AUTHORIZED=1 sh deploy/update.sh" >&2
  exit 1
fi

umask 077
STAMP=$(date -u +%Y%m%dT%H%M%SZ)
mkdir -p backups
BACKUP_FILE=
MEDIA_FILE=

cleanup() {
  [ -z "${BACKUP_FILE:-}" ] || rm -f "$BACKUP_FILE"
  [ -z "${MEDIA_FILE:-}" ] || rm -f "$MEDIA_FILE"
}
trap cleanup EXIT
trap 'cleanup; exit 1' HUP INT TERM

BACKUP_FILE=$(mktemp "backups/deutsch-${STAMP}.XXXXXX.sql")
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB"' > "$BACKUP_FILE"
test -s "$BACKUP_FILE"

MEDIA_FILE=$(mktemp "backups/media-${STAMP}.XXXXXX.tar.gz")
docker compose exec -T web tar -czf - -C /app/media . > "$MEDIA_FILE"
test -s "$MEDIA_FILE"
tar -tzf "$MEDIA_FILE" > /dev/null

BACKUP_FILE=
MEDIA_FILE=
trap - EXIT HUP INT TERM

docker compose build
docker compose up -d
docker compose ps

curl --fail --silent --show-error --retry 12 --retry-delay 5 --retry-connrefused \
  "https://deutsch.miladpaykar.ir/healthz/" > /dev/null
