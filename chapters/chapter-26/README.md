# VERIQTA PRESS — Reading Logs Like a Detective
## Chapter 26: Everyone Blamed the Database — Case File 003

Original, entirely synthetic, read-only investigation. Python 3.10+ standard library. No database instance, network calls or credentials required.

**Start here:** `investigation.md`. Do not begin by reading an instructor solution.

Commands from the `ch26_case` directory:

```bash
python3 -m py_compile investigate.py validate_fixture.py build_fixture.py
sha256sum -c evidence.sha256
python3 investigate.py evidence/
python3 validate_fixture.py
```

The evidence consists of seven original synthetic JSONL sources, 40 records. Each record uses a normalized fictional source schema, not a native PostgreSQL, HikariCP, or Kubernetes export. Event timestamps are UTC and assumed synchronized in this fixture. Gateway `request_completed` timestamps mean response completion. `database_snapshot` is one sampled observation and **does not establish global database health**. The change registry is not exhaustive. `connection_still_borrowed` is an application-reported attribute; the source doesn't include independent code or instrumented transaction boundaries.

**Do not re-run `build_fixture.py` in this populated folder:** it intentionally refuses to overwrite evidence. To regenerate in a clean folder, copy the script alone and run it there.

This exercise does not establish the global outage root cause; any defensible conclusion must state the request-level mechanism and the limitations of the observed sample. No production change or restart is permitted by the exercise.

## Revised source-contract verification
The analyzer validates event-specific schemas, PostgreSQL sample counts, risk-service outcomes, source identity and scoped pool-holder overlap. The holder timeline is a **partial** observation: a second pool snapshot may contain a borrower not represented in the selected lifecycle records. Only an observed holder count greater than the reported checked-out count is a demonstrated contradiction. Valid changed HTTP or probe outcomes are reported; no global causal verdict is generated.
