# INSTRUCTOR ONLY — Case File 001 worked investigation

## Bounded conclusion
For the selected operations the immediate failure mechanism is an inventory authorization rejection. `rev-24b` orders `order-2401` and `order-2403` are associated with issued tokens whose audiences are `inventory-admin`, while `inventory-service` expects `inventory-service`, and reports `deny`, `403`, `audience_mismatch`. The orders application reports mapping that denial to `503`, and the gateway reports `503`. The selected `rev-24a` operation `order-2402` uses `inventory-service`, receives allow/200, records `order_created`, and returns 201. This supports a request-level, revision-associated authorization mechanism; it does not establish full fleet impact, configuration provenance beyond shown sources, or successful remediation.

## Reproduction / evidence chain
- `dep-2401` (rollout started), `dep-2402` (two ready replicas), `dep-2403` (controller success) are *deployment status*; `route-2401` separately records configured **20% weight** for `rev-24b`, not measured effective request percentage. `/ready` has no inventory authorization step.
- Failed `order-2401`: `gw-2401` (`req-2401`, `rev-24b`, 503), `ord-2401` (start), `ord-2402` (`inv-2401`), `id-2401` (`tok-2401`, `inventory-admin`), `inv-2401e` (token and downstream request matched, `deny`, 403, audience mismatch), `ord-2403` (`order_rejected`, 503).
- Successful `order-2402`: `gw-2402` (`req-2402`, `rev-24a`, 201), `ord-2420` (start), `ord-2404` (`inv-2402`), `id-2402` (`tok-2402`, `inventory-service`), `inv-2402e` (`allow`, 200), `ord-2405` (`order_created`, 201).
- Failed `order-2403`: `gw-2403` (`req-2403`, `rev-24b`, 503), `ord-2430` (start), `ord-2406` (`inv-2403`), `id-2403` (`tok-2403`, `inventory-admin`), `inv-2403e` (`deny`, 403, audience mismatch), `ord-2407` (`order_rejected`, 503).
- `cfg-2401` old declared token audience `inventory-service`; `cfg-2402` new declared `inventory-admin`; `cfg-2403` effective observation of `inventory-admin` on **orders-b-01 only**, not every pod. Identity-service issuance independently corroborates new-revision per-request token audience.
- `ctx-2401` background cache refresh belongs to `refresh-24`, not any investigated order. `ctx-2402` is one successful database probe; neither establishes cause.

## Competing hypotheses
Audience mismatch is directly reported as the reason for inventory authorization denial, with corroborating token and manifest evidence. General cache saturation lacks an operation-level correlation and does not explain the recorded denial reason. Database outage is not supported by relevant request-level data. Gateway mapping contributes to the customer-visible HTTP status but does not independently explain the downstream rejection. Another concurrent mechanism remains possible elsewhere in the fleet and is not excluded by this bounded sample.

## Mitigation and verification
Recommend incident-command review of stopping or shifting canary traffic after checking rollback compatibility. No rollback occurs in the supplied dataset. A subsequent claim of recovery must be verified through recorded routing-policy state, effective revision configuration across instances, new token audiences, inventory authorization, successful order creation with authoritative business state, and representative post-change customer requests over an agreed observation period.

## Acceptable alternative conclusions
Accept a cautious conclusion identifying source-reported token-audience mismatch as the immediate *observed* denial mechanism while refraining from declaring why the wrong config reached every affected instance. Accept explicit uncertainty about deployment causal attribution if the reader identifies the event IDs and the missing fleet-wide evidence. Do not accept causal database or cache claims without correlated evidence.

## Critical errors / disqualifiers
Invented rollback or recovered customers; citing deployment success as successful business operation; calling 20% routing weight the measured failure rate; conflating application 503 with inventory 403; claiming all pods used a configuration based on one runtime snapshot; accepting mismatched `request_id`, `downstream_request_id` or `token_id` without qualification.
