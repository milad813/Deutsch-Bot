#!/bin/sh
set -eu

cd "$(dirname "$0")"

if [ "${DEPLOY_AUTHORIZED:-}" != "1" ]; then
  echo "Deployment requires explicit authorization: DEPLOY_AUTHORIZED=1 sh deploy/update.sh" >&2
  exit 1
fi

docker compose build
docker compose up -d
docker compose ps

curl --fail --silent --show-error --retry 12 --retry-delay 5 --retry-connrefused \
  "https://deutsch.miladpaykar.ir/healthz/" > /dev/null
