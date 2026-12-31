# Chapter 18: Centralized Logging

Verify the root companion manifest with `sha256sum -c SHA256SUMS`.
Use Bash, GNU coreutils, Python 3.10 or newer, jq, curl, Docker Engine
and Compose on an authorized disposable Linux VM.

## Recorded evidence

From the extracted Chapter 18 folder:

```bash
sha256sum -c evidence.sha256
python3 reconcile_evidence.py evidence/application-local.jsonl evidence/central-export.jsonl
python3 analyze_collector.py evidence/collector-counters.csv
```

Keep the original files separate from derived output. Compare the selected
event set separately from the collector's aggregate counters.

## Loki lab

Start the extracted Chapter 04 stack in its directory using its README.
Keep that shell for generating orders and discover its URL with
`bash validation/lab-scope.sh --url`. In a separate shell in the extracted
Chapter 18 folder, select a unique project beginning with
`veriqta-logging18-`. Use the shipped Compose and Loki files, verify the
authorized local Docker endpoint and confirm host port 13100 is free.
Follow the printed startup and bounded readiness commands.

Use a fresh request ID for each run. Capture Chapter 4 logs before
sending them to Loki. Run the supplied Python delivery utility and the
query script from Chapter 18:

```bash
python3 push_to_loki.py "$CAPTURE/orders-api.raw.log" --run-id "$RUN_ID"
bash query-loki-http.sh "$RUN_ID" "$CAPTURE/loki-query.json"
```

The query defaults to the last 15 minutes. Set LOKI_START_NS and
LOKI_END_NS to epoch nanoseconds covering the original events if needed.
Use a new output filename per query. Stop only the dedicated Loki service
for the delivery failure. A confirmed refusal can be replayed after Loki
is ready. Check the run before retrying an uncertain delivery. Verify
returned raw messages and timestamps against the original capture.

Run ordinary Compose shutdown from the Chapter 18 project. Remove its
volume only if you intentionally want to erase that disposable Loki data.
