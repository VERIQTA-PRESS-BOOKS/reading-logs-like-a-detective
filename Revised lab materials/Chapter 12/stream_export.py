import json


def stream_export(cursor, batch_size=500):
    if batch_size < 1:
        raise ValueError("batch_size must be positive")
    yield "["

    first = True

    while True:
        rows = cursor.fetchmany(batch_size)

        if not rows:
            break

        for row in rows:
            record = {
                "order_id": row[0],
                "product_id": row[1],
                "quantity": row[2],
            }

            if not first:
                yield ","

            yield json.dumps(
                record,
                separators=(",", ":"),
            )

            first = False

    yield "]"