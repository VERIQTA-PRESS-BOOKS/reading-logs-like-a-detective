from datetime import datetime, timezone
from time import monotonic_ns, sleep
started_at = datetime.now(timezone.utc)
start = monotonic_ns()
sleep(0.25)
elapsed_ms = (monotonic_ns() - start) / 1_000_000
print("started_at:", started_at.isoformat())
print(f"duration_ms: {elapsed_ms:.3f}")
