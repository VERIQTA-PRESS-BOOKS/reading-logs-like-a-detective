# VERIQTA PRESS — Chapter 11 validation record

Artifact: VQ-RLD-LAB-011 (synthetic, locally generated)
Validation class: execution-verified for Python scripts and fixed synthetic fixture; no real production or collector failure reproduced.
Environment: Python 3.13, Linux shell, SHA-256 coreutils.
Procedure: `python3 -m py_compile *.py`; generator; analyzer; negative fixture regression; source checksum baseline verification.

**Observed checks:** 200 original gateway records, 32 worker error records, four collector delivery records from two distinct source events; 236 physical records total. Baseline 12 failures of 100; current 20 of 100. Route standard: 10% in both hours; priority: 30% in both hours. Event timestamps are spread across their defined hourly windows. Six deliberately invalid variants were rejected: wrong window label, schema version, source service, duplicate request ID, invalid timestamp and malformed JSON. All three original source files matched SHA-256 baseline.

**Limits:** simulated NGINX events and fabricated collector deliveries; no independent production telemetry, causal mechanism, sampling model or live recovery. Cross-platform and final manuscript print/Kindle QA still pending.
