def checkout(order):
    connection = pool.acquire(timeout=0.5)

    try:
        risk = risk_client.assess(order, timeout=2.0)
        return process_order(connection, order, risk)

    except RiskTimeout:
        return {"error": "risk_unavailable"}, 502

    finally:
        pool.release(connection)
