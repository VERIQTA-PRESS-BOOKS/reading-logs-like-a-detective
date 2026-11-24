#!/usr/bin/env python3
"""Analyze synthetic NGINX evidence; ambiguous associations remain unresolved."""
import json, argparse, re
from datetime import datetime, timedelta
from pathlib import Path

ENDPOINT = re.compile(r"^(?:10\.20\.0\.(?:11|12)):8080$")
DURATION = re.compile(r"^(?:-|[0-9]+\.[0-9]{3})$")
REQUEST = re.compile(r"^(?:GET|HEAD) /api/orders/[0-9]+ HTTP/1\.1$")
FILES=("gateway-access.jsonl","gateway-errors.jsonl","application.jsonl","context.jsonl")

def timestamp(value, origin):
    if not isinstance(value,str) or not value.endswith("Z"):
        raise ValueError(f"{origin}: timestamp must be UTC ISO-8601")
    try: v=datetime.fromisoformat(value.replace("Z","+00:00"))
    except ValueError as exc: raise ValueError(f"{origin}: invalid timestamp") from exc
    return v

def load(root):
    out={}
    for filename in FILES:
        values=[]
        with (root/filename).open(encoding="utf-8") as source:
            for line, raw in enumerate(source,1):
                origin=f"{filename}:{line}"
                try: item=json.loads(raw)
                except json.JSONDecodeError as exc: raise ValueError(f"{origin}: malformed JSON") from exc
                if not isinstance(item,dict): raise ValueError(f"{origin}: record must be object")
                item["_timestamp"]=timestamp(item.get("time"),origin)
                item["_origin"]=origin
                values.append(item)
        out[filename]=values
    return out

def validate_access(r):
    origin=r["_origin"]
    if not isinstance(r.get("request_id"),str) or not r["request_id"]: raise ValueError(origin+": missing request ID")
    if not isinstance(r.get("connection"),str) or not r["connection"].isdigit(): raise ValueError(origin+": invalid connection ID")
    if not isinstance(r.get("request"),str) or not REQUEST.fullmatch(r["request"]): raise ValueError(origin+": invalid request")
    if not isinstance(r.get("upstream_addr"),str): raise ValueError(origin+": upstream address missing")
    # A multi-attempt request requires a separate attempt parser; never flatten it into one endpoint.
    if not ENDPOINT.fullmatch(r["upstream_addr"]): raise ValueError(origin+": unsupported or multi-attempt upstream; use attempt-aware analysis")
    for field in ("status","upstream_status"):
        value=r.get(field)
        if not isinstance(value,str) or not re.fullmatch(r"[1-5][0-9]{2}",value): raise ValueError(origin+": invalid "+field)
    for field in ("request_time","upstream_connect_time","upstream_header_time","upstream_response_time"):
        value=r.get(field)
        if not isinstance(value,str) or not DURATION.fullmatch(value): raise ValueError(origin+": invalid "+field)
    if r["request_time"]=="-": raise ValueError(origin+": request time missing")

def validate_error(e):
    origin=e["_origin"]
    if e.get("event") not in ("connect_refused","header_incomplete"): raise ValueError(origin+": unsupported error event")
    if not isinstance(e.get("connection"),str) or not e["connection"].isdigit(): raise ValueError(origin+": invalid connection ID")
    if not isinstance(e.get("request"),str) or not REQUEST.fullmatch(e["request"]): raise ValueError(origin+": invalid request")
    if not isinstance(e.get("upstream_addr"),str) or not ENDPOINT.fullmatch(e["upstream_addr"]): raise ValueError(origin+": invalid upstream")
    if not isinstance(e.get("message"),str): raise ValueError(origin+": missing message")

def analyze(root,quiet=False):
    data=load(root)
    access=data["gateway-access.jsonl"]
    errors=data["gateway-errors.jsonl"]
    apps=data["application.jsonl"]
    for item in access: validate_access(item)
    for item in errors: validate_error(item)
    ids=[r["request_id"] for r in access]
    if len(set(ids))!=len(ids): raise ValueError("duplicate gateway request ID")
    index={r["request_id"]:r for r in access}
    for a in apps:
        if a.get("gateway_id") not in index: raise ValueError(a["_origin"]+": orphan application reference")
        if a.get("upstream_addr")!=index[a["gateway_id"]]["upstream_addr"]: raise ValueError(a["_origin"]+": application upstream mismatch")
        if a.get("event")=="response_logged" and (type(a.get("status")) is not int or a["status"]<100 or a["status"]>599): raise ValueError(a["_origin"]+": invalid application status")
    associations={}
    for err in errors:
        # Connection serial, request line, endpoint, and bounded event-time proximity.
        matches=[r for r in access if r["connection"]==err["connection"] and r["request"]==err["request"] and r["upstream_addr"]==err["upstream_addr"] and abs((r["_timestamp"]-err["_timestamp"]).total_seconds())<=1.0]
        associations[err["_origin"]]=[r["request_id"] for r in matches]
    result={}
    for r in access:
        links=[e for e in errors if associations[e["_origin"]]==[r["request_id"]]]
        ambiguous=any(r["request_id"] in association and len(association)>1 for association in associations.values())
        app=[a for a in apps if a.get("gateway_id")==r["request_id"] and a.get("event")=="response_logged"]
        if len(links)>1 or ambiguous: classification="association_ambiguous"
        elif len(links)==1 and links[0]["event"]=="connect_refused" and r["upstream_connect_time"]=="-": classification="connection_refused_supported"
        elif len(links)==1 and links[0]["event"]=="header_incomplete" and r["upstream_header_time"]=="-": classification="header_incomplete_supported"
        elif r["status"]=="502" and r["upstream_status"]=="502" and r["upstream_header_time"]!="-" and len(app)==1 and app[0].get("status")==502: classification="upstream_origin_supported"
        elif r["status"]=="200" and r["upstream_status"]=="200" and r["upstream_header_time"]!="-" and len(app)==1 and app[0].get("status")==200: classification="recorded_success"
        else: classification="origin_unresolved"
        result[r["request_id"]]=classification
        if not quiet: print(f"{r['request_id']} client={r['status']} upstream={r['upstream_addr']} evidence={classification}")
    if not quiet:
        print("associations="+json.dumps(associations,sort_keys=True))
        print("NOTE: native source records contain no analyst_link field; matches are derived and conditional")
    return result,associations

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("evidence",type=Path);arg=p.parse_args();analyze(arg.evidence)
