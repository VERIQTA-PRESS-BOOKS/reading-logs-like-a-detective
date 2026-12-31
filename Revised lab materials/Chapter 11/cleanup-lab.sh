#!/usr/bin/env bash

set -euo pipefail

UNIT="veriqta-lab11.service"
LAB_USER="veriqta-lab11"
LAB_GROUP="veriqta-lab11"

if [[ "${1:-}" != "--local-lab-only" ]]; then
    echo "Usage: $0 --local-lab-only" >&2
    exit 2
fi

echo "This removes the Chapter 11 training service."
echo "Investigation captures will be retained."

read -r -p "Type REMOVE-LAB11 to continue: " answer

if [[ "$answer" != "REMOVE-LAB11" ]]; then
    echo "Cleanup cancelled."
    exit 1
fi

if [[ ! -f "/etc/systemd/system/$UNIT" ]]; then
    if ! getent passwd "$LAB_USER" >/dev/null &&
       ! getent group "$LAB_GROUP" >/dev/null &&
       ! sudo test -e /opt/veriqta-lab11 &&
       ! sudo test -e /etc/veriqta-lab11; then
        echo "Laboratory service is already removed."
        exit 0
    fi
    echo "Partial installation remains. Review the lab paths and identity before cleanup." >&2
    exit 1
fi

sudo systemctl stop "$UNIT"
if systemctl is-failed --quiet "$UNIT"; then
    sudo systemctl reset-failed "$UNIT"
fi

sudo rm -- \
    /etc/systemd/system/veriqta-lab11.service

sudo systemctl daemon-reload

sudo rm -- /opt/veriqta-lab11/app.py
sudo rm -- /etc/veriqta-lab11/config.json

sudo rmdir -- /opt/veriqta-lab11
sudo rmdir -- /etc/veriqta-lab11

sudo userdel "$LAB_USER"

if getent group "$LAB_GROUP" >/dev/null; then
    sudo groupdel "$LAB_GROUP"
fi

echo "Laboratory service removed."
echo "Evidence remains in:"
echo "$HOME/reading-logs/chapter-11/captures"