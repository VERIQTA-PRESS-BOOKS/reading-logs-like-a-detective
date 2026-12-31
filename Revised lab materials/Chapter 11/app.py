#!/usr/bin/env python3

import json
import os
import sys
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler
from http.server import HTTPServer
from pathlib import Path


SERVICE = "veriqta-lab11"


def emit(level, event, **fields):
    record = {
        "timestamp": datetime.now(timezone.utc)
        .isoformat(timespec="milliseconds")
        .replace("+00:00", "Z"),
        "level": level,
        "service": SERVICE,
        "event": event,
        **fields,
    }

    print(
        json.dumps(record, separators=(",", ":")),
        flush=True,
    )


class Handler(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path == "/health":
            status = 200
            payload = {"status": "ready"}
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
            "INFO",
            "request_completed",
            path=self.path,
            status=status,
        )

    def log_message(self, format, *args):
        # Structured request logging is handled above.
        pass


def load_config(path):
    emit(
        "INFO",
        "config_loading",
        path=str(path),
    )

    with path.open(encoding="utf-8") as file:
        config = json.load(file)

    if not isinstance(config, dict):
        raise ValueError(
            "configuration must be an object"
        )

    host = config.get("host")
    port = config.get("port")

    if host != "127.0.0.1":
        raise ValueError(
            "laboratory host must be 127.0.0.1"
        )

    if type(port) is not int or not 1024 <= port <= 65535:
        raise ValueError(
            "invalid laboratory port"
        )

    emit("INFO", "config_loaded")

    return host, port


def main():
    emit(
        "INFO",
        "startup_started",
        pid=os.getpid(),
        uid=os.getuid(),
    )

    path = Path(
        os.environ.get(
            "CONFIG_PATH",
            "/etc/veriqta-lab11/config.json",
        )
    )

    try:
        host, port = load_config(path)

    except PermissionError as exc:
        emit(
            "ERROR",
            "config_access_failed",
            path=str(path),
            error_type=type(exc).__name__,
            errno=exc.errno,
        )
        return 1

    except (OSError, ValueError) as exc:
        emit(
            "ERROR",
            "config_load_failed",
            path=str(path),
            error_type=type(exc).__name__,
        )
        return 78

    emit(
        "INFO",
        "listener_initializing",
        host=host,
        port=port,
    )

    try:
        server = HTTPServer((host, port), Handler)

    except OSError as exc:
        emit(
            "ERROR",
            "listener_bind_failed",
            host=host,
            port=port,
            errno=exc.errno,
            error_type=type(exc).__name__,
        )
        return 1

    emit(
        "INFO",
        "listener_started",
        host=host,
        port=port,
    )

    emit("INFO", "application_ready")

    try:
        server.serve_forever()

    except KeyboardInterrupt:
        emit("INFO", "shutdown_requested")

    finally:
        server.server_close()

    return 0


if __name__ == "__main__":
    sys.exit(main())