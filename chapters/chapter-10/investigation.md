# VQ-INC-010 — Independent investigation

Request: `edge-1047`. A gateway has reported HTTP 502. Several services logged warnings or errors at the same time. Establish which events belong to the affected request, and where the strongest observed failure boundary lies.

1. Preserve files and checksums; note the difference between JSONL sources and the representative NGINX text line.
2. Identify errors/warnings first, then establish trusted request identity.
3. Distinguish gateway access from error records and inspect the synthetic enrichment basis.
4. Compare gateway `$status` and upstream attempt fields; distinguish an application response from a proxy-assigned 502.
5. Follow the application operation ID and reject different-environment collisions.
6. Document excluded database and worker events and other requests sharing client-controlled ID.
7. Run `follow_request.py` after the manual reconstruction and compare unique source positions.
8. Identify the last application milestone, earliest gateway problem, next log/reproduction, and unsupported assumptions.
9. Verify original SHA-256 checksums and submit the register and a bounded conclusion.
