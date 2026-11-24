# VERIQTA Chapter 9 technical validation

**Artifact:** synthetic `VQ-RLD-LAB-009` companion data and Python analysis scripts.
**Status:** locally execution-verified for generated data; live NGINX/chrony behavior not reproduced.
**Environment:** Linux, Python 3; standard Linux shell, `sha256sum`.

Validation steps:

1. `python3 -m py_compile *.py` passed.
2. `python3 generate_evidence.py` produced three JSON Lines files with 11 physical records.
3. `python3 analyze_time.py evidence/` returned six target records, offset interval 2100–2200ms and conditional application time 16:08:20.850–20.950, preceding the gateway log at 16:08:21.200.
4. Excluded `wrong-host` clock comparison because of identity mismatch and `late` because it does not bracket the incident.
5. `python3 validate_fixture.py` returned `fixture_validation=PASS`.
6. `sha256sum -c evidence.sha256` returned three OK lines for the original generated inputs.

The comparison estimates have **no independent measurement provenance**. Application response preparation is not proof of response transmission or client receipt. A synthetic gateway timeout cannot prove production NGINX status semantics or the causal reason for HTTP 504. Cross-platform review and final commercial print/Kindle QA remain pending.
