# Chapter 12 — The First Error Is Not Always the Cause

VQ-RLD-LAB-012 and VQ-RLD-CASE-012 use **synthetic evidence** only. No real NGINX, database or connection-pool behavior was executed.

Run from this directory:

```bash
python3 -m py_compile generate_evidence.py inspect_chain.py validate_fixture.py
python3 generate_evidence.py
python3 inspect_chain.py evidence/guided --request-id req-1212
python3 validate_fixture.py
sha256sum -c evidence.sha256
```

The generator refuses to overwrite existing evidence. Evidence checksums in `evidence.sha256` were computed locally against the generated source files. The independent case evidence is at `evidence/independent/`; its solution is in `solutions/chapter-12/`.

The inventory timeout and caller deadline are associated but not proven causally connected. The independent order-write result remains unknown. **Do not retry a potentially committed write without reconciliation or a verified idempotency contract.**
