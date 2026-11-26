# Case File 002 — Reader investigation worksheet

You receive two gateway HTTP 503 outcomes for invoice creation, a later HTTP 201, a resolved monitoring alert and an early collector query returning zero records. Use only the seven source files and document every conclusion.

1. Preserve the source-file hashes and record the collection scope and source contract.
2. Build a table for each invoice request: `request_id`, `operation_id`, application lifecycle, resolver query ID, client instance, hostname, response code and gateway outcome.
3. Retrieve `col-2501` and `col-2504`. List exact `returned_event_ids` and verify their IDs exist, match the query predicate, and have matching `ingest_ack` timing before the query. A progress watermark does not prove completeness.
4. Write separate source-event and ingestion-time timelines. Explain why a 02:14 application error may be searchable after the alert resolves.
5. Evaluate whether successful DNS queries on different names or in different clients establish a universally healthy resolver.
6. Distinguish: symptom cleared; one later request succeeded; every customer recovered; underlying trigger identified; recovery intervention performed. Support each statement with source IDs or mark unestablished.
7. Produce a one-page incident finding, hypothesis matrix, evidence register, and recovery-verification plan. Identify which additional source logs would discriminate between upstream resolver failure, local resolver behavior and network conditions.

**Submission:** no assumed root cause, no invented mitigation, no instructor solution consultation. The source may support a clear immediate failure mechanism without proving its upstream trigger.
