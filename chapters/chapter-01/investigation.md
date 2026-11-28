# VQ-RLD-LAB-001 — The Error That Misled the Engineer

**Incident:** VQ-INC-001
**Environment:** Simulated VERIQTA order-processing platform
**Difficulty:** Beginner–intermediate
**Estimated duration:** 35–50 minutes
**Cost:** None

## Incident notification

Some order requests return HTTP 504. The first operations assessment claims: “The inventory service appears to be unavailable. Application logs contain repeated inventory timeout errors.”

Your objective is to determine what this evidence actually establishes before escalating to the inventory team. The dataset is intentionally incomplete.

## Steps

1. Preserve original evidence and create a checksum baseline using `python3 ../../tools/preserve_evidence.py evidence working evidence.sha256`.
2. Keep a trusted copy of the checksum baseline independently under controlled custody; do not replace it during repeat runs.
3. Review successful recorded path: `grep 'req-2038' working/application.log`.
4. Find three reported application failures: `grep 'ERROR' working/application.log`.
5. Examine NGINX HTTP outcomes: `grep 'status=504' working/nginx-access.log`.
6. Check `cat working/nginx-error.log` for the stage of upstream communication involved.
7. Examine `cat working/inventory-service.log`, then search for the three failed IDs with `grep -E 'req-2041|req-2044|req-2047' working/inventory-service.log`; inspect `echo $?`.
8. Complete [the evidence register](evidence-register.md) and the report below.
9. Verify original evidence with `sha256sum -c evidence.sha256`.

## Eight assessment questions

1. Which customer requests are recorded as unsuccessful?
2. Which component returned the HTTP 504 responses?
3. What condition did the application report?
4. Was the inventory service completely unavailable throughout the failure period?
5. Does the absence of matching inventory records establish that the failed requests never arrived?
6. How might the two configured timeout values explain the order of recorded failures?
7. What additional evidence is required to establish an underlying cause?
8. Would restarting the inventory service be justified by this evidence alone?

## Preliminary Investigation Report

Incident: VQ-INC-001
Investigator:
Date:

### Reported impact

### Evidence examined

### Established observations

### Assessment of the initial diagnosis

### Unresolved questions

### Recommended next investigative actions

### Confidence and limitations

**Do not invent a root cause.** The supplied logs do not include network telemetry, complete dependency traces, independently verified clock synchronization, or exhaustive inventory records.
