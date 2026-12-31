
import hashlib
import json

from datetime import datetime, timedelta, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "evidence"

EVIDENCE.mkdir(exist_ok=False)

HOST = "orders-prod-02"
DAY = "2025-11-09"


def record(time, event, **fields):
    return {
        "timestamp": f"{DAY}T{time}Z",
        "host": HOST,
        "event": event,
        **fields,
    }


def write_jsonl(name, records):
    with (EVIDENCE / name).open(
        "x", encoding="utf-8"
    ) as output:
        for item in records:
            output.write(
                json.dumps(
                    item,
                    separators=(",", ":"),
                ) + "\n"
            )


authentication = [
    record(
        "01:45:00.000",
        "authentication_succeeded",
        principal="deploy",
        source_ip="10.20.1.15",
        method="public_key",
        session_id="baseline-2000",
        session_type="automation",
    )
]

start = datetime(
    2025, 11, 9, 2, 10,
    tzinfo=timezone.utc,
)

accounts = [
    "admin",
    "test",
    "guest",
    "operator",
]

for index in range(60):
    moment = start + timedelta(seconds=index * 5)

    authentication.append({
        "timestamp": moment.isoformat(
            timespec="milliseconds"
        ).replace("+00:00", "Z"),
        "host": HOST,
        "event": "authentication_failed",
        "principal": accounts[index % len(accounts)],
        "source_ip": "203.0.113.77",
        "method": "password",
        "reason": "invalid_user",
    })

authentication.extend([
    record(
        "02:16:08.000",
        "authentication_succeeded",
        principal="deploy",
        source_ip="198.51.100.24",
        method="public_key",
        session_id="sess-02001",
        audit_session=41,
    ),
    record(
        "02:16:09.000",
        "session_opened",
        principal="deploy",
        session_id="sess-02001",
        audit_session=41,
        session_type="interactive",
        tty="pts/2",
    ),
    record(
        "02:25:00.000",
        "authentication_succeeded",
        principal="monitor",
        source_ip="10.20.1.20",
        method="public_key",
        session_id="monitor-2001",
        session_type="automation",
    ),
])

write_jsonl(
    "authentication.jsonl",
    authentication,
)

write_jsonl("privilege.jsonl", [
    record(
        "02:17:02.000",
        "privileged_command_recorded",
        principal="deploy",
        target_user="root",
        session_id="sess-02001",
        tty="pts/2",
        operation="stop_service",
        resource="veriqta-log-forwarder.service",
    ),
    record(
        "02:17:02.410",
        "audit_execution",
        audit_event_id=8201,
        audit_session=41,
        auid=1002,
        uid=0,
        euid=0,
        executable="/usr/bin/systemctl",
        syscall_success=True,
    ),
])

write_jsonl("runtime.jsonl", [
    record(
        "02:17:03.000",
        "service_stopped",
        service="veriqta-log-forwarder.service",
        outcome="success",
    ),
    record(
        "02:18:10.000",
        "process_started",
        principal="deploy",
        pid=24302,
        parent_pid=24221,
        executable="/usr/bin/python3",
        session_id="sess-02001",
    ),
    record(
        "02:19:00.000",
        "socket_observed",
        pid=24302,
        source_ip="10.20.4.12",
        source_port=43812,
        destination_ip="192.0.2.80",
        destination_port=443,
        state="ESTABLISHED",
    ),
])

write_jsonl("database.jsonl", [
    record(
        "02:18:20.000",
        "database_session_authenticated",
        database="orders",
        principal="report_reader",
        client_ip="10.20.4.12",
        database_session="db-2001",
    ),
    record(
        "02:18:23.000",
        "query_started",
        principal="report_reader",
        database_session="db-2001",
        operation="SELECT",
        resource="customer_directory",
    ),
    record(
        "02:18:27.100",
        "query_completed",
        principal="report_reader",
        database_session="db-2001",
        resource="customer_directory",
        rows_returned=48000,
        duration_ms=4100,
        outcome="success",
    ),
])

write_jsonl("network.jsonl", [
    record(
        "02:18:12.000",
        "dns_response",
        source_ip="10.20.4.12",
        query_name="transfer.example.net",
        answer="192.0.2.80",
    ),
    record(
        "02:20:14.000",
        "network_flow_completed",
        flow_start=f"{DAY}T02:18:14Z",
        flow_end=f"{DAY}T02:20:14Z",
        source_ip="10.20.4.12",
        source_port=43812,
        destination_ip="192.0.2.80",
        destination_port=443,
        protocol="TCP",
        direction="egress",
        bytes_sent=188743680,
        bytes_received=245760,
        action="ACCEPT",
    ),
])

write_jsonl("collector.jsonl", [
    record(
        "02:16:30.000",
        "forwarder_heartbeat_received",
        observer="central-collector",
    ),
    record(
        "02:18:00.000",
        "forwarder_heartbeat_missing",
        observer="central-collector",
    ),
    record(
        "02:19:00.000",
        "log_source_unavailable",
        observer="central-collector",
    ),
])

write_jsonl("authorization.jsonl", [
    record(
        "02:30:00.000",
        "change_review_completed",
        approved_change_found=False,
        reviewed_principal="deploy",
        reviewed_session="sess-02001",
    ),
    record(
        "02:35:00.000",
        "account_owner_confirmation",
        principal="deploy",
        reviewed_session="sess-02001",
        owner_initiated_activity=False,
    ),
    record(
        "02:40:00.000",
        "destination_inventory_review",
        destination_ip="192.0.2.80",
        approved_destination_found=False,
    ),
])

context = {
    "incident_id": "VQ-INC-020",
    "synthetic": True,
    "timezone": "UTC",
    "expected_deploy_source": "10.20.1.15",
    "expected_deploy_session": "automation",
    "maintenance_window_utc": "06:00-22:00",
    "baseline_exceptions": [
        "baseline-2000 is an approved automated job"
    ],
    "limitations": [
        "No captured network payload",
        "No verified database client process mapping",
        "No credential acquisition evidence",
        "No independent link between failed SSH attempts and successful login",
        "No independent clock synchronization measurements",
        "Normalized teaching records, not native product exports",
    ],
}

(EVIDENCE / "context.json").write_text(
    json.dumps(context, indent=2) + "\n",
    encoding="utf-8",
)

with (EVIDENCE / "SHA256SUMS").open(
    "x", encoding="utf-8"
) as manifest:
    for path in sorted(EVIDENCE.iterdir()):
        if path.name == "SHA256SUMS":
            continue

        digest = hashlib.sha256(
            path.read_bytes()
        ).hexdigest()

        manifest.write(
            f"{digest}  {path.name}\n"
        )

print("Evidence archive created.")
print("Seven JSONL sources and one context file.")
print("Original evidence integrity manifest created.")
