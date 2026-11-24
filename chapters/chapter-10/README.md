# Chapter 10 — Follow the Request, Not the Error

VQ-RLD-LAB-010 is a synthetic independent investigation. The commercial book manuscript is not publicly committed. No live NGINX, PostgreSQL, Python service, Docker application, or customer request was executed.

Requirements: Python 3.10+, GNU-compatible `sha256sum`, shell, grep; jq optional.

Run from `chapters/chapter-10/`:

```bash
python3 -m py_compile generate_evidence.py follow_request.py validate_fixture.py
python3 generate_evidence.py
wc -l evidence/*.jsonl
sha256sum evidence/* > evidence.sha256
python3 follow_request.py evidence/ --edge-id edge-1047 --environment prod
python3 validate_fixture.py
sha256sum -c evidence.sha256
```

The generated packet contains six structured JSONL sources (17 records) and one separate representative NGINX-style log line. The normalized NGINX error JSON is fabricated with an explicit synthetic enrichment field; NGINX does not generally place `$request_id` in its native error-log line. The source demonstrates a production/staging operation-key collision and a duplicated client-controlled request ID. The analyzer excludes out-of-scope records and rejects same-environment conflicting parents and malformed JSON.

Work through `investigation.md` and `request-journey-register.md` before consulting the solution under `solutions/chapter-10`. Preserve originals before regeneration; the generator refuses to overwrite existing evidence.
