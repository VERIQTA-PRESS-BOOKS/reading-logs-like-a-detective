#!/usr/bin/env python3
"""Bounded local comparison; measurements are environment-specific, not rankings."""
import argparse
import json
import platform
import shutil
import statistics
import subprocess
import sys
import time
from pathlib import Path

def main():
    p=argparse.ArgumentParser()
    p.add_argument('source',type=Path)
    p.add_argument('--runs',type=int,default=3)
    a=p.parse_args()
    if a.runs<2 or not a.source.is_file():
        p.error('Use an existing file and at least two runs')
    print('python',sys.version.split()[0], 'host',platform.system(), platform.machine())
    print('input_bytes',a.source.stat().st_size,'runs',a.runs)
    commands={'grep-fixed':['grep','-F','"request_id":"req-8607"',str(a.source)],
              'rg-fixed':['rg','-F','"request_id":"req-8607"',str(a.source)],
              'jq-tolerant':['jq','-Rrc','fromjson? | select(.request_id == "req-8607")',str(a.source)]}
    counts=[]
    for name,cmd in commands.items():
        if not shutil.which(cmd[0]):
            print(name,'NOT_INSTALLED');continue
        elapsed=[];num=None
        for _ in range(a.runs):
            start=time.perf_counter()
            result=subprocess.run(cmd,capture_output=True,text=True)
            elapsed.append(time.perf_counter()-start)
            count=len(result.stdout.splitlines())
            if result.returncode!=0 or count!=5:
                raise SystemExit(f'{name} unexpected status/count: {result.returncode}/{count} {result.stderr[:200]}')
            num=count
        counts.append(num)
        print(name,'count',num,'median_seconds',format(statistics.median(elapsed),'.6f'))
    print('Caution: jq-tolerant silently skips malformed records; benchmark covers only valid selected matches.')
    print('No cache control; no cross-tool performance ranking justified.')
if __name__=='__main__':
    main()
