# Chapter 11: The Service That Refused to Start

Use a disposable Linux VM with systemd as PID 1. Set aside the dedicated
service name and paths used in this lab. You need sudo, Python 3.10 or
later, Bash, curl, ss, namei and GNU coreutils. This edition uses the
supplied port 18081 on 127.0.0.1 for every check. If occupied, use a fresh
disposable VM with the port available.

Verify the companion with `sha256sum -c SHA256SUMS` from the extracted
root. Open `Revised lab materials/Chapter 11/` and use the supplied files.
The scripts run with Bash after extraction.

```bash
bash setup-lab.sh --local-lab-only
bash verify-readiness.sh veriqta-lab11.service http://127.0.0.1:18081/health
bash collect-startup-evidence.sh baseline
```

Type LAB11 when the installer asks. It refuses to overwrite an existing
lab identity or installation. Inspect the available resources before
retrying after a partial installation. A healthy baseline should return
zero. Verify `sha256sum -c SHA256SUMS` from each printed capture directory.

## Permission failure and recovery

Follow the chapter's fault steps on the dedicated lab configuration.
Record the fault time and confirm that the already-running process may
still serve health. Restart it and run `bash wait-for-failure.sh`.
Compare the journal and test file access as veriqta-lab11. The collector
uses sudo for path metadata and separately tests the service identity.
Failure collection should preserve the files even when it exits 2.

Restore root:veriqta-lab11 and mode 0640, then check service-user access.
Clear failed state if the unit is failed. Start the service and rerun the
readiness helper. Record recovery and collect a new capture.

## Port conflict extension

Stop the recovered lab service normally. Confirm port 18081 is free,
then start the temporary loopback HTTP server from the chapter. Verify
its listener before starting the lab unit. A normal stop does not
require reset-failed. Use the bounded failure helper again. Inspect the
journal for config_loaded and listener_bind_failed, and confirm which
process owns the socket. The temporary server's /health returns 404.

Stop the temporary server, clear the lab unit's failed state, start it,
and verify readiness. Preserve capture folders and record your findings
in investigation-notebook.md.

## Cleanup

```bash
bash cleanup-lab.sh --local-lab-only
```

Type REMOVE-LAB11 when prompted. The script removes the dedicated
completed installation and retains investigation captures. A repeat run
reports it has already been removed. If a partial installation or
unexpected files remain, inspect them before proceeding.
