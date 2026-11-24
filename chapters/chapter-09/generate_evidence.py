#!/usr/bin/env python3
"""Generate a synthetic log-timing case, not captured VERIQTA production evidence."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent / 'evidence'
RID = 'req-8917'
SOURCES = {
 'nginx-access.jsonl': [
  {'timestamp':'2026-10-14T16:08:20.000Z','host':'veriqta-gateway-01','source':'nginx-access','request_id':RID,'event':'request_received','status':None},
  {'timestamp':'2026-10-14T16:08:21.200Z','host':'veriqta-gateway-01','source':'nginx-access','request_id':RID,'event':'request_logged','status':504,'request_time_ms':1200,'upstream_attempts':[{'peer':'orders-api','upstream_response_time_ms':900,'result':'timeout'}]},
  {'timestamp':'2026-10-14T16:08:21.400Z','host':'veriqta-gateway-01','source':'nginx-access','request_id':'req-other','event':'request_logged','status':200,'request_time_ms':40},
 ],
 'orders-api.jsonl': [
  {'timestamp':'2026-10-14T16:08:22.450Z','host':'veriqta-app-01','source':'orders-api','request_id':RID,'event':'request_received','elapsed_monotonic_ms':0},
  {'timestamp':'2026-10-14T16:08:22.650Z','host':'veriqta-app-01','source':'orders-api','request_id':RID,'event':'inventory_call_started','elapsed_monotonic_ms':200},
  {'timestamp':'2026-10-14T16:08:22.900Z','host':'veriqta-app-01','source':'orders-api','request_id':RID,'event':'inventory_call_returned','elapsed_monotonic_ms':450},
  {'timestamp':'2026-10-14T16:08:23.050Z','host':'veriqta-app-01','source':'orders-api','request_id':RID,'event':'response_prepared','elapsed_monotonic_ms':600},
 ],
 'clock-comparison.jsonl': [
  {'reference_timestamp':'2026-10-14T16:07:00.000Z','subject':'veriqta-app-01','reference':'veriqta-gateway-01','event':'offset_estimate','offset_ms':2150,'bound_ms':50,'measurement_id':'before','method':'synthetic_comparison'},
  {'reference_timestamp':'2026-10-14T16:09:00.000Z','subject':'veriqta-app-01','reference':'veriqta-gateway-01','event':'offset_estimate','offset_ms':2150,'bound_ms':50,'measurement_id':'after','method':'synthetic_comparison'},
  {'reference_timestamp':'2026-10-14T16:10:00.000Z','subject':'veriqta-db-01','reference':'veriqta-gateway-01','event':'offset_estimate','offset_ms':0,'bound_ms':10,'measurement_id':'wrong-host','method':'synthetic_comparison'},
  {'reference_timestamp':'2026-10-14T16:18:00.000Z','subject':'veriqta-app-01','reference':'veriqta-gateway-01','event':'offset_estimate','offset_ms':15,'bound_ms':10,'measurement_id':'late','method':'synthetic_comparison'},
 ]
}

def main():
    if ROOT.exists():
        raise SystemExit('Evidence already exists; preserve it before regenerating')
    ROOT.mkdir(parents=True)
    for name,rows in SOURCES.items():
        with (ROOT/name).open('w',encoding='utf-8') as out:
            for row in rows:
                out.write(json.dumps(row,separators=(',',':'))+'\n')
    print('source_files=3')
    print('physical_records=11')

if __name__=='__main__':
    main()
