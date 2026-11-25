# Separate guided solution — Chapter 18

The application checked out conn-a to PostgreSQL backend 4311 and conn-b to backend 4312. Their shared server identity, backend start and respective session IDs match the PostgreSQL records. The snapshot of the same pool shows 2 of 2 connections occupied, no idle connection, and one pending acquisition `acq-018-c`. Each backend waits on a transaction lock. Independent blocking-function results identify backend 4210; the server-style lock messages agree. Backend 4210 is observed idle in transaction.

Request req-c waited 2,000 ms for a pool slot and timed out before acquiring one. The available records support a link from occupied pool connections to database lock waits, but do not establish why backend 4210 retained its transaction or whether an application bug, workload, or other cause created it.

Independent case answer: the client-side deadline expired at 800 ms; the server logged a statement duration of 1150 ms. A client cancellation request with unknown delivery status is not a confirmed cancellation. A statement-duration record and later idle observation do not prove a committed business-state change. Confirm transaction outcome via reliable transaction history and business-state evidence before any non-idempotent retry.
