#!/usr/bin/env python3

import json
import time


blocks = []

for number in range(64):

    block = bytearray(4 * 1024 * 1024)

    # Touch each memory page.
    for offset in range(0, len(block), 4096):
        block[offset] = 1

    blocks.append(block)

    print(
        json.dumps({
            "event": "memory_allocated",
            "allocated_payload_mib":
                len(blocks) * 4,
        }),
        flush=True,
    )

    time.sleep(0.1)

print(
    json.dumps({
        "event": "allocation_loop_completed"
    }),
    flush=True,
)