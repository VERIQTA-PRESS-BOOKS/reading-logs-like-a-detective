# VERIQTA Chapter 2 — Validation record

**Exercise:** VQ-RLD-LAB-002, synthetic VQ-INC-002.

## Local checks
- `inspect_records.py`: six valid JSON objects in source; six in collected.
- `python3 -m json.tool evidence/application.jsonl`: expected `Extra data` failure with multiple JSON Lines objects.
- `compare_evidence.py`: record field differences, six request-instance lines and source vs observed timeout timestamps.
- Four original evidence files passed a locally generated `sha256sum -c` baseline check.
- Python scripts passed syntax compilation.
- Four engineering diagrams reconstructed in editable SVG with the VERIQTA palette.

## Limits
Synthetic representative evidence only; no production collector or dependency was executed. No inventory-side evidence and no proven root cause. Source and collector clocks unverified. Further independent source-link, platform, accessibility and print-level checks are publication gates. The approved commercial Word manuscript is not stored here.

**Terminal 2.7 correction:** Uses the executable `python3 compare_evidence.py | grep timestamp:` command rather than mislabeling raw grep output.
