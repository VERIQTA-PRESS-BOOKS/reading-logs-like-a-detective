import json
import os
import sys


required = (
    "DB_HOST",
    "DB_NAME",
    "DB_USER",
    "DB_PASSWORD",
)

missing = [
    name for name in required
    if not os.environ.get(name)
]

if missing:
    print(
        json.dumps({
            "level": "ERROR",
            "event": "startup_failed",
            "reason": "missing_required_configuration",
            "variables": missing,
        }),
        flush=True,
    )

    sys.exit(1)