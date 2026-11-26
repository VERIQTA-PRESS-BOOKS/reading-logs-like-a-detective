# VERIQTA PRESS — Production Log Investigation Rapid Card

*Companion for Appendix A; quick checks, not a replacement for case-specific source contracts.*


*Use the left column to identify the symptom of an evidence problem, and the right column to select the next check. This single card replaces competing checklists and is designed for standalone printing.*

| Finding now | Next technical action |
|---|---|
| Source identity unknown | Resolve emitter, collection path, environment; quarantine as needed |
| Invalid event schema | Isolate record; inspect source contract and transformation chain |
| Unknown event/collection clock | Check clock and stage semantics; avoid exact ordering claims |
| Event order seems impossible | Recheck operation identity, clock skew, queue and arrival times |
| Identifier collides | Add source/instance/tenant/attempt lifecycle to identity |
| Known source event absent centrally | Inspect collector, ingestion, index visibility, filters and retention |
| Search returns zero | Establish emission contract and coverage before an absence claim |
| Projection missing business row | Check projection freshness and authoritative state source |
| Two sources disagree | Validate both identity and measured boundary; retain records |
| Proposed cause lacks decisive evidence | Keep as hypothesis; define a test that could disprove it |
| Later request succeeds | Check representative outcomes and sustained business recovery |
| Intervention lacks authorization or risk bounds | Do not execute; escalate for authorized operational review |
| Evidence contains secrets or personal data | Restrict access and document necessary redaction |

**Claim stop ≠ incident stop.** A record may be valid for a narrow observation but insufficient for causal attribution, exact chronology or a disruptive change. Under urgent conditions, authorized and proportionate mitigation may proceed with documented uncertainty, operational risk, abort criteria and post-action verification.

**Final cross-check:** source provenanced; identity scoped; time meaning known; search coverage bounded; contradictions preserved; explanation matches evidence; recovery independently verified where claimed. The writable evidence register, decision record and report templates are maintained in Appendix B rather than duplicated here.

