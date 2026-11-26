#!/usr/bin/env python3
"""Prepare a single hypothetical evidence variation from canonical chapter 26/27 ZIP.
Read-only input, local extraction, exact source hash validation, one changed value.
"""
import argparse, hashlib, json, pathlib, re, zipfile

def digest(data): return hashlib.sha256(data).hexdigest()
def main(argv=None):
    a=argparse.ArgumentParser()
    a.add_argument('--case',type=int,choices=(26,27),required=True)
    a.add_argument('--challenge',required=True)
    a.add_argument('--zip',type=pathlib.Path,required=True)
    a.add_argument('--output',type=pathlib.Path,required=True)
    args=a.parse_args(argv)
    base=pathlib.Path(__file__).parent
    cards=json.loads((base/'challenges.json').read_text())
    found=[c for c in cards if c['id']==args.challenge and c['case']==args.case]
    if len(found)!=1: raise ValueError('Unknown or case-incompatible challenge')
    c=found[0]
    if args.output.exists(): raise ValueError('Output exists; never overwrite evidence')
    pathprefix=f'chapter-{args.case}/'
    with zipfile.ZipFile(args.zip) as z:
        members={n[len(pathprefix):]:n for n in z.namelist() if n.startswith(pathprefix) and not n.endswith('/')}
        hashes=z.read(pathprefix+'evidence.sha256').decode()
        listed={path:sha for sha,path in re.findall(r'^([0-9a-f]{64})\s+(evidence/[^\s]+)$',hashes,re.M)}
        if len(listed) != (7 if args.case==26 else 8):raise ValueError('Incomplete canonical checksum manifest')
        for path,sha in listed.items():
            if path not in members or digest(z.read(members[path]))!=sha:raise ValueError(f'Canonical evidence hash mismatch: {path}')
        target='evidence/'+c['file']
        if target not in listed:raise ValueError('Target is not a validated canonical source')
        rows=[json.loads(line) for line in z.read(members[target]).decode().splitlines()]
        matches=[r for r in rows if r.get('event_id')==c['event_id']]
        if len(matches)!=1 or matches[0].get(c['field'])!=c['old']:raise ValueError('Expected original field absent or modified')
        mutated=copy_record=dict(matches[0]);mutated[c['field']]=c['new']
        for i,r in enumerate(rows):
            if r.get('event_id')==c['event_id']:rows[i]=mutated
        args.output.mkdir(parents=True,exist_ok=False)
        dest=args.output/'evidence';dest.mkdir()
        for path in listed:
            p=args.output/path;p.parent.mkdir(parents=True,exist_ok=True)
            if path==target:
                p.write_text('\n'.join(json.dumps(r,sort_keys=True) for r in rows)+'\n')
            else:p.write_bytes(z.read(members[path]))
        receipt={'challenge_id':c['id'],'case':args.case,'synthetic_variation':True,'canonical_zip_sha256':digest(args.zip.read_bytes()),'canonical_manifest':listed,'target':target,'event_id':c['event_id'],'field':c['field'],'old':c['old'],'new':c['new'],'new_target_sha256':digest((args.output/target).read_bytes()),'question':c['question'],'warning':'The altered record belongs to a hypothetical alternate evidence set, not the original incident.'}
        (args.output/'challenge-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
        print(f'challenge={c["id"]} canonical_hashes=PASS changed_records=1')
        print(f'working_evidence={args.output/"evidence"}')
        print('decision_validation=HUMAN_REVIEW_REQUIRED')
if __name__=='__main__':
    main()
