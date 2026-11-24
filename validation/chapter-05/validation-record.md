# VERIQTA Chapter 5 — Technical validation record

**VQ-RLD-LAB-005, incident VQ-INC-005 (synthetic).**

## Executed locally
- Python 3 syntax compilation passed for build_evidence.py.
- Generator produced seven files: three application logs including a compressed rotation, nginx-stdout.log, journal-export.txt, location-notes.txt, and filtered-search.txt.
- Current log grep for req-8507 returned status 1 with no match.
- gzip decompression piped through grep for req-8507 returned three lines: order_received, order_committed, notification_publication_failed.
- SHA-256 check returned OK for seven files against a locally generated baseline.
- Two editable SVG diagrams were rendered for manuscript review.

## Limitations
- Synthetic instructional sources generated together; not independently captured measurements.
- Journal text is not a journalctl-readable native journal store.
- No live Docker, NGINX or systemd workload tested in this chapter.
- Application log statement order_committed does not independently confirm PostgreSQL data.
- Final cross-platform, accessible print and independent technical review remain outstanding.
