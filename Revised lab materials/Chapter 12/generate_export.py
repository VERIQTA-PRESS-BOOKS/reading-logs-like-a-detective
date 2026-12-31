import json


def generate_export(cursor):
    cursor.execute(
        "SELECT order_id, product_id, quantity FROM orders"
    )

    rows = cursor.fetchall()

    records = [
        {
            "order_id": row[0],
            "product_id": row[1],
            "quantity": row[2],
        }
        for row in rows
    ]

    document = json.dumps(records)

    return document.encode("utf-8")