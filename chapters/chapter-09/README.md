# Chapter 9 — Reconstructing Time: Clock Skew, Latency and Event Order

A synthetic logging case for **Reading Logs Like a Detective**, incident `VQ-INC-009` and lab `VQ-RLD-LAB-009`.

Requirements: Python 3.10+, Linux-compatible shell, `sha256sum`, optional `jq`. No live production, Docker, network or NTP instrumentation is required or claimed.

```bash
python3 -m py_compile *.py
python3 generate_evidence.py
wc -l evidence/*.jsonl
sha256sum evidence/*.jsonl > evidence.sha256
mkdir -p working && cp -a evidence/. working/
grep -nF '"request_id":"req-8917"' evidence/*.jsonl
python3 analyze_time.py evidence/
python3 validate_fixture.py
sha256sum -c evidence.sha256
```

The case has 11 synthetic records across three JSON Lines sources, including two out-of-scope clock observations. The analyzer reports **conditional** clock-bound analysis; it is not a historical synchronization verifier. To test sensitivity, copy `evidence/` to `working/` and modify only the copies. The regression test operates on the fixed original fixture.

The `upstream_attempts` array and `request_time_ms` fields are **normalized synthetic analysis fields**, not native NGINX JSON keys. The original commercial chapter remains private; this public repository includes only companion files and worked solutions.
