# Chapter 20: Investigating Suspicious Activity

Run `sha256sum -c SHA256SUMS` from the extracted ZIP root and open
`Revised lab materials/Chapter 20`. Use Python 3.10+, Bash, jq, grep and
GNU coreutils on a disposable authorized Linux host.

## Recorded evidence

```bash
RUN=$(bash prepare-security-evidence.sh) || exit 1
cd "$RUN"
python3 reconstruct_security_timeline.py
```

The helper generates a new archive in a private run directory, checks the
eight original inputs and makes separate working copies. It copies the
offline Kubernetes audit fixture into offline/ as well. Recheck the
archive with `(cd evidence && sha256sum -c SHA256SUMS)`. Use a fresh
run if repeating the timeline output. The prebuilt synthetic-run is an
additional reference.

## Local triage

Use the book's read-only commands on an authorized disposable Linux VM.
From the extracted Chapter 20 folder, run
`bash collect-security-triage.sh --authorized-local-host`.
Type COLLECT20 to confirm. Verify the manifest in the printed capture
directory. Inspect metadata/commands.tsv before drawing conclusions.

Full audit status and rules require auditctl and authorized access to
the kernel audit subsystem. On a restricted VM, nonzero audit status is
an expected limitation. A missing tool can report 127, and insufficient
kernel permissions can fail even when the binary is installed. The
collector preserves the other observations and returns 2 for partial
collection. Do not weaken permissions or change audit rules to make the
test pass. Protect the resulting capture.

## Offline Kubernetes review

Use offline/kubernetes-audit.jsonl from the prepared run. Filter the
synthetic audit responses for denied and successful Secret access.
This exercise does not contact a Kubernetes cluster or retrieve Secrets.
