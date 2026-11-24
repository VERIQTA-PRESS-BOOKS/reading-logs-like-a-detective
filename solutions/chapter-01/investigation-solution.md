# Worked solution — VQ-RLD-LAB-001

**Synthetic case; no confirmed real-world failure mechanism. Read only after doing the assessment.**

## Established observations

- NGINX recorded HTTP 504 for `req-2041` at 10:15:02Z, `req-2044` at 10:15:05Z, and `req-2047` at 10:15:08Z.
- The orders application subsequently recorded inventory-dependency timeouts for those IDs at 10:15:03Z, :06Z and :09Z.
- The inventory logs show `req-2042` was received and completed with status 200 and process-level health checks also returned status 200. NGINX reports a successful HTTP 201 for req-2042.
- The available inventory file contains no entries matching the three failed IDs. This **does not prove** that the requests never reached the service.
- Configuration context gives NGINX a 2-second upstream read timeout, the application a 3-second dependency deadline and no automatic cancellation upon client disconnect.
- The first successful `req-2038` is an example recorded baseline, not a statistically sufficient normal-performance sample.

## Assessment

The initial diagnosis of complete inventory-service unavailability is **not established**. At least one successful inventory operation occurred in the affected window. However, this does not exclude intermittent remote failure, selective connection problems, poor performance for specific operations, logging gaps, or other mechanisms.

Distinct proxy and application timeout boundaries **plausibly** explain why NGINX reported 504 responses before later application errors. This interpretation assumes meaningful clock alignment and effective configuration; neither proves the underlying cause. Second-resolution timestamps and unverified synchronization limit precision.

## Other explanations consistent with the evidence

Network/intermediary delay or lost response; intermittent inventory workload delay; local orders API scheduling delay; ineffective or altered timeout configuration; incomplete inventory log capture; broken ID propagation.

## Recommended next evidence

Correlated distributed traces and request IDs; network/connection telemetry; complete inventory source records and collector health; per-request latency distributions; effective NGINX and client configuration; clock synchronization; safely controlled reproduction. Do not restart services merely because their name appears in an error.

## Defensible preliminary finding

> The orders API recorded three inventory dependency timeouts corresponding to NGINX HTTP 504 responses. The available inventory logs also show a successful request during the affected period, and contain no matching entries for the three failed requests. The available evidence does not establish complete inventory-service unavailability or a unique root cause. Different timeout boundaries may explain the order of recorded events. Additional correlated evidence is required.

## Preservation caveat

SHA-256 comparisons verify unchanged file contents relative to a user-created baseline. They do not independently establish provenance or completeness of synthetic records.
