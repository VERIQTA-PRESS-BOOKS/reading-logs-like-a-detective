# Chapter 13 — The Service That Refused to Start

Companion to *Reading Logs Like a Detective* by Ann Ogechi Felix (VERIQTA PRESS). Synthetic, read-only journal interpretation, not actual systemd behavior reproduction.

From this directory:

```bash
python3 -m py_compile *.py
python3 generate_evidence.py
python3 inspect_startup.py evidence/
python3 validate_fixture.py
sha256sum evidence/*.jsonl > evidence.sha256
sha256sum -c evidence.sha256
```

Requires Python 3.10+. Generator refuses overwriting existing evidence. No production service commands are run. A worked independent-case solution is separate in `solutions/chapter-13/`. Source fields are *synthetic journal-shaped* representations; `unit`, `origin`, `event` and `environment` are educational normalizations.
