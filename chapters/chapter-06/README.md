# Chapter 6 — Reading a Million Lines Without Reading Everything

VQ-RLD-LAB-006 uses **synthetic** evidence. No production customer data, cloud account or Docker service is needed.

Run from `chapters/chapter-06`:

```bash
python3 generate_evidence.py
wc -l evidence/events.jsonl
sha256sum evidence/events.jsonl > evidence.sha256
mkdir -p working
cp evidence/events.jsonl working/events.jsonl
grep -n 'ERROR' working/events.jsonl
grep -Fn '"request_id":"req-8607"' working/events.jsonl
python3 validate_jsonl.py working/events.jsonl  # intentionally nonzero
python3 aggregate_events.py working/events.jsonl # intentionally nonzero
sha256sum -c evidence.sha256
```

To capture a strict jq failure:

```bash
set +e
jq -c 'select(.request_id == "req-8607")' working/events.jsonl > working/strict.jsonl 2> working/strict.stderr
status=$?
set -e
printf 'status=%s\n' "$status"
```

**Optional scale exercise:** `python3 generate_evidence.py --normal 1000000 --output working/events-million.jsonl`, then run `python3 benchmark_search.py working/events-million.jsonl --runs 5`. All measured times are environment-specific, not recommendations for production query performance.

Answers are held separately under `solutions/chapter-06`. The book's full commercial manuscript is NOT committed to this repository.
