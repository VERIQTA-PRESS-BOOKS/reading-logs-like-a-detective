# Technical validation — Chapter 23

- Mode: synthetic deterministic fixed-case exercise. No LLM inference, database restart, live logging service, or production change.
- Python: 3.10+ standard library.
- Original preserved source files: 6, containing 14 JSONL events.
- Source SHA-256 checks: 6/6 PASS.
- Python compile and baseline auditor: PASS.
- Malformed evidence regression: 6/6 PASS.
- Valid alternative / source and context regression: 15/15 PASS.
- Corrected claim catalogue: 8 actual simulated-AI assertions, independent 4-item source-observation catalogue.
- `run_manifest.json` describes only simulated context and limitations, not a captured model run.
- Independent exercise: nine-record bounded export, nonexistent `db-2399` within that export, separate full worked solution and 100-point rubric.
- Residual limitation: claims that require true causal investigation remain qualified; this is not a general-purpose incident or AI hallucination detector.
