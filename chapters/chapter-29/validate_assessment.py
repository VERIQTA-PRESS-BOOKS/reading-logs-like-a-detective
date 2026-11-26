#!/usr/bin/env python3
"""Validate Chapter 29 templates and optionally test all challenge cards against original case ZIPs."""
import argparse, hashlib, json, pathlib, subprocess, tempfile, sys
R=pathlib.Path(__file__).parent

def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--case26-zip',type=pathlib.Path);p.add_argument('--case27-zip',type=pathlib.Path);a=p.parse_args()
 cards=json.loads((R/'challenges.json').read_text())
 assert len(cards)==5 and len({c['id'] for c in cards})==5
 for c in cards:
  assert c['case'] in (26,27) and c['field'] and c['event_id'] and c['old']!=c['new']
 for file in ('README.md','decision-record.md','review.md','handoff.md'):
  assert (R/file).exists() and (R/file).stat().st_size>150
 decision=(R/'decision-record.md').read_text();handoff=(R/'handoff.md').read_text()
 assert all(s in decision for s in ('Authorization owner','Source evidence','Reversibility','verification'))
 assert all(s in handoff for s in ('Canonical','Receiving engineer','Reproduction commands'))
 print('assessment_schema=PASS challenge_cards=5/5 templates=4/4')
 args={26:a.case26_zip,27:a.case27_zip}
 tested=0
 for c in cards:
  zip_path=args[c['case']]
  if zip_path is None:continue
  old_sha=sha(zip_path)
  with tempfile.TemporaryDirectory() as d:
   output=pathlib.Path(d)/'challenge'
   r=subprocess.run([sys.executable,str(R/'prepare_challenge.py'),'--case',str(c['case']),'--challenge',c['id'],'--zip',str(zip_path),'--output',str(output)],capture_output=True,text=True)
   assert r.returncode==0,(c['id'],r.stderr)
   receipt=json.loads((output/'challenge-receipt.json').read_text())
   assert receipt['canonical_zip_sha256']==old_sha
   assert receipt['event_id']==c['event_id'] and receipt['field']==c['field']
   assert sha(zip_path)==old_sha,'Canonical ZIP changed during test'
   assert len(list((output/'evidence').glob('*.jsonl')))==(7 if c['case']==26 else 8)
   tested+=1
 if tested:print(f'source_backed_challenges=PASS {tested}/{tested} original_zip_unchanged=PASS')
 else:print('source_backed_challenges=NOT_RUN (pass --case26-zip and --case27-zip to test)')
if __name__=='__main__':main()
