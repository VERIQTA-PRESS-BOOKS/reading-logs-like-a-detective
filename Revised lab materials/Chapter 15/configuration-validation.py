import json
import os
import sys


def require_environment(name):
    value = os.getenv(name)

    if value is None or not value.strip():
        print(
            json.dumps({
                "level": "ERROR",
                "event": "configuration_invalid",
                "variable": name,
                "reason": "required_value_missing",
            }),
            file=sys.stderr,
            flush=True,
        )

        sys.exit(1)

    return value


REDIS_HOST = require_environment("REDIS_HOST")

try:
    REDIS_PORT = int(
        require_environment("REDIS_PORT")
    )

    if not 1 <= REDIS_PORT <= 65535:
        raise ValueError("port outside valid range")

except ValueError:
    print(
        json.dumps({
            "level": "ERROR",
            "event": "configuration_invalid",
            "variable": "REDIS_PORT",
            "reason": "invalid_port",
        }),
        file=sys.stderr,
        flush=True,
    )

    sys.exit(1)