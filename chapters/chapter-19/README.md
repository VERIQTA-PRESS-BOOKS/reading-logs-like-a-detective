# Chapter 19 — Public companion resources

VERIQTA PRESS: Reading Logs Like a Detective. All observations are original synthetic evidence. Python 3.10+ and standard library only.

In this packaged folder, evidence/ already exists. Do not regenerate over original sources. Run `python3 inspect_exchange.py evidence/`, `python3 validate_fixture.py`, and `sha256sum -c evidence.sha256`. To generate fresh evidence, copy only the scripts into a new empty folder and run `python3 generate_evidence.py`.

Fictional API: POST /v1/inventory/reservations. Deduplicate (tenant,idempotency_key) for 24h and reject reuse with changed fingerprint. reservation_committed follows database commit acknowledgement; external durable-state verification is not in the dataset. A response write is not caller receipt. No live HTTP failure or broker was reproduced. The commercial chapter manuscript is excluded.
