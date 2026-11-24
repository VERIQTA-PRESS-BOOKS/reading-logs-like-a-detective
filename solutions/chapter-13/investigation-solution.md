# VQ-RLD-LAB-013 — Worked solution (read after investigating)

The synthetic unit has a declared 30-second interval, start burst of two, and five-second restart delay. Attempts 1 and 2 actually execute (PIDs 4401 and 4402); the third requested attempt is **refused** without creating a third process. Both applications record `ORDERS_WORKER_COUNT=many` and report configuration validation failure, and the manager records corresponding unsuccessful process exits. The rate-limit result is a subsequent manager decision, not the root failure of either executed process.

The source of the invalid configuration is unknown. Context logs include an unrelated worker and a staging event deliberately reusing `inv-b`: neither belongs to the production unit investigation. Application `_SYSTEMD_INVOCATION_ID` is journal-shaped; manager events are associated through a normalized `UNIT` and timestamps. This is not a reproduction of systemd or proof about a real outage.
