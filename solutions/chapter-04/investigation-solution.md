# VQ-RLD-LAB-004 — Worked solution

Expected in the proposed **not yet integration-tested** local lab:

1. Healthy: live=200, ready=200, order=201, persisted database row and a matching worker log.
2. Redis deliberately stopped: live may remain 200, ready=503.
3. New order while Redis is stopped: PostgreSQL commits first, Redis publication fails, API sends HTTP 503 with the forensic order ID.
4. The order ID is found in PostgreSQL despite HTTP 503. This is *not* success from the customer's perspective and does not prove an event was delivered.
5. Retrying can create another row, because idempotency and transactional outbox are absent. Do not retry.
6. Restart Redis after preserving logs, then perform a **new** smoke-test transaction. Old unqueued messages are not automatically recovered.

Record actual Docker outputs before calling this reproducibility-verified.
