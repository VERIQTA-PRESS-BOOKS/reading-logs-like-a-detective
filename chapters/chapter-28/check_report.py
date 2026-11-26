#!/usr/bin/env python3
"""Bounded evidence and report reference audit. NOT a semantic/causal verifier."""
import argparse, datetime, hashlib, json, re, sys
from pathlib import Path

REF = re.compile(r'\[\[([A-Za-z0-9_.:/-]+)\]\]')
REQUIRED_SECTIONS = ('Scope and observed impact', 'Technical observations',
                     'Evidence-availability timeline', 'Competing hypotheses and causal boundary',
                     'Recovery verification and open matters', 'Review and disposition')
TYPES = {'application': {'invoice_started','dependency_resolve_failed','invoice_failed','dependency_resolve_succeeded','invoice_created'},
         'gateway': {'request_completed'}, 'collector': {'search_completed','ingest_ack'}}

class EvidenceError(ValueError): pass

def stamp(v):
    if not isinstance(v,str) or not v.endswith('Z'): raise EvidenceError('Invalid UTC timestamp')
    try: return datetime.datetime.fromisoformat(v[:-1]+'+00:00')
    except (ValueError,TypeError): raise EvidenceError('Invalid UTC timestamp')

def load(root,provenance):
    root=Path(root); meta=json.loads(Path(provenance).read_text())
    if meta.get('incident_id') != 'VQ-INC-025' or meta.get('environment') != 'prod':raise EvidenceError('Invalid provenance scope')
    files=meta['source_files']; known={}; hashes={}
    if set(f['file'] for f in files)!=set(p.name for p in root.glob('*.jsonl')): raise EvidenceError('Unregistered or missing evidence file')
    for f in files:
        name=f['file']; s=f['source']; path=root/name
        if s not in TYPES or name != s+'.jsonl': raise EvidenceError('Wrong source name')
        digest=hashlib.sha256(path.read_bytes()).hexdigest(); hashes[name]=digest
        if digest!=f['sha256']: raise EvidenceError('EVIDENCE_VERSION_MISMATCH:'+name)
        if set(f['allowed_events']) != TYPES[s]: raise EvidenceError('Invalid source event contract')
        for line_no,line in enumerate(path.read_text().splitlines(),1):
            try:r=json.loads(line)
            except json.JSONDecodeError:raise EvidenceError('Invalid JSON '+name)
            if not isinstance(r,dict) or r.get('source')!=s or r.get('environment')!='prod' or r.get('event') not in TYPES[s]:
                raise EvidenceError(f'SOURCE_SCOPE_OR_EVENT_CONFLICT:{name}:{line_no}')
            e=r.get('event_id')
            if not isinstance(e,str) or not re.fullmatch(r'[A-Za-z0-9_.-]+',e):raise EvidenceError('Invalid event ID')
            stamp(r.get('time'))
            if s=='gateway':
                for k in ('request_id','operation_id','route','upstream'):
                    if not isinstance(r.get(k),str) or not r[k]:raise EvidenceError('Incomplete gateway record')
                if type(r.get('status')) is not int or not 100<=r['status']<=599:raise EvidenceError('Invalid gateway status')
            if s=='application':
                for k in ('request_id','operation_id','instance'):
                    if not isinstance(r.get(k),str) or not r[k]:raise EvidenceError('Incomplete application record')
                if r['event'] in ('invoice_failed','invoice_created') and (type(r.get('response_status')) is not int or not 100<=r['response_status']<=599): raise EvidenceError('Invalid app response')
                if r['event'].startswith('dependency_resolve_') and not all(isinstance(r.get(k),str) and r[k] for k in ('resolver_query_id','dependency_host')):raise EvidenceError('Invalid resolve record')
            if s=='collector':
                if r['event']=='search_completed':
                    for k in ('event_time_start','event_time_end','watermark_time'):
                        if not isinstance(r.get(k),str):raise EvidenceError('Collector time missing')
                        stamp('2026-10-14T'+r[k])
                    if r['event_time_start']>r['event_time_end']:raise EvidenceError('Inverted search interval')
                    if not isinstance(r.get('returned_event_ids'),list) or type(r.get('returned_events')) is not int or r['returned_events']!=len(r['returned_event_ids']):raise EvidenceError('Invalid search result set')
                    if not isinstance(r.get('filter'),str) or not isinstance(r.get('watermark_semantics'),str): raise EvidenceError('Invalid collector contract')
                elif r['event']=='ingest_ack':
                    if not isinstance(r.get('source_event_id'),str):raise EvidenceError('Missing ingest source')
                    stamp(r.get('ingest_time'))
            key=f'VQ-INC-025/{s}/{e}'
            if key in known:raise EvidenceError('Duplicate event identity '+key)
            known[key]=r
    for key,r in known.items():
        if r['source']=='collector' and r['event']=='ingest_ack':
            target=f'VQ-INC-025/application/{r["source_event_id"]}'
            if target not in known:raise EvidenceError('UNKNOWN_INGEST_SOURCE:'+target)
        if r['source']=='collector' and r['event']=='search_completed':
            for event_id in r['returned_event_ids']:
                target=f'VQ-INC-025/application/{event_id}'
                if target not in known:raise EvidenceError('UNKNOWN_RETURNED_EVENT:'+target)
    return known,hashes

def prose_refs(markdown):
    # Ignore Markdown fences and inline code; those can illustrate citations but do not support report claims.
    output=[]; fenced=False
    for line in markdown.splitlines():
        if re.match(r'^\s*(```|~~~)',line):fenced=not fenced;continue
        if fenced:continue
        line=re.sub(r'`[^`]*`','',line)
        if line.lstrip().startswith('>'):continue  # quoted examples are not evidence claims
        output.extend(REF.findall(line))
    return output

def audit(root,report,claims,provenance):
    evidence,hashes=load(root,provenance)
    text=Path(report).read_text(); claim_list=json.loads(Path(claims).read_text())
    if not isinstance(claim_list,list) or not claim_list:raise EvidenceError('No claim register')
    refs=prose_refs(text); errors=[]; claimed=set()
    for section in REQUIRED_SECTIONS:
        if not re.search(r'^##\s+'+re.escape(section)+r'\s*$',text,re.M):errors.append('MISSING_SECTION:'+section)
    for ref in refs:
        if ref not in evidence:errors.append('UNKNOWN_EVENT:'+ref)
    for c in claim_list:
        if not isinstance(c,dict):raise EvidenceError('Invalid claim entry')
        cid=c.get('claim_id')
        if not isinstance(cid,str) or cid in claimed:raise EvidenceError('Duplicate/missing claim ID')
        claimed.add(cid)
        fields=('text','classification','evidence_refs','source_field','scope','contradictory_refs','limitation','reviewer_disposition')
        if any(k not in c for k in fields):raise EvidenceError('Incomplete claim '+cid)
        if c['classification'] not in ('direct_observation','corroborated_relationship','supported_inference','contradicted','not_established','pending_verification'):raise EvidenceError('Invalid classification')
        if c['reviewer_disposition'] not in ('pending','accepted','rejected','needs_evidence'):raise EvidenceError('Invalid review disposition')
        if not isinstance(c['scope'],dict) or c['scope'].get('incident_id')!='VQ-INC-025' or c['scope'].get('environment')!='prod':errors.append('CLAIM_SCOPE_CONFLICT:'+cid)
        if not isinstance(c['evidence_refs'],list) or not c['evidence_refs']:errors.append('UNCITED_CLAIM:'+cid);continue
        for ref in c['evidence_refs']+c['contradictory_refs']:
            if ref not in evidence:errors.append('CLAIM_SOURCE_UNKNOWN:'+cid+':'+str(ref));continue
            if ref not in refs:errors.append('CLAIM_NOT_CITED_IN_REPORT:'+cid+':'+ref)
            r=evidence[ref]
            if c['source_field'] not in r and ref in c['evidence_refs']:errors.append('FIELD_ABSENT:'+cid+':'+ref)
            if 'expected_value' in c and ref in c['evidence_refs'] and r.get(c['source_field']) != c['expected_value']:errors.append('OBSERVATION_VALUE_CHANGED:'+cid+':'+ref)
            if 'operation_id' in c['scope'] and r.get('operation_id')!=c['scope']['operation_id']:
                # Collector search records do not necessarily carry operation_id; claim scope only when source supports it.
                errors.append('OPERATION_SCOPE_CONFLICT:'+cid+':'+ref)
    return {'indexed_events':len(evidence),'citations_checked':len(refs),'claims_checked':len(claim_list),'errors':sorted(set(errors)),'semantic_support':'HUMAN_REVIEW_REQUIRED'}

def main():
    p=argparse.ArgumentParser();p.add_argument('evidence');p.add_argument('report');p.add_argument('--claims',default='claims.json');p.add_argument('--provenance',default='provenance.json');a=p.parse_args()
    try:result=audit(a.evidence,a.report,a.claims,a.provenance)
    except (EvidenceError,ValueError,KeyError,TypeError,OSError) as exc:print('validation=FAIL '+str(exc));return 2
    print('indexed_events={indexed_events} citations_checked={citations_checked} claims_checked={claims_checked}'.format(**result))
    for error in result['errors']:print('finding='+error)
    print(('mechanical_validation=PASS' if not result['errors'] else 'mechanical_validation=FAIL')+' semantic_support='+result['semantic_support'])
    return 1 if result['errors'] else 0
if __name__=='__main__':sys.exit(main())
