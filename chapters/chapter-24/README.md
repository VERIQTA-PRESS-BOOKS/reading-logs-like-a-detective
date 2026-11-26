# VERIQTA PRESS — Reading Logs Like a Detective
## Chapter 24 — The Outage That Began with a Successful Deployment
**Case File 001 · VQ-RLD-CASE-024 · Synthetic evidence only**

This package contains the complete reproducible source evidence for the first Part VI production case. Readers must develop their own case finding. The `solutions/` directory is intended for instructors/editors only and should not be distributed with unsolved student assignments.

### Sources and contract
Eight files, 28 records. UTC `time` is the source-reported event time under a simulated synchronized-clock contract. `environment=prod` is mandatory for request joins. All event identities are unique within their source. The controller reports rollout/readiness; the separate `canary-router` reports configured traffic weighting. Config manifests describe declared values; one `runtime-config` event describes **only one** observed instance. The sample is deliberately bounded and is not evidence of a production-wide failure rate.

### Run
```bash
python3 -m py_compile inspect_case.py validate_fixture.py
sha256sum -c evidence.sha256
python3 inspect_case.py evidence/
python3 validate_fixture.py
```

`inspect_case.py` performs read-only source validation, request-to-application and token-to-inventory joins, and reports contradictions. It does NOT assert a universal root cause, deploy workloads, call network APIs, or perform mitigation.

### Evidence policy
All records are fictional. No secrets, production tokens, private information, or real VERIQTA incidents. Copy evidence before modifying. Source verification via SHA-256 detects changes relative to the supplied manifest, not authenticity of a real-world system.

### Key joins
`request_id` (gateway→application→identity), `operation_id` (logical order), `downstream_request_id` (application→inventory), `token_id` (identity→inventory), `revision` (gateway→application→release manifest). Distinguish `EVENT_CONTRADICTION` from `UNUSABLE_EVIDENCE`.
