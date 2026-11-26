# Chapter 26 — Reproducible validation

Synthetic case: 40 JSONL records, seven source files; Python 3.10+ standard library.

Commands:

```bash
python3 -m py_compile investigate.py validate_fixture.py build_fixture.py
sha256sum -c evidence.sha256
python3 investigate.py evidence/
python3 validate_fixture.py
```

Verified baseline: no checked-contract conflicts; risk response 200 source-reported for four holders; pool-2601 observed holders 4, checked_out 4; pool-2602 observed holders 0, checked_out 1 (**partial holder coverage**); db-2601 sampled 4 idle; db-2602 one successful probe. No global cause is evaluated.

Regression suite: **12/12 invalid-source tests** and **17/17 valid evidence variations**, including invalid PostgreSQL sample counts, changed risk HTTP status, database probe timeout/failure, snapshot occupancy conflict and instance identity discrepancy. All seven SHA-256 evidence hashes pass.

A validation result concerns the declared synthetic contract only. The original evidence was not altered to satisfy the tests.
