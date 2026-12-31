
import argparse
import hashlib
import json


def normalize_item(item):
    value = item["name"].strip().lower()

    digest = hashlib.sha256(
        value.encode("utf-8")
    ).hexdigest()

    return {
        "name": value,
        "digest": digest,
        "quantity": item["quantity"],
    }


def serialize_response(items, repetitions):
    response = None

    for _ in range(repetitions):
        normalized = [
            normalize_item(item)
            for item in items
        ]

        response = json.dumps(
            normalized,
            separators=(",", ":"),
        )

    return response


parser = argparse.ArgumentParser()

parser.add_argument(
    "--mode",
    choices=["repeated", "corrected"],
    default="repeated",
)

args = parser.parse_args()

items = [
    {
        "name": f" PRODUCT-{index:05d} ",
        "quantity": index % 10 + 1,
    }
    for index in range(2000)
]

repetitions = (
    100 if args.mode == "repeated" else 1
)

result = serialize_response(
    items,
    repetitions,
)

print(
    json.dumps({
        "mode": args.mode,
        "items": len(items),
        "response_bytes": len(
            result.encode("utf-8")
        ),
        "response_sha256": hashlib.sha256(
            result.encode("utf-8")
        ).hexdigest(),
    })
)
