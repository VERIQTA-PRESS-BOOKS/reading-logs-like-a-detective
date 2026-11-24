#!/usr/bin/env python3
"""Build deliberately incomplete synthetic VERIQTA evidence for VQ-RLD-LAB-005."""
from pathlib import Path
import gzip

root = Path(__file__).resolve().parent / "evidence"
if root.exists():
    raise SystemExit("Evidence already exists. Preserve it before rebuilding.")
host = root / "host/var/log/veriqta"
container = root / "container"
host.mkdir(parents=True)
container.mkdir(parents=True)
(host / "orders-api.log").write_text(
    "2026-10-14T14:16:01Z INFO request_id=req-8510 event=order_received\n"
    "2026-10-14T14:16:01Z INFO request_id=req-8510 event=order_committed\n",
    encoding="utf-8",
)
(host / "orders-api.log.1").write_text(
    "2026-10-14T14:15:02Z INFO request_id=req-8509 event=order_received\n"
    "2026-10-14T14:15:02Z INFO request_id=req-8509 event=order_committed\n",
    encoding="utf-8",
)
with gzip.open(host / "orders-api.log.2.gz", "wt", encoding="utf-8") as out:
    out.write(
        "2026-10-14T14:12:01.100Z INFO request_id=req-8507 event=order_received\n"
        "2026-10-14T14:12:01.130Z INFO request_id=req-8507 event=order_committed\n"
        "2026-10-14T14:12:01.145Z ERROR request_id=req-8507 event=notification_publication_failed error_type=ConnectionError\n"
    )
(container / "nginx-stdout.log").write_text(
    "time=2026-10-14T14:12:01+00:00 request_id=req-8507 method=POST uri=/orders status=503 upstream_status=503\n"
    "time=2026-10-14T14:16:01+00:00 request_id=req-8510 method=POST uri=/orders status=201 upstream_status=201\n",
    encoding="utf-8",
)
(root / "journal-export.txt").write_text(
    "# Ordinary synthetic text; NOT a native systemd journal export.\n"
    '2026-10-14T14:11:59Z unit=unrelated.service message="scheduled job finished"\n',
    encoding="utf-8",
)
(root / "location-notes.txt").write_text(
    "Synthetic VQ-INC-005: legacy file logging plus separately constructed NGINX stdout extract.\n"
    "Not a live Chapter 4 Docker Compose reproduction.\n"
    "The journal illustration is not a complete journal query.\n"
    "Clock synchronization, source authenticity and PostgreSQL state are not independently verified.\n"
    "File timestamps and inode times are not reliable incident event-time boundaries.\n",
    encoding="utf-8",
)
(root / "filtered-search.txt").write_text(
    "# Partial extract of only the current application log, not the entire evidence corpus.\n"
    "2026-10-14T14:16:01Z INFO request_id=req-8510 event=order_received\n",
    encoding="utf-8",
)
print("Generated", sum(p.is_file() for p in root.rglob("*")), "files")
