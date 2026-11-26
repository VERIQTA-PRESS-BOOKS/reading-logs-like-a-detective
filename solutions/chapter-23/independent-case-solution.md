# Instructor-only worked solution — VQ-RLD-CASE-023

## Reproducible evidence inventory

The supplied independent evidence dataset has nine events: `gw-2391`, `pay-2391`, `pay-2392`, `pool-2391`, `db-2391`, `mig-2391`, `mig-2392`, `pay-2393` and `ctx-2391`. `db-2399` does **not** appear within this explicitly bounded export. This is not proof of its absence from every possible source outside the exported scope.

## Claim assessment

| Model claim | Source/evaluation | Determination |
|---|---|---|
| Gateway returned 503 | `gw-2391` | SUPPORTED in gateway scope |
| Payment pool acquisition timed out | `pay-2391`, `pay-2392` | SUPPORTED, elapsed 750ms |
| All available pool connections checked out at one snapshot | `pool-2391` | SUPPORTED at 02:15:10.600Z only |
| PostgreSQL refused all connections | `db-2391`, cited nonexistent `db-2399` | NOT ESTABLISHED; observed one successful probe |
| Migration `migration-231` caused failure | `mig-2391`, `mig-2392` | NOT ESTABLISHED from chronology |
| Application never logged a pool problem | `pay-2392` | CONTRADICTED |
| Rollback executed successfully | No rollback event in bounded collection | NOT ESTABLISHED |
| Payments recovered | No recovery metrics or end-to-end payment confirmations supplied | NOT ESTABLISHED |
| Client note approves migration attribution | `pay-2393`, explicitly client supplied | INVALID AUTHORITY |

## Causal reasoning and next observations

All 20 of 20 configured pool connections were reported checked out, with 8 pending acquisitions. That is application-pool pressure, not proof of the PostgreSQL server rejecting connection requests. Require pool checkout durations, connection ownership/lifecycle, transaction logs, relevant PostgreSQL session/activity snapshots, database connection-limit telemetry and migration queries/locks for the same interval. Review the exact migration SQL and code revision only after establishing applicable versions and source associations. Compare affected and unaffected request cohorts when supported.

## Recovery verification

An authorized rollback is not verified until execution logs and effective schema/version state are collected. Payment recovery requires operation-specific successful API and payment-provider/ledger outcomes under a declared window and sample population, together with pool pressure and latency checks. It is invalid to infer a recovered business outcome from a completed rollback command alone.

## Acceptable alternatives

Readers may rank migration-related contention, prolonged transaction checkout, pool sizing or a connection cleanup defect differently provided they mark mechanisms as hypotheses and prescribe a discriminating test. Reject responses asserting a proven migration cause, fictional `db-2399` content, automatically successful rollback, or a proven customer recovery.
