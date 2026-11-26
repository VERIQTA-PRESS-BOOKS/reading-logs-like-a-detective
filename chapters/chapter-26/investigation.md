# Independent investigation — Case File 003

**Initial information:** During a short interval, two payment requests returned HTTP 503. An engineer asserted that PostgreSQL was overloaded and proposed a database restart. Another payment request succeeded later. Read all seven JSONL sources and build an evidence register before making a causal claim.

1. Identify the gateway request IDs, payment operation IDs, reported outcomes, and application lifecycle records.
2. Distinguish a failed attempt to **borrow an existing pooled connection** from PostgreSQL rejecting a new connection.
3. Locate the pool snapshots and declare what `configured_max`, `checked_out`, `idle`, and `pending` mean in this fictional source.
4. Correlate connection IDs `conn-a` through `conn-d` with the borrowing operations, risk-service requests, responses, and return events. Calculate observed hold intervals.
5. Compare sampled PostgreSQL state with the pool state. Do not infer that `ClientRead` demonstrates that a specific application thread was blocked on an exact external service: the sample lacks a mapping from pool connection IDs to database backend IDs.
6. Evaluate a potentially relevant release note and distinguish it from actual effective configuration and causation.
7. Identify what independent evidence would establish whether the payment transactions held JDBC connections across external risk-service calls and why the risk-service calls took their observed time.
8. Propose a safe, authorized mitigation and matching verification: customer payment outcomes, pool pressure, connection hold times, and database health.
9. Prepare a final source-indexed incident report. Preserve uncertainty about global scope and original trigger.

**Deliverables:** event register; request-to-pool timeline; four connection-hold timelines; competing hypothesis matrix; impact boundary; discriminating tests; recommended control gates; revised incident report.
