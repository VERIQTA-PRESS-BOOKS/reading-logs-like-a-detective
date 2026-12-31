#!/usr/bin/env python3

import json
import os
import sys

from datetime import datetime, timezone
from http.server import (
    BaseHTTPRequestHandler,
    ThreadingHTTPServer,
)
from pathlib import Path


def emit(level, event, **fields):
    record = {
        "timestamp": datetime.now(timezone.utc)
        .isoformat(timespec="milliseconds")
        .replace("+00:00", "Z"),
        "level": level,
        "service": "container-lab-api",
        "event": event,
        **fields,
    }

    print(json.dumps(record), flush=True)


def initialize_storage():
    directory = Path("/var/lib/orders")

    emit(
        "INFO",
        "storage_initialization",
        path=str(directory),
        uid=os.geteuid(),
        gid=os.getegid(),
    )

    try:
        lock_file = directory / "runtime.lock"

        lock_file.write_text(
            "container-lab\n",
            encoding="utf-8",
        )

    except OSError as exc:
        emit(
            "ERROR",
            "startup_failed",
            operation="create_runtime_file",
            path=str(lock_file),
            error_type=type(exc).__name__,
            errno=exc.errno,
            message=str(exc),
        )

        sys.exit(1)

    emit("INFO", "storage_initialized")


class Handler(BaseHTTPRequestHandler):

    def log_message(self, format, *args):
        return

    def do_GET(self):
        if self.path == "/health/ready":
            status = 200
            payload = {"status": "ready"}
        else:
            status = 404
            payload = {"error": "not_found"}

        body = json.dumps(payload).encode("utf-8")

        self.send_response(status)
        self.send_header(
            "Content-Type", "application/json"
        )
        self.send_header(
            "Content-Length", str(len(body))
        )
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    emit(
        "INFO",
        "startup_started",
        uid=os.geteuid(),
        gid=os.getegid(),
    )

    initialize_storage()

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