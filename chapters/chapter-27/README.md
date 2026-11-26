# VERIQTA PRESS — Reading Logs Like a Detective
## Chapter 27 · The Production Failure Nobody Could Explain
**Case File 004 / Final Production Case: VQ-RLD-FINAL-001**  
**Lab:** VQ-RLD-LAB-027 · **Simulation:** VQ-INC-027

This independent capstone investigates a multi-tenant order that the gateway accepted, the outbox published, the broker delivered and acknowledged, but whose fulfillment remains pending. The evidence includes three independent orders, eight source families and a deliberately scoped business contract. The reader must evaluate different meanings of success, identify the correct event identities, and distinguish the reported mechanism from global causal certainty.

All events are **original synthetic VERIQTA data**. No production infrastructure, accounts, credentials, real companies or customer records are involved.

## Run

```bash
python3 -m py_compile investigate.py validate_fixture.py
sha256sum -c evidence.sha256
python3 investigate.py evidence/
python3 validate_fixture.py
```

Requires Python 3.10+ and a local POSIX shell for `sha256sum`. The scripts use only the Python standard library and read local JSONL records. Create a separate working copy before altering evidence.

`investigate.py` reports source-correlated observations, contradictions, and a specifically identified cross-tenant deduplication-key collision. It **does not** prove fleet-wide impact, reconstruct missing code paths, or perform a fix.

## Identity contracts

`event_id` is the unique **log-record** identity. `message_id` is the distinct **business message** identity. `delivery_id` is the broker's attempt identity. `order_id` must be scoped by `tenant`. `dedupe_key` is an application-supplied duplicate-suppression value and not an authoritative message ID. The synthetic business contract requires uniqueness scoped by `(tenant, dedupe_key)`; an independent observed policy record contains only `dedupe_key`.

`fulfillment_lookup` uses a declared `complete_for_key` scope for its exact `(tenant, order_id)` query; it is not a guarantee about other orders. Broker acknowledgments indicate disposition of the delivery attempt under the fictional broker/worker contract, not a completed business projection.

## Instructor access

The public learner package excludes the separate instructor solution and scoring rubric. Assessments should reward source-specific joins and qualified findings, not an unsupported 'all the messages were processed' conclusion.


## Revision 1.0 — source contracts and interpretation

The fictional broker records `delivery_acknowledged` after the worker disposition (committed fulfillment or deliberate suppression); acknowledgement is not proof of business completion. The projection is a materialized view; `coverage=complete_for_key` proves completeness of one key lookup at its snapshot time, not source-of-truth freshness. The effective deduplication policy is source-reported and must not be misrepresented as a verified code inspection. Every operation uses tenant and order as its business identity. No live infrastructure or authoritative payment/order system was exercised.

`investigate.py` is a read-only deterministic source-audit script. Run `python3 validate_fixture.py` to reproduce malformed-source and evidence-variation tests. Source fixtures are intentionally unchanged from the original draft, with original checksums retained.
