# Chapter 6: Reading a Million Lines Without Reading Everything

Extract the ZIP on Linux or WSL2. Run `sha256sum -c SHA256SUMS` from
the extracted root. Open `Revised lab materials/Chapter 06/` in Bash.
Use Python 3.10 or later, GNU grep, sed, coreutils, a compatible awk
and jq. Install ripgrep to reproduce all four benchmark rows.

## Recorded investigation

Use the four supplied Python files from this directory. The earlier
short examples in the chapter illustrate commands using printed samples.

```bash
python3 generate_evidence.py
sha256sum evidence/events.jsonl > evidence.sha256
mkdir working
cp -a evidence/events.jsonl working/
sha256sum -c evidence.sha256
```

Follow the chapter's searches. Expect 60,006 physical lines and five
records for req-8607. The strict jq command returns a parse error after
emitting useful partial output.

The validator and aggregator both return status 1 for the intentionally
malformed record. Use this form if your shell stops on error:

```bash
run=$(mktemp -d ./analysis-XXXXXXXX)
rc=0
python3 validate_jsonl.py working/events.jsonl \
    --rejected "$run/rejected-records.jsonl" || rc=$?
test "$rc" -eq 1
rc=0
python3 aggregate_events.py working/events.jsonl --request req-8607 \
    > "$run/aggregate-report.txt" 2> "$run/aggregate-errors.log" || rc=$?
test "$rc" -eq 1
```

Check that the rejection points to line 30007. Use a fresh run directory
each time. Keep validate_jsonl.py beside the aggregator and the benchmark.

For the optional million-line benchmark:

```bash
python3 generate_evidence.py --normal 999994 --output evidence-large/events.jsonl
sha256sum evidence-large/events.jsonl > evidence-large.sha256
python3 benchmark_search.py evidence-large/events.jsonl --repeats 3
sha256sum -c evidence-large.sha256
```

All four methods should find five records. Structured Python also reports
one rejection. Recheck the original checksum and use evidence-register.csv
and investigation-report.md to document what you found.

## Live extension

Start the extracted Chapter 04 lab using its README. Keep the same
exported COMPOSE_PROJECT_NAME. From that folder, run:

```bash
bash "../Chapter 06/run-live-lab.sh"
```

The script verifies the local Compose project and discovers the gateway
URL. It generates five orders in that project and writes a fresh capture
under Chapter 06/captures/. Set OUTPUT_ROOT to select a different
destination. Relative output paths are resolved from your invocation
directory. Inspect the captured API, gateway and worker output, verify
the exact five IDs in completions.tsv and check the selected request's
application milestones and processed notification. Review
retrieval-status.tsv, all stderr files and excluded-line-numbers.txt.
The excluded line numbers index the original Orders API stdout.

From the printed capture directory, run `sha256sum -c SHA256SUMS`.
The manifest covers the raw streams, diagnostics and derived files.
