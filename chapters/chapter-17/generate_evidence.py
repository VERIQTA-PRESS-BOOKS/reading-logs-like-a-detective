#!/usr/bin/env python3
"""Generate immutable, explicitly synthetic Kubernetes observation files."""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
OUT = HERE / 'evidence'
UID = 'a1111111-2222-4333-8444-555555555555'
POD = 'orders-api-6c9b8f6d7c-x4m2q'
CID = 'containerd://c017000000000000000000000000000000000017'
NS = 'veriqta-investigation'
REV = 'rs-6c9b8f6d7c'


def row(when, kind, **kwargs):
    return dict(time='2026-10-14T'+when+'Z', kind=kind, namespace=NS,
                pod=POD, pod_uid=UID, container='orders-api', **kwargs)

# Only one historical execution is documented. The reported restartCount=3
# is a snapshot counter, not proof of three observed terminations.
DATA = {
    'pod-status.jsonl': [
        row('10:14:15.000', 'status', container_id=CID,
            state='waiting', waiting_reason='CrashLoopBackOff',
            restart_count=3, last_exit_code=143,
            last_finished_at='2026-10-14T10:14:12.500Z',
            previous_started_at='2026-10-14T10:13:50.000Z',
            node='veriqta-node-02'),
    ],
    'pod-spec.jsonl': [
        row('10:13:50.000', 'pod_spec',
            replica_set=REV, liveness_path='/health/live',
            liveness_port=9090, period_seconds=3, failure_threshold=3,
            timeout_seconds=1, initial_delay_seconds=0,
            startup_probe_configured=False,
            termination_grace_seconds=30),
    ],
    'kubelet-observations.jsonl': [
        row('10:14:03.000', 'probe_attempt', container_id=CID,
            probe='liveness', sequence=1,
            endpoint='http://10.20.0.24:9090/health/live',
            result='connection_refused'),
        row('10:14:06.000', 'probe_attempt', container_id=CID,
            probe='liveness', sequence=2,
            endpoint='http://10.20.0.24:9090/health/live',
            result='connection_refused'),
        row('10:14:09.000', 'probe_attempt', container_id=CID,
            probe='liveness', sequence=3,
            endpoint='http://10.20.0.24:9090/health/live',
            result='connection_refused'),
        row('10:14:10.000', 'killing', container_id=CID,
            reason='failed_liveness_probe'),
        row('10:14:12.700', 'backoff', container_id=CID),
    ],
    'api-events.jsonl': [
        row('10:14:10.100', 'aggregated_event',
            reason='Unhealthy', count=3,
            first_observed='2026-10-14T10:14:03.000Z',
            last_observed='2026-10-14T10:14:09.000Z',
            message='Liveness probe failed: connection refused'),
    ],
    'application.jsonl': [
        row('10:13:55.000', 'listener_started', container_id=CID,
            port=8080),
        row('10:14:01.000', 'request_completed', container_id=CID,
            path='/api/orders/88', http_status=200),
        row('10:14:11.000', 'signal_received', container_id=CID,
            signal='SIGTERM'),
        row('10:14:12.000', 'shutdown_complete', container_id=CID),
    ],
    'context.jsonl': [
        dict(row('10:14:05.000','probe_attempt',probe='readiness',
                 sequence=1, result='http_503', endpoint='http://10.20.0.25:9090/ready',
                 container_id='containerd://different'),
             pod='orders-api-6c9b8f6d7c-n7p5s',
             pod_uid='b2222222-3333-4444-8555-666666666666'),
        dict(row('10:14:07.000','oom_kill',container_id='containerd://worker'),
             pod='worker-7a1d',pod_uid='c3333333-4444-4555-8666-777777777777'),
    ],
}

def main():
    if OUT.exists():
        raise SystemExit('Evidence exists; preserve original files (use a fresh directory).')
    OUT.mkdir()
    for name, records in DATA.items():
        with (OUT / name).open('w', encoding='utf-8') as f:
            for rec in records:
                f.write(json.dumps(rec, separators=(',', ':'), sort_keys=True)+'\n')
    print(f'sources={len(DATA)} records={sum(map(len,DATA.values()))}')

if __name__ == '__main__':
    main()
