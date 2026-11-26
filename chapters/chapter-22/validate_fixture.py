#!/usr/bin/env python3
"""Distinguish invalid JSON/source schema from valid but troubling evidence."""
import contextlib
import copy
import io
import json
import tempfile
from pathlib import Path
from investigate import FILES, inspect

ROOT = Path(__file__).resolve().parent / 'evidence'

def baseline():
    return {name: [json.loads(s) for s in (ROOT / name).read_text().splitlines()]
            for name in FILES}

def run(data):
    with tempfile.TemporaryDirectory() as folder:
        for name, events in data.items():
            (Path(folder) / name).write_text(''.join(json.dumps(e) + '\n' for e in events))
        with contextlib.redirect_stdout(io.StringIO()):
            return inspect(folder)

def reject(label, mutation):
    evidence = baseline()
    mutation(evidence)
    try:
        run(evidence)
    except (ValueError, KeyError, TypeError):
        print(f'{label}=PASS')
        return
    raise AssertionError(f'{label}: invalid evidence accepted')

def accept(label, mutation, expected=None):
    evidence = baseline()
    mutation(evidence)
    result = run(evidence)
    if expected:
        assert expected in result['findings'], (label, result['findings'])
    print(f'{label}=PASS')

result = run(baseline())
assert result['export'] == 'exp-22a'
assert result['artifact_state'] == 'present_source_reported'
assert result['policy'] == 'allow'
print('fixed_fixture=PASS')

reject('duplicate_event_identity', lambda d: d['identity.jsonl'].append(copy.deepcopy(d['identity.jsonl'][0])))
reject('invalid_event_source', lambda d: d['authorization.jsonl'][0].update(source='reporting-api'))
reject('missing_required_request_id', lambda d: d['application.jsonl'][0].pop('request_id'))
reject('bad_environment_scope', lambda d: d['access.jsonl'][0].update(environment='staging'))
reject('bad_timestamp', lambda d: d['identity.jsonl'][1].update(time='not-a-timestamp'))
reject('invalid_policy_value', lambda d: d['authorization.jsonl'][0].update(decision='maybe'))
reject('negative_artifact_size', lambda d: d['artifact.jsonl'][0].update(size_bytes=-1))
reject('unknown_audit_coverage', lambda d: d['artifact.jsonl'][1].update(coverage='indeterminate'))
print('invalid_source_tests=8/8')

accept('authorization_denied_but_export_accepted',
       lambda d: d['authorization.jsonl'][0].update(decision='deny'),
       'reported_denial_followed_by_accepted_export_request')
accept('authorization_wrong_action',
       lambda d: d['authorization.jsonl'][0].update(permission='reports.read'),
       'authorization_action_or_resource_mismatch')
accept('authorization_wrong_resource',
       lambda d: d['authorization.jsonl'][0].update(resource='staff-payroll'),
       'authorization_action_or_resource_mismatch')
accept('link_wrong_account',
       lambda d: d['application.jsonl'][2].update(account_id='different-account'),
       'download_link_account_or_session_disagreement')
accept('session_source_ip_changed',
       lambda d: d['access.jsonl'][0].update(source_ip='203.0.113.20'),
       'session_network_source_changed_or_differs_by_observation_boundary')
accept('worker_job_id_missing',
       lambda d: d['application.jsonl'][1].pop('job_id'),
       'export_worker_job_identity_missing')
accept('access_audit_reports_download',
       lambda d: d['artifact.jsonl'][1].update(result='download_observed',coverage='complete'),
       'download_activity_source_reported_recipient_unverified')
accept('approval_lookup_wrong_action',
       lambda d: d['change.jsonl'][1].update(action='system-maintenance'),
       'approval_lookup_action_or_scope_disagreement')
accept('unrelated_backup_source_changed',
       lambda d: d['access.jsonl'][2].update(source_ip='203.0.113.10'))
accept('artifact_not_found',
       lambda d: d['artifact.jsonl'][0].update(kind='artifact_not_found'),
       None)
print('valid_alternative_tests=10/10')
