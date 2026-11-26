# Guided incident investigation — VQ-RLD-LAB-022

1. Verify evidence checksums; retain originals and source identities.
2. Identify login success and session `sess-4a`. Distinguish authenticated technical identity from human attribution.
3. Join gateway request, authorization decision and export request via request ID, session and account. Verify permission *and resource*, not just decision.
4. Join export worker to artifact index via export and artifact IDs. Determine what each event actually reports.
5. Distinguish issued link, audit observation and independently verified external transfer.
6. Inspect the denied admin permission separately and avoid inventing an associated operation.
7. Review bounded change-registry search and unrelated approved backup as different evidence populations.
8. Run both invalid-source and valid-alternative regression tests; write a finding that preserves discrepancies and unresolved conclusions.
