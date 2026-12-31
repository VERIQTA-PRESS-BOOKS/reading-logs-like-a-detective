# Chapter 5: Finding Logs When Nobody Knows Where They Are

From the extracted companion root, run `sha256sum -c SHA256SUMS`.
Open `Revised lab materials/Chapter 05/` in Bash. Use Python 3 and the
GNU coreutils, findutils, grep and gzip utilities for the recorded lab.

## Recorded investigation

```bash
python3 build_evidence.py
find evidence -type f -print0 | sort -z | xargs -0 -r sha256sum > evidence.sha256
mkdir working
cp -a evidence/. working/
sha256sum -c evidence.sha256
```

Expect 14 verified files. Keep evidence/ as your baseline and use working/
for searches. Follow the chapter walkthrough and verify the baseline again.
Use evidence-register.csv and investigation-report.md for your findings.

## Live extension

Use the same authorized local Docker/Compose project and exported
COMPOSE_PROJECT_NAME you used in Chapter 4. Follow the Chapter 04 README
to start it if necessary. From the extracted Chapter 04 folder, run:

```bash
BASE_URL=$(bash validation/lab-scope.sh --url) || exit 1
export BASE_URL
```

Use "$BASE_URL/orders" for the chapter transaction. Wait a bounded period
for the matching notification_processed event and verify the persisted row.
Then collect evidence from that same shell:

```bash
LAB_DIR="$PWD" bash "../Chapter 05/capture_lab_evidence.sh" 30m
```

The output defaults to Chapter 05/captures/. To select an alternate
destination, set OUTPUT_ROOT. Relative paths are resolved from your
invocation directory. From the capture directory printed by the script,
run `sha256sum -c metadata/SHA256SUMS`. Expect eight raw files, plus the
context, status and retrieval diagnostics in the checksum manifest.
Review the status TSV before interpreting an empty file. Exit status 2
means one or more retrievals failed and the partial capture was retained.
