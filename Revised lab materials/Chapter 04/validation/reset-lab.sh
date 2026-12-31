#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source validation/lab-scope.sh
verify_lab_scope postgres redis notification-worker orders-api
printf 'This removes the PostgreSQL volume and stored orders for this project.\n' >&2
confirm_lab_action RESET || exit 2
docker compose down --volumes
