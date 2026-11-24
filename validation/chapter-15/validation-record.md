# VERIQTA PRESS Chapter 15 validation record

Date: 2026-11-24. Fixture: Python 3.13.5 (local sandbox), synthetic JSON Lines.

- Generator: 4 files / 10 records, fixed evidence.
- Analyzer: four gateway requests classified by exact source attributes, statuses and timings.
- Tests: 6 malformed/inconsistent cases rejected; one mismatched endpoint marked unresolved, full fixture classification passed.
- SHA-256: 4 source files recorded and verified.
- Source authority: RFC 9110; nginx.org proxy/upstream/ngx_http_log_module official documentation.
- Live NGINX behavior: **not reproduced**; logging configuration documentation-verified only.
- Independent multi-attempt case: synthetic, manually reasoned; the general analyzer intentionally rejects comma-separated attempt lists.
- Classification: execution-verified synthetic analysis. No production cause is asserted.
