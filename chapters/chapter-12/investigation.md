# VQ-RLD-CASE-012 — Independent investigation

Incident: order submission recorded HTTP 500 while a database result and serialization failure were reported.

1. Preserve source checksums.
2. Identify source-specific events, operation ID and configured revision.
3. Build a causal evidence map, identifying which arrows are observed, mechanism-supported, or hypothetical.
4. Determine whether `statement_result_unknown` establishes commit or rollback (it does neither).
5. Assess whether the observed idempotency key is verified to be enforced.
6. Name the next authoritative evidence before recommending a retry.
7. Distinguish application response failure, database outcome, and upstream/client receipt.

Do not read the worked solution until after completing the case.
