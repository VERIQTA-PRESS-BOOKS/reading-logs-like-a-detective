#!/usr/bin/env python3
"""Generate synthetic startup evidence, distinct from actual systemd journals."""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent / 'evidence'
BASE = datetime(2026, 10, 14, 9, 16, tzinfo=timezone.utc)
BOOT = 'simulated-boot-20261014'
UNIT = 'veriqta-orders-api.service'
# Explicit synthetic policy: 2 permitted starts per 30 seconds; 5-second restart.
POLICY = {'Type': 'exec', 'Restart': 'on-failure', 'RestartSec_ms': 5000,
          'StartLimitIntervalSec': 30, 'StartLimitBurst': 2}
# Each tuple: milliseconds, origin, event, synthetic invocation, extra fields.
STEPS = [
 (0, 'manager', 'start_requested', None, {'attempt': 1}),
 (40, 'manager', 'process_started', None, {'attempt': 1, 'pid': 4401}),
 (110, 'application', 'startup_config_loaded', 'inv-a', {'pid': 4401, 'revision': 'cfg-41'}),
 (130, 'application', 'startup_validation_failed', 'inv-a', {'pid': 4401, 'field': 'ORDERS_WORKER_COUNT', 'observed_value': 'many', 'expected': 'positive_integer'}),
 (150, 'manager', 'main_process_exited', None, {'attempt': 1, 'pid': 4401, 'exit_status': 1}),
 (160, 'manager', 'restart_scheduled', None, {'attempt': 2, 'restart_due_ms': 5160}),
 (5160, 'manager', 'start_requested', None, {'attempt': 2}),
 (5200, 'manager', 'process_started', None, {'attempt': 2, 'pid': 4402}),
 (5270, 'application', 'startup_config_loaded', 'inv-b', {'pid': 4402, 'revision': 'cfg-41'}),
 (5290, 'application', 'startup_validation_failed', 'inv-b', {'pid': 4402, 'field': 'ORDERS_WORKER_COUNT', 'observed_value': 'many', 'expected': 'positive_integer'}),
 (5310, 'manager', 'main_process_exited', None, {'attempt': 2, 'pid': 4402, 'exit_status': 1}),
 (5320, 'manager', 'restart_scheduled', None, {'attempt': 3, 'restart_due_ms': 10320}),
 (10320, 'manager', 'start_refused_rate_limit', None, {'attempt': 3, 'result': 'start-limit-hit'}),
]

def timestamp(ms):
    return (BASE + timedelta(milliseconds=ms)).isoformat(timespec='milliseconds').replace('+00:00','Z')

def record(ms, origin, event, invocation, extra):
    row = {'__REALTIME_TIMESTAMP': str(int((BASE + timedelta(milliseconds=ms)).timestamp()*1_000_000)),
           '_BOOT_ID': BOOT, 'unit': UNIT, 'environment': 'prod',
           'origin': origin, 'event': event, 'timestamp': timestamp(ms), **extra}
    if origin == 'application':
        row['_SYSTEMD_UNIT'] = UNIT
        row['_SYSTEMD_INVOCATION_ID'] = invocation
        row['_PID'] = str(extra['pid'])
        row['MESSAGE'] = event
    else:
        row['_PID'] = '1'
        row['MESSAGE'] = 'manager: ' + event
        row['UNIT'] = UNIT  # normalized manager-side unit association, not _SYSTEMD_UNIT
    return row

def main():
    if ROOT.exists():
        raise SystemExit('Evidence exists: preserve it; generator refuses overwrite')
    ROOT.mkdir(parents=True)
    events = [record(*s) for s in STEPS]
    context = [
       {'timestamp': timestamp(180), '_BOOT_ID':BOOT, 'unit':'veriqta-notification-worker.service',
        'environment':'prod','origin':'application','event':'smtp_timeout',
        '_SYSTEMD_INVOCATION_ID':'inv-worker','_PID':'5000','MESSAGE':'SMTP timeout'},
       {'timestamp': timestamp(5280), '_BOOT_ID':BOOT, 'unit':UNIT,
        'environment':'staging','origin':'application','event':'startup_validation_failed',
        '_SYSTEMD_INVOCATION_ID':'inv-b','_PID':'4402','MESSAGE':'staging configuration invalid'},
    ]
    for name,rows in [('startup.jsonl',events),('context.jsonl',context)]:
        with (ROOT/name).open('w',encoding='utf8') as f:
            for r in rows: f.write(json.dumps(r,separators=(',',':'))+'\n')
    print(f'startup_records={len(events)} context_records={len(context)}')
    print(f'simulated_policy={json.dumps(POLICY,sort_keys=True)}')

if __name__=='__main__': main()
