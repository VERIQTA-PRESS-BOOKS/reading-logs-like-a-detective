# Chapter 7: Reconstructing Time and Sequences of Events

From the extracted companion root on Linux or WSL2, run
`sha256sum -c SHA256SUMS`. Use Bash, Python 3.10 or later, jq, and
GNU coreutils. Open `Revised lab materials/Chapter 07/`.

## Recorded investigation

The evidence directory includes gateway.jsonl, application.jsonl,
database.jsonl, clock-offsets.json and context.txt. Read context.txt.
Use the chapter's manual checks or run:

```bash
bash run-recorded-lab.sh
```

The runner checks all five input names, creates a fresh investigation
directory, verifies the staged baseline, and reconstructs both requests.
Work from that directory. Expect 20 source events and two reconstructions
with 10 accepted records, zero rejected and 10 excluded each. The timeline
sort retains input order for ties purely for display. In req-7002, both
transaction_started and order_committed have the estimate 10:42:02.110 UTC.
The equal estimates cannot establish which occurred first.

To run the packaged reconstructor manually, use fresh output and rejection
paths for each request. The CLI opens the derived output before the
rejection file. A rejection-path collision can leave an empty derived file
and exit 2. Pick a fresh run directory before retrying. Use the printed
listings to study the code. The earlier Python examples are separate
illustrations.

Use evidence-register.csv and investigation-report.md to record findings.

## Live extension

Use the same local Docker/Compose project and exported COMPOSE_PROJECT_NAME
from the extracted Chapter 04 lab. From that folder, run:

```bash
bash "../Chapter 07/capture-runtime.sh"
```

The script verifies scope, discovers the gateway URL and submits one order.
It prints a fresh capture under Chapter 07/captures/. Use OUTPUT_ROOT to
select another destination. Relative output paths resolve from the folder
where you invoke the script.

In the capture, review http-status.txt, retrieval-status.txt and both raw
streams. Review excluded-line-numbers.txt against the original stdout.
Compare Docker runtime and application timestamps for the exact request
ID in selected.jsonl. Run `sha256sum -c SHA256SUMS` from the capture
directory. The manifest covers the raw streams, response, status and
derived files. Keep the supplied clock calibration with the recorded lab
only. Neither lab requires changing the system clock.
