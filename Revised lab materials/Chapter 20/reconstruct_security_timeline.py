
import json

from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parent
WORKING = ROOT / "working"

events = []
rejected = []


def parse_timestamp(value):
    result = datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )

    if result.tzinfo is None:
        raise ValueError("Missing timezone")

    return result


for path in sorted(WORKING.glob("*.jsonl")):
    with path.open(
        encoding="utf-8"
    ) as source:

        for line_number, line in enumerate(
            source, start=1
        ):
            try:
                item = json.loads(line)

                if not isinstance(item, dict):
                    raise ValueError(
                        "Record is not an object"
                    )

                timestamp = parse_timestamp(
                    item["timestamp"]
                )

                if not isinstance(
                    item["event"], str
                ):
                    raise ValueError(
                        "Invalid event field"
                    )

                events.append({
                    "parsed_time": timestamp,
                    "source_file": path.name,
                    "source_line": line_number,
                    "record": item,
                })

            except (
                ValueError,
                KeyError,
                TypeError,
                AttributeError,
            ) as exc:
                rejected.append({
                    "source_file": path.name,
                    "source_line": line_number,
                    "reason": str(exc),
                })


events.sort(
    key=lambda item: (
        item["parsed_time"],
        item["source_file"],
        item["source_line"],
    )
)

with (ROOT / "timeline.jsonl").open(
    "x", encoding="utf-8"
) as output:

    for item in events:
        item.pop("parsed_time")

        output.write(
            json.dumps(item) + "\n"
        )


with (ROOT / "timeline-rejected.jsonl").open(
    "x", encoding="utf-8"
) as output:

    for item in rejected:
        output.write(
            json.dumps(item) + "\n"
        )


print(f"Accepted records: {len(events)}")
print(f"Rejected records: {len(rejected)}")
print("Timeline written to timeline.jsonl")
