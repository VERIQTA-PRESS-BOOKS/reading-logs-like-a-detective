from pathlib import Path
import sys

message = "Startup failed: required cache configuration invalid"

try:
    Path("/dev/termination-log").write_text(
        message,
        encoding="utf-8",
    )
except OSError:
    pass

print(message, file=sys.stderr, flush=True)
sys.exit(1)