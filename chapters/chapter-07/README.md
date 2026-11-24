# Chapter 7 — Continuing the Investigation Across Related Records

**VQ-RLD-LAB-007** is a free, reproducible **synthetic** JSON Lines investigation. It does not capture a live Chapter 4 Compose application. The Chapter 4 implementation does not provide this chapter's synthetic trace IDs, job IDs or database-audit records.

Requirements: Python 3, a Linux-compatible shell, grep, sha256sum, optionally jq.

Run from chapters/chapter-07:

    python3 generate_evidence.py
    wc -l evidence/*.jsonl
    find evidence -type f -exec sha256sum {} + > evidence.sha256
    mkdir -p working && cp -a evidence/. working/
    grep -nF '"request_id":"req-8707"' evidence/*.jsonl
    python3 correlate.py evidence/
    sha256sum -c evidence.sha256

The scripts report candidate associations and validate data shape, not production truth. Build an independent correlation register before running correlate.py or reading the worked solution.

The four source extracts are all fabricated by the generator. The file synthetic-db-audit.jsonl models an application-facing database audit projection; it is NOT a native PostgreSQL audit output and provides no independently verified database state.
