#!/usr/bin/env python3
"""Regression tests of source provenance, event identity, and citations."""
import json, tempfile, shutil, copy
from pathlib import Path
from check_report import audit, load, EvidenceError, prose_refs
HERE=Path(__file__).resolve().parent

def check():
    assert audit(HERE/'evidence',HERE/'report.md',HERE/'claims.json',HERE/'provenance.json')['errors']==[]
    invalid=0; variations=0
    mutations=[
      ('application','app-2502',{'time':'garbage'}),('application','app-2502',{'environment':'stage'}),
      ('application','app-2502',{'source':'gateway'}),('application','app-2502',{'event':'invented'}),
      ('gateway','gw-2501',{'status':'503'}),('collector','col-2501',{'event_time_start':'02:16:00Z'}),
      ('collector','col-2502',{'source_event_id':'not-found'}),('collector','col-2504',{'returned_event_ids':['missing','app-2502','app-2503']}),
    ]
    for source,event,changes in mutations:
        with tempfile.TemporaryDirectory() as t:
            dest=Path(t);shutil.copytree(HERE/'evidence',dest/'evidence');shutil.copy(HERE/'provenance.json',dest/'provenance.json')
            path=dest/'evidence'/f'{source}.jsonl'; rows=[json.loads(s) for s in path.read_text().splitlines()];next(r for r in rows if r['event_id']==event).update(changes)
            path.write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows));m=json.loads((dest/'provenance.json').read_text());
            # Changes to evidence are re-hashed deliberately to test schema, not just hash gating.
            import hashlib
            next(x for x in m['source_files'] if x['file']==path.name)['sha256']=hashlib.sha256(path.read_bytes()).hexdigest();(dest/'provenance.json').write_text(json.dumps(m))
            try: load(dest/'evidence',dest/'provenance.json')
            except (EvidenceError,ValueError,KeyError,TypeError):invalid+=1
            else:raise AssertionError('Malformed source was accepted: '+event+str(changes))
    checks=[
        ('unknown_ref',lambda a: a['errors'].append('UNKNOWN_EVENT') if False else None),
    ]
    text=(HERE/'report.md').read_text()
    assert len(prose_refs(text))==5; variations+=1
    assert 'VQ-INC-025/application/example' not in prose_refs(text);variations+=1
    assert 'VQ-INC-025/application/example-in-fence' not in prose_refs(text);variations+=1
    with tempfile.TemporaryDirectory() as t:
        dest=Path(t); bad=dest/'bad.md'; bad.write_text(text.replace('[[VQ-INC-025/application/app-2502]]','[[VQ-INC-025/application/fake]]'))
        assert any(x.startswith('UNKNOWN_EVENT') for x in audit(HERE/'evidence',bad,HERE/'claims.json',HERE/'provenance.json')['errors']);variations+=1
        bad.write_text(text.replace('[[VQ-INC-025/application/app-2502]]','[[VQ-INC-026/application/app-2502]]'))
        assert any(x.startswith('UNKNOWN_EVENT') for x in audit(HERE/'evidence',bad,HERE/'claims.json',HERE/'provenance.json')['errors']);variations+=1
        bad.write_text(text.replace('## Scope and observed impact','## Removed section'))
        assert any(x.startswith('MISSING_SECTION') for x in audit(HERE/'evidence',bad,HERE/'claims.json',HERE/'provenance.json')['errors']);variations+=1
        claims=json.loads((HERE/'claims.json').read_text());claims[0]['expected_value']=201; cpath=dest/'claims.json';cpath.write_text(json.dumps(claims))
        assert any(x.startswith('OBSERVATION_VALUE_CHANGED') for x in audit(HERE/'evidence',HERE/'report.md',cpath,HERE/'provenance.json')['errors']);variations+=1
        claims=json.loads((HERE/'claims.json').read_text());claims[0]['source_field']='missing';cpath.write_text(json.dumps(claims))
        assert any(x.startswith('FIELD_ABSENT') for x in audit(HERE/'evidence',HERE/'report.md',cpath,HERE/'provenance.json')['errors']);variations+=1
        claims=json.loads((HERE/'claims.json').read_text());claims[0]['scope']['environment']='stage';cpath.write_text(json.dumps(claims))
        assert any(x.startswith('CLAIM_SCOPE_CONFLICT') for x in audit(HERE/'evidence',HERE/'report.md',cpath,HERE/'provenance.json')['errors']);variations+=1
        claims=json.loads((HERE/'claims.json').read_text());claims.append(dict(claims[0],claim_id='C28-99',evidence_refs=['VQ-INC-025/gateway/absent']));cpath.write_text(json.dumps(claims))
        assert any(x.startswith('CLAIM_SOURCE_UNKNOWN') for x in audit(HERE/'evidence',HERE/'report.md',cpath,HERE/'provenance.json')['errors']);variations+=1
        m=json.loads((HERE/'provenance.json').read_text());m['source_files'][0]['sha256']='0'*64;mpath=dest/'prov.json';mpath.write_text(json.dumps(m))
        try:load(HERE/'evidence',mpath)
        except EvidenceError:variations+=1
        else:raise AssertionError('Version drift undetected')
    return invalid,variations
if __name__=='__main__':
    a,b=check();print(f'baseline=PASS malformed_source_tests={a}/{a} evidence_variations={b}/{b}')
