#!/usr/bin/env python3
"""Evidence-led audit investigation. Valid disagreements become findings, not parse errors."""
import argparse
import json
from datetime import datetime, timedelta
from pathlib import Path

FILES = {
    'identity.jsonl': {'identity': {'login_failed', 'login_success', 'session_revoked'}},
    'access.jsonl': {'api-gateway': {'request'}},
    'application.jsonl': {'reporting-api': {'export_requested', 'download_link_issued', 'download_link_failed'},
                          'export-worker': {'export_completed', 'export_failed'}},
    'authorization.jsonl': {'authz': {'policy_decision'}},
    'change.jsonl': {'change-registry': {'change_approved', 'approval_lookup'}},
    'artifact.jsonl': {'artifact-index': {'artifact_present', 'artifact_not_found', 'artifact_access_audit'}},
}
REQUIRED = {
    'login_success': ('account_id', 'session_id', 'source_ip', 'mfa_result'),
    'request': ('account_id', 'session_id', 'request_id', 'route', 'method', 'status', 'source_ip'),
    'policy_decision': ('account_id', 'session_id', 'request_id', 'permission', 'decision', 'policy_revision'),
    'export_requested': ('account_id', 'session_id', 'request_id', 'export_id', 'dataset'),
    'export_completed': ('export_id', 'artifact_ref'),
    'export_failed': ('export_id',),
    'artifact_present': ('artifact_ref', 'size_bytes'),
    'artifact_not_found': ('artifact_ref',),
    'download_link_issued': ('account_id', 'session_id', 'export_id', 'link_id'),
    'download_link_failed': ('account_id', 'session_id', 'export_id'),
    'approval_lookup': ('account_id', 'action', 'result', 'search_scope'),
    'artifact_access_audit': ('artifact_ref', 'coverage', 'result'),
}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def timestamp(value):
    require(isinstance(value, str), 'timestamp must be a string')
    try:
        parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError as exc:
        raise ValueError('invalid timestamp') from exc
    require(parsed.utcoffset() == timedelta(0) and parsed.tzinfo is not None,
            'timestamp is not explicitly UTC')
    return parsed

def load(directory):
    rows = []
    event_ids = set()
    for filename, permitted in FILES.items():
        path = directory / filename
        require(path.is_file(), f'missing evidence source {filename}')
        for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
            location = f'{filename}:{number}'
            try:
                record = json.loads(line)
                require(isinstance(record, dict), 'record is not an object')
                for key in ('time', 'source', 'event_id', 'environment', 'kind'):
                    require(isinstance(record.get(key), str) and bool(record[key]), f'{key} is missing')
                source, kind = record['source'], record['kind']
                require(source in permitted and kind in permitted[source], 'source/event contract mismatch')
                require(record['environment'] == 'prod', 'environment scope mismatch')
                for key in REQUIRED.get(kind, ()):
                    require(key in record and record[key] is not None and record[key] != '',
                            f'{kind}: missing {key}')
                require(record['event_id'] not in event_ids, 'duplicate source event identifier')
                event_ids.add(record['event_id'])
                record['_when'] = timestamp(record['time'])
                record['_origin'] = location
                if kind == 'request':
                    require(type(record['status']) is int and 100 <= record['status'] <= 599,
                            'invalid HTTP status')
                if kind == 'policy_decision':
                    require(record['decision'] in {'allow', 'deny'}, 'unknown policy decision')
                if kind == 'artifact_access_audit':
                    require(record['coverage'] in {'complete', 'incomplete'}, 'invalid audit coverage')
                    require(record['result'] in {'no_event_returned', 'download_observed'}, 'invalid audit result')
                if kind == 'artifact_present':
                    require(type(record['size_bytes']) is int and record['size_bytes'] >= 0,
                            'invalid artifact size')
                rows.append(record)
            except (ValueError, TypeError, KeyError) as exc:
                raise ValueError(f'{location}: {exc}') from exc
    return rows

def choose(rows, kind, findings, **fields):
    options = [r for r in rows if r['kind'] == kind and
               all(r.get(key) == value for key, value in fields.items())]
    if len(options) > 1:
        findings.append(f'ambiguous_{kind}_records={len(options)}')
    return sorted(options, key=lambda r: r['_when'])[0] if options else None

def inspect(directory, session_id='sess-4a'):
    rows = load(Path(directory))
    findings = []
    login = choose(rows, 'login_success', findings, session_id=session_id)
    require(login is not None, f'no reported login for session {session_id}')
    account = login['account_id']
    call = choose(rows, 'request', findings, session_id=session_id, route='/exports')
    if call is None:
        findings.append('export_gateway_request=NOT_RECORDED')
        output = {'account': account, 'session': session_id, 'findings': findings}
        print(f'raw_records={len(rows)} account={account} session={session_id}')
        print('export_gateway_request=NOT_RECORDED')
        return output
    request = choose(rows, 'export_requested', findings, request_id=call['request_id'])
    permission = choose(rows, 'policy_decision', findings, request_id=call['request_id'])
    if call['account_id'] != account:
        findings.append('gateway_account_disagrees_with_authenticated_account')
    if call['source_ip'] != login['source_ip']:
        findings.append('session_network_source_changed_or_differs_by_observation_boundary')
    if request is None:
        findings.append('application_export_request=NOT_RECORDED')
        export_id = None
    else:
        export_id = request['export_id']
        if request['session_id'] != session_id or request['account_id'] != account:
            findings.append('application_identity_disagreement')
        if request['_when'] < login['_when']:
            findings.append('export_request_precedes_recorded_login')
    expected_permission = 'reports.export'
    expected_resource = request['dataset'] if request else 'UNRESOLVED'
    if permission is None:
        policy_state = 'NOT_RECORDED'
        findings.append('matching_policy_decision_missing')
    else:
        policy_state = permission['decision']
        if permission['session_id'] != session_id or permission['account_id'] != account:
            findings.append('authorization_identity_disagreement')
        if permission['permission'] != expected_permission or permission.get('resource') != expected_resource:
            findings.append('authorization_action_or_resource_mismatch')
        if permission['decision'] == 'deny' and call['status'] == 202:
            findings.append('reported_denial_followed_by_accepted_export_request')
        if permission['_when'] > call['_when']:
            findings.append('authorization_observed_after_gateway_response')
    if call['status'] != 202 or call['method'] != 'POST':
        findings.append('gateway_outcome_differs_from_baseline')
    done = choose(rows, 'export_completed', findings, export_id=export_id) if export_id else None
    failed = choose(rows, 'export_failed', findings, export_id=export_id) if export_id else None
    if done and failed:
        findings.append('conflicting_export_outcome_records')
    if done:
        export_state = 'completed_source_reported'
        if not done.get('job_id'):
            findings.append('export_worker_job_identity_missing')
        if request and done['_when'] < request['_when']:
            findings.append('worker_completion_precedes_request')
    elif failed:
        export_state = 'failed_source_reported'
    else:
        export_state = 'NOT_RECORDED'
    artifact_ref = (done or {}).get('artifact_ref')
    present = choose(rows, 'artifact_present', findings, artifact_ref=artifact_ref) if artifact_ref else None
    absent = choose(rows, 'artifact_not_found', findings, artifact_ref=artifact_ref) if artifact_ref else None
    artifact_state = 'present_source_reported' if present else ('not_found_source_reported' if absent else 'UNKNOWN')
    if present and absent:
        findings.append('conflicting_artifact_observations')
    if present and done and present['_when'] < done['_when']:
        findings.append('artifact_snapshot_precedes_reported_worker_completion')
    link = choose(rows, 'download_link_issued', findings, export_id=export_id) if export_id else None
    link_failed = choose(rows, 'download_link_failed', findings, export_id=export_id) if export_id else None
    link_state = 'issued_source_reported' if link else ('failed_source_reported' if link_failed else 'NOT_RECORDED')
    if link and (link['account_id'] != account or link['session_id'] != session_id):
        findings.append('download_link_account_or_session_disagreement')
    if link and done and link['_when'] < done['_when']:
        findings.append('link_issued_before_completion_report')
    check = choose(rows, 'approval_lookup', findings, account_id=account)
    approval_state = check['result'] if check else 'NOT_RECORDED'
    if check and (check.get('action') != 'billing-summary-export' or not check.get('search_scope')):
        findings.append('approval_lookup_action_or_scope_disagreement')
    access = choose(rows, 'artifact_access_audit', findings, artifact_ref=artifact_ref) if artifact_ref else None
    if access:
        access_state = 'DOWNLOAD_OBSERVED_BY_AUDIT' if access['result'] == 'download_observed' else 'NO_MATCHING_EVENT_RETURNED'
        coverage = access['coverage']
    else:
        access_state, coverage = 'NOT_RECORDED', 'UNKNOWN'
    if access_state == 'DOWNLOAD_OBSERVED_BY_AUDIT':
        findings.append('download_activity_source_reported_recipient_unverified')
    if not findings:
        findings.append('no_cross_source_discrepancies_in_supplied_fixture')
    output = {
        'account': account, 'session': session_id, 'request_id': call['request_id'],
        'export': export_id, 'policy': policy_state, 'export_state': export_state,
        'artifact_state': artifact_state, 'link_state': link_state,
        'access_state': access_state, 'access_coverage': coverage,
        'approval_lookup': approval_state, 'findings': findings,
    }
    print(f'raw_records={len(rows)} account={account} session={session_id}')
    print(f'identity_login_ip={login["source_ip"]} gateway_observed_ip={call["source_ip"]}')
    print(f'request_id={call["request_id"]} api_status={call["status"]} policy_decision={policy_state}')
    print(f'export_id={export_id} export_state={export_state} artifact_state={artifact_state}')
    print(f'link_state={link_state} approval_lookup={approval_state}')
    print(f'artifact_access_audit={access_state} coverage={coverage}')
    print('external_recipient_identity=NOT_ESTABLISHED rightful_human_actor=UNDETERMINED')
    print('findings=' + ';'.join(findings))
    return output

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('evidence_dir', type=Path)
    parser.add_argument('--session', default='sess-4a')
    args = parser.parse_args()
    inspect(args.evidence_dir, args.session)
