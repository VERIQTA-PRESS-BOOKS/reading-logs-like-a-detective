# Chapter 11 — Finding Patterns in the Noise

Companion for VERIQTA PRESS *Reading Logs Like a Detective*. Lab `VQ-RLD-LAB-011`, simulated incident `VQ-INC-011`. **Synthetic event records, not real production logs.** Manuscript not included.

## Requirements

Python 3.10+, shell, `grep`, `sha256sum`. No live NGINX, databases, cloud costs or privilege changes. All fields are normalized instructional JSONL rather than native NGINX output.

## Execute

```bash
cd chapters/chapter-11
python3 -m py_compile *.py
python3 generate_evidence.py
wc -l evidence/*.jsonl
sha256sum evidence/*.jsonl > evidence.sha256
mkdir -p working && cp -a evidence/. working/
python3 analyze_patterns.py evidence/
python3 validate_fixture.py
sha256sum -c evidence.sha256
```

The generator refuses to overwrite its originals. To experiment, modify a complete **copy** of the evidence directory; the analyzer accepts alternative valid source totals and denies invalid field identities, timestamps, duplicate IDs, and schema values. `validate_fixture.py` is the deliberately fixed regression check. Do not mix collector delivery observations with original gateway request-completion events.

## Safety and provenance

Do not claim this simulation establishes a production failure mechanism or logging completeness. Source records have one event per constructed request; collector records may repeat a source event and have later observation timestamps. `notification-worker` records have no proven association with gateway requests. There is no runtime service to recover. Preserve originals and validation results; clean only temporary working copies after reporting.
