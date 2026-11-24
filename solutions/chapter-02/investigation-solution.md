# Worked solution — VQ-RLD-LAB-002

**This is a synthetic evidence exercise, not a documented VERIQTA outage.**

## Established
- Both JSON Lines datasets contain six well-formed records.
- `req-6102` was recorded by `orders-api-b` and has a dependency start, timeout, and failed operation.
- `req-6103` was recorded by `orders-api-a` with a reported completion. Neither sample proves overall instance health.
- Source error event time: `2026-10-14T14:27:18.426Z`; collector observed time: `2026-10-14T14:27:20.102Z`.
- The difference of **1.676 seconds** is arithmetic only, not measured transport latency; clock synchronization has not been independently established.
- The collector's `@timestamp` comes from observation time. The original event `timestamp`, `operation`, and `duration_ms` are lost in the transformed file. Service and instance field names change.

## Initial diagnosis
The claim that the inventory service failed *before* the orders API started the dependency request is **not established**. Only the application source records are available. No inventory-side logs or trace data are supplied, and collector observation time is not the original event time.

## Additional evidence
Correlated inventory-side logs, traces, pipeline mapping configuration, collection completeness and verified clock sources. Do not invent a unique root cause.

## Defensible finding
> orders-api reported a dependency request start and later timeout. Collected records represent a transformed observation-time view of the source and omit some source fields. The evidence does not establish the remote mechanism or a failure preceding request initiation.

SHA-256 integrity checks verify file bytes against a new local baseline, not original authenticity.
