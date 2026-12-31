
import argparse
import http.client
import json
import socket
import sys
import time


def emit(event, **fields):
    print(
        json.dumps(
            {"event": event, **fields},
            separators=(",", ":"),
        ),
        flush=True,
    )


parser = argparse.ArgumentParser()
parser.add_argument("host")
parser.add_argument("--port", type=int, default=8000)
parser.add_argument("--timeout", type=float, default=3)
args = parser.parse_args()

started = time.monotonic()

try:
    addresses = socket.getaddrinfo(
        args.host,
        args.port,
        type=socket.SOCK_STREAM,
    )
except socket.gaierror as exc:
    emit(
        "resolution_failed",
        host=args.host,
        error_type=type(exc).__name__,
        error_code=exc.errno,
        message=str(exc),
    )
    sys.exit(2)

emit(
    "resolution_completed",
    host=args.host,
    addresses=sorted(
        {entry[4][0] for entry in addresses}
    ),
)

connection = http.client.HTTPConnection(
    args.host,
    args.port,
    timeout=args.timeout,
)

try:
    connection.connect()

    emit(
        "connection_established",
        remote_address=connection.sock.getpeername(),
        elapsed_ms=round(
            (time.monotonic() - started) * 1000, 2
        ),
    )

except OSError as exc:
    emit(
        "connection_failed",
        error_type=type(exc).__name__,
        error_code=exc.errno,
        message=str(exc),
    )
    connection.close()
    sys.exit(3)

try:
    connection.request("GET", "/health/ready")
    response = connection.getresponse()

    body = response.read(4096).decode(
        "utf-8", errors="replace"
    )

    emit(
        "http_response_received",
        status=response.status,
        body=body,
        elapsed_ms=round(
            (time.monotonic() - started) * 1000, 2
        ),
    )

    exit_code = 0 if response.status == 200 else 4

except (OSError, http.client.HTTPException) as exc:
    emit(
        "http_exchange_failed",
        error_type=type(exc).__name__,
        message=str(exc),
    )
    exit_code = 5

finally:
    connection.close()

sys.exit(exit_code)
