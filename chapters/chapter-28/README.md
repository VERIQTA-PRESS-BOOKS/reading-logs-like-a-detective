# VERIQTA Chapter 28 — Source-Indexed Investigation Report Laboratory

**VQ-RLD-LAB-028** | Synthetic evidence, no production access. Reader-facing materials only.

These three JSONL files are **byte-identical** to the selected application, collector and gateway evidence in the Chapter 25 learner release. SHA-256 checks establish fixture integrity, not historical truth or semantic support. See `provenance.json` for the source hashes and allowed event types.

## Investigation workflow

1. `sha256sum -c evidence.sha256` — preserve the originals.
2. `python3 check_report.py evidence report.md --claims claims.json --provenance provenance.json` — mechanical report and claim audit.
3. `python3 validate_checker.py` — malformed-source and variation regression tests.
4. Inspect `claims.json`, `report.md` and the original events. Determine manually whether source fields **semantically support** each claim, and document this in `review.md`.
5. Edit your report, revise unsupported claims and preserve review status and report version.

The checker validates IDs, scoped source references, event shapes, claim metadata, field paths, preserved evidence hashes, and simple report completeness. It does **not** establish causation or independently certify any claim's meaning. `semantic_support=HUMAN_REVIEW_REQUIRED` is intentional. Submitted assessments require a completed review record.

Citation syntax in the report is `[[VQ-INC-025/application/app-2502]]`, where source is the JSONL file stem. Citations in fenced/inline code examples are not counted. Every claim in `claims.json` must be cited in the report. A claim's `source_field` provides a review target, not an assertion that its field proves the claim.

The instructor answer key is excluded from this learner package.
