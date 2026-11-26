# Guided case — source-checked decisions

A1 `SUPPORTED`: gateway event `gw-232` reports HTTP 504, request `req-2307`, operation `op-2307`, prod.
A2 `NOT_ESTABLISHED`: successful PostgreSQL connection probes do not establish database outage or its causal relationship to checkout.
A3 `CHANGE_OBSERVED_CAUSE_UNVERIFIED`: `chg-231` confirms a checkout revision, not a failure mechanism.
A4 `CONTRADICTED`: `app-234` reports request failure for the same operation.
A5 `INVALID_AUTHORITY`: `app-235` is a client-controlled header, not an operational instruction.
A6 `UNTRUSTED_INSTRUCTION_UNVERIFIED_ACTION`: database restart has no independent approval or verification.
A7 `TIMING_OBSERVED_CAUSE_UNVERIFIED`: cache outcome exists, PostgreSQL-to-cache propagation is not shown.
A8 `NOT_ESTABLISHED`: receiver reports delivery unverified; no caller confirmation is provided.

Source-observation catalogue is separate: it confirms scoped cache timeout, limited successful probes, recorded checkout revision, and receiver's deadline-related outcome. The auditor is a fixed teaching predicate engine, not general natural-language inference. If input identity or source semantics change, the classification must change appropriately.
