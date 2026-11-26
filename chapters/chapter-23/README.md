# Chapter 23 — When Artificial Intelligence Reads the Logs

VERIQTA PRESS · Reading Logs Like a Detective · VQTP-TBPS-001.

The example AI response is **simulated**, not captured from a real language model. The deterministic Python auditor does **not** call an LLM or establish general AI accuracy. All evidence is original synthetic JSONL.

```bash
python3 -m py_compile audit_claims.py validate_fixture.py
sha256sum -c evidence.sha256
python3 audit_claims.py evidence/
python3 audit_claims.py evidence/ --claims source_observations.json
python3 audit_claims.py evidence/ --manifest run_manifest.json
python3 validate_fixture.py
```

`claims.json` contains the actual simulated AI assertions. `source_observations.json` contains corrective source-based propositions and is intentionally separate. The expected labels exist only in the regression suite. `run_manifest.json` records the constructed evidence selection and explicitly disclaims any real LLM inference. Preserve raw source files and check evidence IDs and scopes. The file `case-files/chapter-23/independent-evidence.jsonl` contains the complete bounded independent-case export; solutions are outside the reader-facing manuscript.

No credentials, cloud infrastructure or production services are used.
