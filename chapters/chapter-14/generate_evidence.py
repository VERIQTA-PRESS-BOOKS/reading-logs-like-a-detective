#!/usr/bin/env python3
"""Create synthetic Linux evidence. Never overwrites an existing evidence directory."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent / 'evidence'
BOOT='boot-veriqta-a'
CG='/system.slice/veriqta-orders-api.service'
PROC='orders-api-inv-20261014-a'
S={
 'kernel.jsonl':[
  dict(time='2026-10-14T13:40:00.240Z',boot=BOOT,source='kernel',event='memcg_oom_kill',pid=7312,cgroup=CG,process_instance=PROC,message='Memory cgroup out of memory: Killed process 7312 (orders-api)'),
  dict(time='2026-10-14T13:40:00.250Z',boot=BOOT,source='kernel',event='oom_reaper',pid=7312,process_instance=PROC),
  dict(time='2026-10-13T13:40:00.100Z',boot='boot-veriqta-previous',source='kernel',event='global_oom',pid=7312)],
 'manager.jsonl':[
  dict(time='2026-10-14T13:39:40.000Z',boot=BOOT,source='systemd',event='process_started',unit='veriqta-orders-api.service',pid=7312,process_instance=PROC,cgroup=CG),
  dict(time='2026-10-14T13:40:00.270Z',boot=BOOT,source='systemd',event='main_process_exited',unit='veriqta-orders-api.service',pid=7312,process_instance=PROC,signal=9,exit_kind='signal'),
  dict(time='2026-10-14T13:40:00.295Z',boot=BOOT,source='systemd',event='unit_failed',unit='veriqta-orders-api.service')],
 'application.jsonl':[
  dict(time='2026-10-14T13:39:58.000Z',boot=BOOT,source='orders-api',event='batch_started',pid=7312,process_instance=PROC,request_id='req-1408'),
  dict(time='2026-10-14T13:39:59.500Z',boot=BOOT,source='orders-api',event='cache_fill_started',pid=7312,process_instance=PROC,request_id='req-1408')],
 'gateway.jsonl':[
  dict(time='2026-10-14T13:40:00.285Z',boot=BOOT,source='nginx',event='upstream_response_missing',request_id='req-1408',upstream='orders-api',status=502)],
 'cgroup-snapshots.jsonl':[
  dict(time='2026-10-14T13:39:50.000Z',boot=BOOT,source='cgroup-snapshot',event='memory_sample',cgroup=CG,cgroup_instance='cg-epoch-a',interface='memory.events.local',sample='before',oom=0,oom_kill=0,max=4,memory_max_bytes=536870912,memory_current_bytes=498073600),
  dict(time='2026-10-14T13:40:05.000Z',boot=BOOT,source='cgroup-snapshot',event='memory_sample',cgroup=CG,cgroup_instance='cg-epoch-a',interface='memory.events.local',sample='after',oom=1,oom_kill=1,max=7,memory_max_bytes=536870912,memory_current_bytes=10485760),
  dict(time='2026-10-14T13:40:05.000Z',boot=BOOT,source='cgroup-snapshot',event='memory_sample',cgroup='/system.slice/worker.service',cgroup_instance='cg-worker',interface='memory.events.local',sample='other',oom=9,oom_kill=5,max=12)],
 'context.jsonl':[
  dict(time='2026-10-14T13:40:00.245Z',boot=BOOT,source='systemd-oomd',event='pressure_observed',cgroup='/user.slice/user-1000.slice',action='monitoring_only'),
  dict(time='2026-10-14T13:40:00.251Z',boot=BOOT,source='notification-worker',event='delivery_failed',job_id='job-other-40')]
}
def main():
 if ROOT.exists(): raise SystemExit('Evidence exists; preserve it before regenerating')
 ROOT.mkdir(parents=True)
 for name,rows in S.items():
  with (ROOT/name).open('w',encoding='utf-8') as f:
   for row in rows: f.write(json.dumps(row,separators=(',',':'))+'\n')
 print(f'files={len(S)} records={sum(map(len,S.values()))}')
if __name__=='__main__':main()
