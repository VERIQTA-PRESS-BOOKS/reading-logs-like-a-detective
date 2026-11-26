# Case File 002 — Validation report

Validation class: execution-verified *synthetic* data and deterministic analyzer. Date: 2026-11-26. Environment: Python 3.10+ standard library (tested locally with Python 3.13). This does not reproduce a live production DNS incident.

```
python3 -m py_compile build_fixture.py investigate.py validate_fixture.py
sha256sum -c evidence.sha256
python3 investigate.py evidence/
python3 validate_fixture.py
```

Results: 32 synthetic records, 7 JSONL sources, 7/7 source checksums, baseline PASS, 10/10 invalid-input tests, 16/16 valid-alternative tests. The second search has `returned_event_ids=app-2501,app-2502,app-2503`; `ingest_ack` source IDs and times precede that search. Watermark semantics are explicitly progress-only; no complete indexing is claimed. The evaluator preserves valid but changed DNS results and checks data identity and collector provenance. No external APIs or production resources are contacted.

Known limits: fixed single-attempt logical invoice relationships; simulated synchronized-clock event times; bounded source and ingestion reports; simple synthetic query filter syntax; partial evidence of actual upstream resolver behavior and customer outcomes. No claim of root-cause identification or lasting recovery verification.
