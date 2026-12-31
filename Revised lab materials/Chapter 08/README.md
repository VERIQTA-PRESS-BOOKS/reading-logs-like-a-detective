# Chapter 8: Follow the Request, Not the Error

Extract the companion on Linux or WSL2. From the extracted root, run
`sha256sum -c SHA256SUMS`. Open `Revised lab materials/Chapter 08/`
in Bash. Use Python 3.10 or later, jq, awk and GNU coreutils.

## Recorded investigation

Check that evidence/ contains gateway.jsonl, application.jsonl,
database-audit.jsonl, orders-snapshot.csv, worker.jsonl, traces.jsonl
and context.txt. The order snapshot contains the printed six-column
header and three data rows. Read context.txt before correlating records.

```bash
head -n 1 evidence/orders-snapshot.csv
wc -l evidence/orders-snapshot.csv
sha256sum evidence/* > evidence.sha256
mkdir working
cp -a evidence/. working/
sha256sum -c evidence.sha256
python3 correlate_request.py --request req-8801 --output request-evidence.jsonl \
    working/*.jsonl working/orders-snapshot.csv
python3 correlate_request.py --request req-8801 --include-workflow \
    --output workflow-evidence.jsonl working/*.jsonl working/orders-snapshot.csv
sha256sum -c evidence.sha256
```

Expect four physical lines in the snapshot, including the header.
The request and workflow runs read 47 total input records and match 13
and 28 records, respectively. The script rejects a missing or unexpected
snapshot header. Use fresh output filenames on repeat runs. Treat matches
as candidate evidence within the selected source scope. Review source_file,
source_line and matched_on. Use the editable map and report templates.

## Live extension

Start the extracted Chapter 04 lab following its README. Keep its
authorized local Docker endpoint and exported COMPOSE_PROJECT_NAME.
From the Chapter 04 folder in the same Bash session, run:

```bash
bash "../Chapter 08/run-live-lab.sh"
```

The script discovers the gateway, verifies readiness, submits one order,
and writes a fresh capture under Chapter 08/captures/. Set OUTPUT_ROOT
to use another destination. Relative paths resolve from your invocation
directory. From the printed capture directory, verify the complete
collection using `sha256sum -c SHA256SUMS`. Inspect the saved HTTP status,
response, retrieval statuses, raw streams, matched records, PostgreSQL row
and Redis queue observation. The initial worker capture is preserved if
additional captures are needed while processing completes.

## Optional tracing simulation

From Chapter 08, install the tested dependencies in a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-tracing.txt
python instrumented_app.py
```

In another terminal:

```bash
curl -sS -X POST http://127.0.0.1:8081/orders \
    -H 'X-Request-ID: req-trace-001' \
    -H 'traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-1111111111111111-01'
```

Expect HTTP 201 and a simulated response. Inspect the four application
records and exported spans. The two request lifecycle events share the
server span. Each simulated internal operation has its own child span.
Verify the incoming parent ID on the server span. Exit the app with Ctrl+C.
