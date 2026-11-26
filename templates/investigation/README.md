# Appendix B — Investigation Worksheets and Report Templates

**Book:** Reading Logs Like a Detective — An Engineering Playbook for Investigating Production Failures
**Edition:** Edition 1 | **Template version:** 1.0

Six reusable, blank Markdown forms: evidence-register, hypothesis-matrix, request-timeline, claim-evidence-register, investigation-report, technical-handoff. Fill them against authorized, preserved production logs. Never publish incident secrets or private customer data here.

Identifiers `E-001`, `H-001`, `C-001`, `T-001` are local to an incident. Evidence entries must resolve `E-001` to source/collection + native event ID + actual incident scope, consistent with the Chapter 28 `[[VQ-INC-025/application/app-2502]]` citation contract. A reviewer still determines the meaning and causal support of a cited source.

Optional consistency checker: `python3 validate_investigation.py example/manifest.json`. It checks local IDs, cross-references and basic structure of a JSON-formatted register export; it does not parse Markdown or verify causal truth. See `example/README.md`. The Markdown forms can be used without this checker.

Appendix A is the desk reference for interpreting evidence; Chapter 28 teaches the report method; Appendix B provides fields, not repeated lessons. Chapter 29 discusses decisions from these findings. No paid manuscript or instructor answers are included here.
