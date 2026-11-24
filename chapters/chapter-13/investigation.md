# VQ-RLD-LAB-013 — Startup investigation

Incident: unit `veriqta-orders-api.service` is marked failed. Locate executed process attempts, refusal to start, and application diagnostics. Avoid assuming the last manager message is the first failure.

## Evidence to inventory
Record source filename, line, timestamp, producer (manager vs application), boot, environment, unit, PID and invocation identity. Document excluded context records.

## Determine manager policy
`StartLimitBurst=2`, `StartLimitIntervalSec=30s`, `RestartSec=5s`. Count allowed start *requests*, actual executed processes, and refusals separately.

## Investigate and report
Identify the observed failure boundary, which application configuration field was rejected, whether the source of its value is established, and how the current effective unit might differ from incident-time settings.

## Evidence integrity
Keep the originals and record SHA-256 checks; do not run any `systemctl restart`, `reset-failed` or destructive actions.
