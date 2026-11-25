# Chapter 18 — When the Database Becomes the Suspect

VERIQTA PRESS / Reading Logs Like a Detective. Original, synthetic lab only.

Run from this directory:

```bash
python3 -m py_compile generate_evidence.py inspect_evidence.py validate_fixture.py
python3 generate_evidence.py  # only in an empty laboratory directory
python3 inspect_evidence.py evidence/
python3 validate_fixture.py
sha256sum -c evidence.sha256
```

The included generated evidence is immutable; copy the directory before mutations. The generator refuses to overwrite it. For regeneration use a fresh directory containing the scripts.

Six sources preserve application, pool, server messages, pg_stat_activity, pg_blocking_pids, and unrelated context. Backend identity derives from (server_id, backend PID, session ID, backend start). The analyzer derives PID 4210 from data; it does not identify why the blocking transaction remained open.

No real PostgreSQL server is started or modified. The generator and analyzer are for a fixed synthetic evidence fixture, not production diagnostics.
