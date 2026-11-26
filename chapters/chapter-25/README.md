# VERIQTA PRESS — Reading Logs Like a Detective
## Chapter 25 — The Incident That Disappeared Before Anyone Could Fix It

**Case File 002 · VQ-RLD-CASE-002 · Original synthetic evidence only**

This companion is the reader-facing edition of Case File 002. It is not an actual VERIQTA production incident. Python 3.10+ standard library and local shell utilities are sufficient. No network operations or production changes occur.

### Evidence contract
Seven JSONL source files, **32** records. All event timestamps are source-reported UTC in this fictional synchronized-clock fixture. Only `prod` records are accepted in the scoped analyzer; unrelated context remains distinguishable by source and operation ID. The `gateway` logical invoice requests are one selected attempt per operation in this fixture (not a universal behavior). The case joins gateway to application by *both* `request_id` and `operation_id`, and application to resolver by `resolver_query_id`, hostname, and client instance.

### Search protocol — important
The collector's `watermark_time` is **a progress indicator** for `application:prod:central-log-store`, NOT a proof of complete ingestion. The filter syntax `application invoice-2501` means application events with exact `operation_id=invoice-2501`. Inclusive `event_time_start` and `event_time_end` delimit the query; `returned_event_ids` is the result manifest and `returned_events` is its count. `ingest_ack` associates a source event with a reported ingestion time. `WATERMARK_PAST_END_NOT_COMPLETENESS_PROOF` never means a complete dataset.

### Verify and investigate
```bash
python3 -m py_compile build_fixture.py investigate.py validate_fixture.py
sha256sum -c evidence.sha256
python3 investigate.py evidence/
python3 validate_fixture.py
```
`investigate.py` is read-only; contradictory but valid records become findings while malformed records raise errors. The deterministic analyzer is not a universal incident diagnosis engine.

### Learner assessment
See `investigation.md`. The separately distributed instructor package contains the worked solution and 100-point scoring rubric. Do not distribute instructor solutions with an unsolved learner assessment.

### Evidence limitations
No real accounts, credentials, resolvers, networks, customers, or services are accessed. Source file hashes verify consistency with this supplied synthetic baseline, not truth about a historical production event.
