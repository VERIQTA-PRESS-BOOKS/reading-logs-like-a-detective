# VQ-RLD-LAB-004 — Laboratory Investigation Report

Investigator:
Date:
Host OS:
Docker Engine / Compose versions:
Repository revision:

## Healthy baseline
Liveness:
Readiness:
HTTP 201 order ID:
PostgreSQL row:
Worker event:

## Failure
Redis stop:
Liveness:
Readiness:
Failed order request ID:
HTTP 503 and order ID:
PostgreSQL row after 503:
Application / worker / proxy evidence:

## Hypotheses and limits
Observation:
Alternative explanation:
Discriminating test:
Result:
Confidence:

## Recovery
Evidence preservation:
Redis restart:
Readiness:
New order smoke test:
Possible missing queue events:

## Reset
Volumes retained/deleted:
Evidence archived:
