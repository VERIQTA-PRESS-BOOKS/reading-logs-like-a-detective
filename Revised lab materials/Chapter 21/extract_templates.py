
import re

from collections import Counter


messages = [
    "Connection acquisition timed out for req-21001 after 500 ms",
    "Connection acquisition timed out for req-21002 after 500 ms",
    "Connection acquisition timed out for req-21003 after 750 ms",
    "Inventory request completed for req-21004 after 42 ms",
    "Inventory request completed for req-21005 after 38 ms",
]


def extract_template(message):
    message = re.sub(
        r"\breq-\d+\b",
        "<REQUEST_ID>",
        message,
    )

    message = re.sub(
        r"\b\d+(?= ms\b)",
        "<DURATION>",
        message,
    )

    return message


templates = Counter(
    extract_template(message)
    for message in messages
)

for template, count in templates.most_common():
    print(f"{count:4}  {template}")
