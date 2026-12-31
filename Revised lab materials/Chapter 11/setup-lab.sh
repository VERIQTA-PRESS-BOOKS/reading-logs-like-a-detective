#!/usr/bin/env bash

set -euo pipefail

LAB_USER="veriqta-lab11"
LAB_GROUP="veriqta-lab11"
LAB_UNIT="veriqta-lab11.service"

APP_DIR="/opt/veriqta-lab11"
CONFIG_DIR="/etc/veriqta-lab11"
UNIT_PATH="/etc/systemd/system/$LAB_UNIT"

cd -- "$(dirname -- "$0")"

if [[ "${1:-}" != "--local-lab-only" ]]; then
    echo "Usage: $0 --local-lab-only" >&2
    exit 2
fi

echo "Use only on an authorized disposable Linux VM."
read -r -p "Type LAB11 to continue: " confirmation

if [[ "$confirmation" != "LAB11" ]]; then
    echo "Installation cancelled."
    exit 1
fi

if [[ "$(ps -p 1 -o comm= | tr -d ' ')" != "systemd" ]]; then
    echo "systemd must be running as PID 1." >&2
    exit 1
fi

for command in sudo systemctl systemd-analyze journalctl getent ss curl namei sha256sum; do
    command -v "$command" >/dev/null
done

for file in app.py config.json "$LAB_UNIT"; do
    [[ -f "$file" ]] || {
        echo "Missing source file: $file" >&2
        exit 1
    }
done

[[ -x /usr/bin/python3 ]] || {
    echo "/usr/bin/python3 is unavailable." >&2
    exit 1
}

/usr/bin/python3 -m json.tool config.json >/dev/null

if getent passwd "$LAB_USER" >/dev/null ||
   getent group "$LAB_GROUP" >/dev/null; then
    echo "Laboratory identity already exists." >&2
    exit 1
fi

for path in "$APP_DIR" "$CONFIG_DIR" "$UNIT_PATH"; do
    if sudo test -e "$path" || sudo test -L "$path"; then
        echo "Refusing to overwrite: $path" >&2
        exit 1
    fi
done

if [[ "$(systemctl show "$LAB_UNIT" \
    -p LoadState --value)" != "not-found" ]]; then
    echo "A unit with this name already exists." >&2
    exit 1
fi

port=$(/usr/bin/python3 -c \
    'import json; print(json.load(open("config.json"))["port"])')

if [[ "$port" != 18081 ]]; then
    echo "This lab requires the supplied port 18081." >&2
    exit 1
fi

if [[ -n "$(ss -H -ltn "sport = :$port")" ]]; then
    echo "Laboratory port is already occupied." >&2
    exit 1
fi

sudo -v

sudo groupadd --system "$LAB_GROUP"

sudo useradd \
    --system \
    --gid "$LAB_GROUP" \
    --home-dir /nonexistent \
    --no-create-home \
    --shell /usr/sbin/nologin \
    "$LAB_USER"

sudo install -d \
    -o root -g root -m 0755 \
    "$APP_DIR"

sudo install -d \
    -o root -g "$LAB_GROUP" -m 0750 \
    "$CONFIG_DIR"

sudo install \
    -o root -g root -m 0644 \
    app.py "$APP_DIR/app.py"

sudo install \
    -o root -g "$LAB_GROUP" -m 0640 \
    config.json "$CONFIG_DIR/config.json"

sudo install \
    -o root -g root -m 0644 \
    "$LAB_UNIT" "$UNIT_PATH"

sudo systemd-analyze verify "$UNIT_PATH"

sudo systemctl daemon-reload
sudo systemctl start "$LAB_UNIT"

echo "Waiting for application readiness..."

for attempt in $(seq 1 20); do
    if curl --fail --silent --max-time 2 \
        "http://127.0.0.1:$port/health"; then
        printf '\nLaboratory is ready.\n'
        exit 0
    fi

    sleep 1
done

echo "Readiness verification failed." >&2
echo "Inspect the service journal before retrying." >&2

exit 1