#!/usr/bin/env python3
from pathlib import Path
LOG_PATH=Path(__file__).resolve().parent/"working"/"inventory-service.log"
REQUEST_IDS={"req-7202","req-7203","req-7204","req-7206"}
DEADLINES_MS=(250,800)
def read_durations(path):
    results={}
    with path.open(encoding="utf-8") as source:
        for line in source:
            if "inventory_completed" not in line: continue
            fields={k:v for token in line.split() if "=" in token for k,v in [token.split("=",1)]}
            request_id=fields.get("request_id")
            if request_id not in REQUEST_IDS: continue
            if request_id in results: raise ValueError(f"duplicate request: {request_id}")
            results[request_id]=int(fields["duration_ms"])
    if set(results)!=REQUEST_IDS: raise ValueError("expected request identifiers are missing")
    return results
def evaluate(durations,deadline):
    within=sum(duration<=deadline for duration in durations.values())
    return within,len(durations)-within
if __name__=="__main__":
    durations=read_durations(LOG_PATH)
    print("Requests examined:",len(durations))
    for deadline in DEADLINES_MS:
        within,exceeded=evaluate(durations,deadline)
        print(f"deadline_ms={deadline} within={within} exceeded={exceeded}")
