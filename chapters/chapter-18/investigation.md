# Guided investigation — VQ-RLD-LAB-018

1. Preserve the six original source files and their SHA-256 digests.
2. Locate the `acq-018-c` acquisition start and timeout.
3. Associate the two occupied pool handles with application checkout records.
4. Compare backend server, session ID and start time against database sources.
5. Read PostgreSQL lock messages, activity snapshots, then blocking-function results as separate sources.
6. Identify the blocker from evidence rather than assuming a PID.
7. Explain why a successful unrelated health query cannot prove the affected acquisition was possible.
8. Distinguish the observed lock-to-pool chain from the unresolved origin of the open transaction.

The source data is original synthetic material, not captured PostgreSQL production evidence.
