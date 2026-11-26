# INSTRUCTOR ONLY — 100-point scoring rubric

| Criterion | Points | Full-credit observable behavior |
|---|---:|---|
| Source integrity and provenance | 15 | Eight files verified, source/event identities and bounded UTC interval recorded; recognizes synthetic evidence scope |
| Deployment and traffic semantics | 15 | Separately cites dep-2403 and route-2401; readiness does not cover inventory; no measured traffic-rate inference |
| Cross-service joins | 25 | Reconstructs all three orders with exact request, operation, token, downstream, revision, response and chronology links; identifies mismatch |
| Hypothesis discrimination | 20 | Compares token-audience mechanism with cache, database and gateway alternatives, citing supporting/contradictory records and gaps |
| Mitigation and recovery | 15 | Proportionate authorized action with per-boundary source verification; no invented rollback/recovery |
| Report | 10 | Concise, technically precise, source-cited, distinguishes observation, inference and uncertainty |
| **Total** | **100** | |

**Partial-credit rules:** For source joins, award up to 10 for correct joins on only one failed request, another 8 for successful control operation, another 7 for the second failed operation and complete revision comparison. For hypotheses, award up to 12 for explaining the observed mechanism, 5 for distinct alternatives, 3 for missing evidence. For verification, award 8 for safe action recommendation, 7 for verifiable success criteria.

**Major penalties:** A report inventing a completed rollback or confirmed global recovery cannot receive more than 60. A report mistaking a selected sample for full fleet failure rate cannot receive more than 75. A narrative with no event IDs cannot earn full cross-service points even if it guesses the mechanism.
