# Case File 001 — Student investigation worksheet

**Do not consult `solutions/` before completing the exercise.**

1. Acquire the eight JSONL sources; record file hashes, source identities, observation window and coverage limitations.
2. Determine what `dep-2403` certifies. Find the *separate* traffic-policy record and its status/weight, and identify what it cannot prove.
3. Compare the scoped `POST /orders` operations. Do not include `GET /health` in the business-outcome denominator.
4. For every order, construct this chain using actual event IDs: `gateway request_id` → `orders-api operation_id` → `inventory_request_sent downstream_request_id` → `identity token_id` → `inventory authorization_result` → `application outcome` → `gateway response`.
5. Compare the release manifest with the issuer's observed token properties. Locate the one-instance runtime observation and state its scope.
6. Assess the inventory-cache warning and database probe. Identify which exact request-level observation links or fails to link each to the incident.
7. Propose competing causal explanations; for each, identify corroboration, contradiction, and discriminating evidence.
8. Assess whether rollback is justified, whether it occurred, and how recovery would be verified.
9. Write a source-cited report with confirmed request-level mechanism, bounded attribution, unresolved fleet impact, and no invented recovery.

## Evidence register (copy per material observation)
| Source / file | Event ID | UTC time | Correlation IDs | Observation | Scope or gap |
|---|---|---|---|---|---|

## Join worksheet
| Operation | Gateway event/request | Orders started/sent/final | Token issue/id/audience | Inventory event/decision/audience | Revision | Source confidence |
|---|---|---|---|---|---|---|

## Hypothesis matrix
| Hypothesis | Supporting event IDs | Counter-evidence | Next discriminating test | Assessment |
|---|---|---|---|---|

## Closure checklist
- [ ] The report describes what deployment success does and does not mean.
- [ ] The three POST operations are reconstructed from original logs.
- [ ] Gateway, application, identity and inventory identifiers match.
- [ ] The instance-scoped runtime observation is not described as fleet-wide.
- [ ] The context warning and database probe have not been promoted into causal findings.
- [ ] No measured incident rate is inferred from the selected sample.
- [ ] No rollback or customer recovery is claimed absent new evidence.
