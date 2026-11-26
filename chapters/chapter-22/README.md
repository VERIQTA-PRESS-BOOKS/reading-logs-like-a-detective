# Chapter 22 — Investigating Suspicious Activity

VERIQTA PRESS / Reading Logs Like a Detective, VQTP-TBPS-001.

This is original **synthetic** evidence, not production audit data. No real identity system, AWS account, network or security controls are accessed.

Run in the provided directory (Python 3.10+):

```bash
python3 -m py_compile generate_evidence.py investigate.py validate_fixture.py
sha256sum -c evidence.sha256
python3 investigate.py evidence/ --session sess-4a
python3 validate_fixture.py
```

To regenerate, copy the Python scripts into a fresh directory with no `evidence/` folder and run `python3 generate_evidence.py`. Never overwrite original evidence.

**Key discipline:** structurally invalid data raises an exception. Structurally valid but unexpected outcomes (e.g. denied export accepted, different account ID on link creation, changed gateway source IP, reported download) are *reported as findings* and never hidden. Script output cannot determine a human actor or prove malicious intent.

There are six JSONL source files, 15 original records, eight invalid-source tests and ten valid-alternative tests. The independent AWS case is a separate reader investigation. Its solution is not part of the reader-facing chapter manuscript.
