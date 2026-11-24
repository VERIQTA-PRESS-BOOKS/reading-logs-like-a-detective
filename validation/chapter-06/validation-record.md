# Chapter 6 — VERIQTA validation record

**Status: local execution-verified for synthetic dataset; cross-platform and print-release QA pending.**

Host: Linux x86_64, Python 3.13.5; GNU grep, jq, ripgrep installed.

- `python3 -m py_compile`: all four Python programs passed.
- Default synthetic dataset: 60,006 physical lines, 60,005 valid JSON objects, one malformed line at 30008.
- Selected request: five records at lines 30002–30006. Literal `ERROR` search: two matches, including informational note.
- Common synthetic time base: lookup starts 14:10:00.001Z, caller timeout 14:10:00.251Z (250ms), abandonment 14:10:00.255Z, remote completion 14:10:00.421Z (420ms), note 14:10:00.430Z.
- Strict `jq -c select`: five selected records emitted, exit status 5 because of malformed input; stderr records parse error.
- Tolerant `jq -Rr fromjson?`: five records, malformed line silently skipped (not a source validation).
- `validate_jsonl.py`: `valid_records=60005 malformed_records=1`, `line=30008 error=JSONDecodeError`, exit 1.
- `aggregate_events.py`: 20,000 each for three routine categories; one each for five special categories. `unique_request_ids=60001`; malformed=1, exit 1.
- Local SHA-256 check: passed on unchanged source.
- Optional million-record extension: 1,000,006 physical lines, 156,713,459 bytes. Three-run median local elapsed times: grep-fixed 0.052766s, rg-fixed 0.022093s, jq-tolerant 2.601353s. **These are one environment's measurements and are not transferable performance rankings.**
- Three editable SVG diagrams recreated; Word file rendered to 29 pages. Independent accessibility and final cross-platform print review remain pending.
- Synthetic consistency does not independently verify production causality or response delivery.
