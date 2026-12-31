#!/usr/bin/env python3

import json
import os
import signal
import sys
import time

from datetime import datetime, timezone
from http.server import (
    BaseHTTPRequestHandler,
    ThreadingHTTPServer,
)
from pathlib import Path


SERVICE = os.getenv("SERVICE_NAME", "orders-api")

STARTUP_DELAY = int(
    os.getenv("STARTUP_DELAY", "0")
)

MODE = os.getenv("APP_MODE", "normal")

READY_FILE = Path("/tmp/not-ready")


def emit(level, event, **fields):

    record = {
        "timestamp": datetime.now(timezone.utc)
        .isoformat(timespec="milliseconds")
        .replace("+00:00", "Z"),
        "level": level,
        "service": SERVICE,
        "pod": os.getenv("HOSTNAME", "unknown"),
        "event": event,
        **fields,
    }

    print(
        json.dumps(record, separators=(",", ":")),
        flush=True,
    )


def terminate(message):

    emit(
        "ERROR",
        "startup_failed",
        reason=message,
    )

    try:
        Path("/dev/termination-log").write_text(
            message,
            encoding="utf-8",
        )
    except OSError:
        pass

    sys.exit(1)


def handle_shutdown(signum, frame):

    emit(
        "INFO",
        "shutdown_requested",
        signal=signum,
    )

    sys.exit(0)


signal.signal(signal.SIGTERM, handle_shutdown)
signal.signal(signal.SIGINT, handle_shutdown)


class Handler(BaseHTTPRequestHandler):

    def log_message(self, format, *args):
        return

    def do_GET(self):

        started = time.monotonic()

        if self.path == "/health/live":

            status = 200
            payload = {"status": "alive"}

        elif self.path == "/health/startup":

            status = 200
            payload = {"status": "initialized"}

        elif self.path == "/health/ready":

            if READY_FILE.exists():

                status = 503
                payload = {
                    "status": "not_ready",
                    "reason": "lab_readiness_disabled",
                }

            else:

                status = 200
                payload = {"status": "ready"}

        elif self.path == "/":

            status = 200
            payload = {
                "service": SERVICE,
                "status": "operational",
                "pod": os.getenv("HOSTNAME", "unknown"),
            }

        else:

            status = 404
            payload = {"error": "not_found"}

        body = json.dumps(payload).encode("utf-8")

        self.send_response(status)

        self.send_header(
            "Content-Type",
            "application/json",
        )

        self.send_header(
            "Content-Length",
            str(len(body)),
        )

        self.end_headers()
        self.wfile.write(body)

        emit(
            "INFO" if status < 500 else "WARN",
            "request_completed",
            path=self.path,
            status=status,
            duration_ms=round(
                (time.monotonic() - started) * 1000,
                3,
            ),
        )


if __name__ == "__main__":

    emit(
        "INFO",
        "startup_started",
        mode=MODE,
        startup_delay_seconds=STARTUP_DELAY,
        uid=os.geteuid(),
    )

    if MODE == "require-config":

        host = os.getenv("REDIS_HOST")

        if not host:

            terminate(
                "required_environment_missing:REDIS_HOST"
            )

        emit(
            "INFO",
            "configuration_validated",
            variable="REDIS_HOST",
        )

    if STARTUP_DELAY < 0 or STARTUP_DELAY > 120:

        terminate("invalid_startup_delay")

    if STARTUP_DELAY:

        emit(
            "INFO",
            "initialization_started",
        )

        for elapsed in range(STARTUP_DELAY):

            time.sleep(1)

            if (elapsed + 1) % 5 == 0:

                emit(
                    "INFO",
                    "initialization_progress",
                    elapsed_seconds=elapsed + 1,
                )

    emit("INFO", "initialization_completed")

    server = ThreadingHTTPServer(
        ("0.0.0.0", 8000),
        Handler,
    )

    emit(
        "INFO",
        "server_listening",
        port=8000,
    )

    server.serve_forever()