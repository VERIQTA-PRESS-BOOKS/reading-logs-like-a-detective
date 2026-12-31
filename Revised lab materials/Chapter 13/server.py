#!/usr/bin/env python3

import json
import time
import uuid

from datetime import datetime, timezone
from http.server import (
    BaseHTTPRequestHandler,
    ThreadingHTTPServer,
)


def emit(event, request_id, **fields):
    print(
        json.dumps({
            "timestamp": datetime.now(timezone.utc)
            .isoformat(timespec="milliseconds")
            .replace("+00:00", "Z"),
            "service": "http-lab-api",
            "event": event,
            "request_id": request_id,
            **fields,
        }),
        flush=True,
    )


class Handler(BaseHTTPRequestHandler):

    def log_message(self, format, *args):
        # Structured events replace default access output.
        return

    def do_GET(self):
        started = time.monotonic()

        request_id = (
            self.headers.get("X-Request-ID")
            or str(uuid.uuid4())
        )

        emit(
            "request_received",
            request_id,
            path=self.path,
        )

        if self.path == "/ok":
            status = 200
            payload = {"result": "ok"}

        elif self.path == "/application-502":
            status = 502
            payload = {
                "error": "simulated_dependency_gateway_error"
            }

        elif self.path == "/unavailable":
            status = 503
            payload = {
                "error": "simulated_dependency_unavailable"
            }

        elif self.path == "/slow":

            emit(
                "processing_started",
                request_id,
                delay_seconds=3,
            )

            time.sleep(3)

            emit(
                "processing_completed",
                request_id,
            )

            status = 200
            payload = {"result": "completed"}

        else:
            status = 404
            payload = {"error": "not_found"}

        body = json.dumps(payload).encode("utf-8")

        emit(
            "response_prepared",
            request_id,
            status=status,
            duration_ms=round(
                (time.monotonic() - started) * 1000
            ),
        )

        try:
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
                "response_write_completed",
                request_id,
                status=status,
            )

        except (BrokenPipeError, ConnectionResetError) as exc:
            emit(
                "response_write_failed",
                request_id,
                error_type=type(exc).__name__,
            )


if __name__ == "__main__":
    server = ThreadingHTTPServer(
        ("0.0.0.0", 8000),
        Handler,
    )

    server.serve_forever()