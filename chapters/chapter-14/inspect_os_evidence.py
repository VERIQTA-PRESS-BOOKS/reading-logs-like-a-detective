#!/usr/bin/env python3
"""Analyze scoped synthetic OS evidence; distinguish joins from causal proof."""
import argparse
import json
from datetime import datetime
from pathlib import Path
FILES=('kernel.jsonl','manager.jsonl','application.jsonl','gateway.jsonl','cgroup-snapshots.jsonl','context.jsonl')
def dt(value):
 try: v=datetime.fromisoformat(value.replace('Z','+00:00'))
 except (ValueError,AttributeError) as e: raise ValueError('Invalid ISO timestamp') from e
 if not v.tzinfo or v.utcoffset() is None: raise ValueError('Timezone required')
 return v
def read(root):
 records=[]
 for file in FILES:
  with (root/file).open(encoding='utf-8') as stream:
   for lineno,line in enumerate(stream,1):
    try: row=json.loads(line)
    except json.JSONDecodeError as e: raise ValueError(f'{file}:{lineno}: bad JSON') from e
    if not isinstance(row,dict) or not {'time','boot','source','event'} <= row.keys():raise ValueError(f'{file}:{lineno}: missing fields')
    try: t=dt(row['time'])
    except ValueError as e: raise ValueError(f'{file}:{lineno}: {e}') from e
    records.append((file,lineno,row,t))
 return records
def inspect(root,boot='boot-veriqta-a',unit='veriqta-orders-api.service',cgroup='/system.slice/veriqta-orders-api.service'):
 rows=read(root); scoped=[r for r in rows if r[2]['boot']==boot]
 starts=[r for r in scoped if r[2]['event']=='process_started' and r[2].get('unit')==unit]
 exits=[r for r in scoped if r[2]['event']=='main_process_exited' and r[2].get('unit')==unit and r[2].get('signal')==9]
 kills=[r for r in scoped if r[2]['event']=='memcg_oom_kill' and r[2].get('cgroup')==cgroup]
 if len(starts)!=1 or len(exits)!=1 or len(kills)!=1: raise ValueError('Ambiguous process lifetime or OOM evidence')
 start,ex,kill=starts[0],exits[0],kills[0]
 fields=('pid','process_instance')
 if any(type(start[2].get(k)) is not type(ex[2].get(k)) or start[2].get(k)!=ex[2].get(k) or ex[2].get(k)!=kill[2].get(k) for k in fields):raise ValueError('Process identity mismatch')
 if start[2].get('cgroup')!=cgroup: raise ValueError('Process cgroup mismatch')
 if not (start[3]<kill[3]<=ex[3]):raise ValueError('Process lifetime event order inconsistent')
 samples=[r for r in scoped if r[2]['event']=='memory_sample' and r[2].get('cgroup')==cgroup]
 before=[r for r in samples if r[2].get('sample')=='before'];after=[r for r in samples if r[2].get('sample')=='after']
 if len(before)!=1 or len(after)!=1:raise ValueError('Unpaired memory samples')
 b,a=before[0],after[0]
 if not(b[3]<kill[3]<a[3]):raise ValueError('Memory sample ordering invalid')
 for k in ('cgroup_instance','interface','memory_max_bytes'):
  if b[2].get(k)!=a[2].get(k):raise ValueError(f'Memory identity mismatch: {k}')
 if b[2]['interface']!='memory.events.local':raise ValueError('Unexpected counter scope')
 for k in ('oom','oom_kill','max'):
  if any(type(r[2].get(k)) is not int or r[2][k]<0 for r in (b,a)):raise ValueError(f'Invalid {k} counter')
  if a[2][k]<b[2][k]:raise ValueError(f'{k} counter decreased')
 print(f'raw_records={len(rows)}')
 print(f'selected_boot_records={len(scoped)}')
 print('kernel_manager_process_association=SUPPORTED_BY_SYNTHETIC_INSTANCE_ID')
 for k in ('oom','oom_kill','max'):print(f'{k}_delta={a[2][k]-b[2][k]}')
 print(f'memory_max_bytes={a[2]["memory_max_bytes"]}')
 print('observed_memory_at_exact_kill=NOT_CAPTURED')
 print('memory_growth_mechanism=UNDETERMINED')
 print('cgroup_instance_stability=DECLARED_SYNTHETIC_NOT_INDEPENDENTLY_VERIFIED')
 return len(scoped)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('evidence_dir',type=Path);args=p.parse_args();inspect(args.evidence_dir)
