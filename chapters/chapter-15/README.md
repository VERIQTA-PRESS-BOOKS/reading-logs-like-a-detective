# Chapter 15 — The Mystery Behind a 502

VERIQTA PRESS companion to *Reading Logs Like a Detective*. Synthetic evidence; **not** captured production NGINX data. Public supplementary material only; commercial manuscript is not published here.

Requirements: Python 3.10+, no external dependencies. Start inside `chapters/chapter-15`.

```bash
python3 generate_evidence.py  # only in a new disposable copy without evidence/
python3 inspect_gateway.py evidence/
python3 validate_fixture.py
cd evidence && sha256sum -c evidence.sha256
```

`gateway-access.jsonl` uses the same field names as Listing 15.1, with an additional `$connection` field to support candidate linkage. `gateway-errors.jsonl` is a normalized representation of native-style error records; no invented request ID or analyst link is inserted into its raw records. The analyzer derives associations from connection serial, request line, selected endpoint and a one-second time-window constraint, and reports the candidate pairs. It refuses multi-attempt access records instead of collapsing them; the independent case asks readers to analyze NGINX's comma-separated fields explicitly.

Caution: `$connection` identifies the client connection, not necessarily a globally unique request. Keep-alive requests can share it; the analyzer reports unresolved/ambiguous classification where candidates overlap. Source code is a teaching aid, **not** an incident response production parser. The supplied results are execution-verified synthetic classifications, not a live NGINX reproduction.

`case-files/chapter-15/independent-case.md` contains the independent assessment; solution is kept separately in `solutions/chapter-15/`.
