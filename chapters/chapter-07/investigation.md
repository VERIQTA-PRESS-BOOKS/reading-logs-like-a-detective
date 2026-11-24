# VQ-RLD-LAB-007 — Independent investigation

Incident: VQ-INC-007 (synthetic)
Investigator:
Date:
Platform / Python version:

## Incident notification

A gateway records HTTP 201 for a target request. Another source reports a processing failure. A search for the request identifier returns records that may not all share an execution context. Determine the defensible relationships and remaining questions.

## Required work

1. Preserve the original evidence and record SHA-256 checksums.
2. Inventory all four files; verify that each line contains a valid JSON object.
3. Search for the target request ID. Check environment and trace-like identifiers, not merely matching text.
4. Identify whether an asynchronous job can be associated with the target HTTP operation and through which evidence fields.
5. Examine the separately constructed database audit extract; distinguish simulated consistency from independent corroboration.
6. Complete the correlation register, including unsupported or rejected candidate relationships.
7. Compare your result with correlate.py only after your independent analysis. Its timeline uses unique (source filename, physical line) identities.
8. Verify original hashes and write a finding that distinguishes recorded HTTP status, queue processing and unverified business delivery.

Do not call a matching request ID proof of causation, or the simulated database event proof of a real PostgreSQL commit.
