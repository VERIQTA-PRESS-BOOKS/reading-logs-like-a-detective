from datetime import datetime, timezone
def normalize_timestamp(value):
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    parsed = datetime.fromisoformat(value)
    if parsed.utcoffset() is None:
        raise ValueError(
            "Timestamp has no timezone information"
        )
    normalized = parsed.astimezone(timezone.utc)
    return normalized.isoformat(
        timespec="microseconds"
    ).replace("+00:00", "Z")
timestamps = [
    "2025-10-21T11:42:01.180+01:00",
    "2025-10-21T12:42:01.180+02:00",
    "2025-10-21T06:42:01.180-04:00",
    "2025-10-21T10:42:01.180Z",
]
for timestamp in timestamps:
    print(
        timestamp,
        "->",
        normalize_timestamp(timestamp),
    )
