# Chapter 9: Finding Patterns, Anomalies and Hidden Clues

Extract the companion on Linux or WSL2. Verify the companion from the
extracted root with `sha256sum -c SHA256SUMS`, then open
`Revised lab materials/Chapter 09/` in Bash. Use Python 3.10 or later,
jq, awk and GNU coreutils. All three Python scripts are supplied.

## Recorded investigation

```bash
python3 generate_evidence.py
for name in gateway.jsonl application.jsonl pool.jsonl scheduler.jsonl dependencies.jsonl context.txt
do
    test -f "evidence/$name" || { printf 'Missing %s\n' "$name" >&2; exit 1; }
done
sha256sum evidence/* > evidence.sha256
mkdir working
cp -a evidence/. working/
sha256sum -c evidence.sha256
```

Expect 120,769 JSONL records plus context.txt. Follow the chapter's
manual steps to create minute-summary.txt. Run `python3 analyze_patterns.py`
from the same directory to create pattern-report.json. Compare the
reference hour and incident hour, then check the twelve affected minutes
and the 300-second median gap between those minute buckets.

The analyzer counts minutes in which refresh and failures were both
observed. It scopes refresh observations to the fixture's cache-refresh
service on orders-api-b. Use the representative request and the
scheduler and pool records to evaluate the proposed mechanism.

From the lab directory, verify the original evidence and both derived
files after completing the manual and automated steps.

```bash
sha256sum -c evidence.sha256
sha256sum minute-summary.txt pattern-report.json > derived.sha256
sha256sum -c derived.sha256
```

Keep evidence/ as your original baseline. To run the full lab again,
extract a fresh copy of the ZIP into a new directory. To rerun only the
analyzer, keep your working files and move the existing report to a
unique name first. The scripts refuse to replace existing outputs.

## Local contention exercise

```bash
python3 reproduce_contention.py
```

The two assertions check slot acquisition when refresh holds 20 or five
of 20 slots. This is a local semaphore model. Read its results alongside
the recorded lab and use the editable report and results templates.
