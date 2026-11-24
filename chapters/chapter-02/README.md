# Chapter 2 — The Anatomy of Technical Evidence

**VERIQTA PRESS · Reading Logs Like a Detective · VQ-RLD-LAB-002**

This package provides **synthetic** source and collected logs, an intentionally lossy representation transformation, investigation exercises and editable engineering diagrams. No real outage or root cause is claimed. The commercial manuscript is not included.

## Requirements
Python 3; Bash-compatible shell with `grep`, `cp`, and `sha256sum`. No cloud infrastructure or services.

## Exercise
```bash
cd chapters/chapter-02
mkdir -p working
cp evidence/*.jsonl evidence/*.txt working/
sha256sum evidence/*.jsonl evidence/*.txt > evidence.sha256
python3 inspect_records.py working/application.jsonl
python3 inspect_records.py working/collected.jsonl
python3 compare_evidence.py
sha256sum -c evidence.sha256
```

Each JSON Lines file should report six objects, and the checksum verification should report four OK results. `python3 -m json.tool working/application.jsonl` is **expected to fail** with Extra data because JSON Lines is not one complete JSON document.

Read [investigation.md](investigation.md) and complete [evidence-register.md](evidence-register.md) before reviewing the separate solution.

The collector timestamp is an observation time. The clock difference is not proof of a measured network or pipeline delay.
