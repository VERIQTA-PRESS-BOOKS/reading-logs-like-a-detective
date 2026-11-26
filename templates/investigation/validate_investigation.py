#!/usr/bin/env python3
"""Optional structural validator for a JSON export of an investigation's registers.
No Markdown parsing; no semantic or source-provenance certification.
"""
import argparse
import json
import re
from pathlib import Path

ID_PATTERNS = {"evidence":r"E-\d{3,}", "hypotheses":r"H-\d{3,}", "claims":r"C-\d{3,}", "timeline":r"T-\d{3,}"}


def validate(data):
    issues=[]
    ids={}
    for group, pattern in ID_PATTERNS.items():
        records=data.get(group, [])
        if not isinstance(records, list):
            issues.append(f"{group}: expected list")
            records=[]
        known=set()
        for index, item in enumerate(records):
            if not isinstance(item, dict):
                issues.append(f"{group}[{index}]: expected object"); continue
            label=item.get("id")
            if not isinstance(label,str) or not re.fullmatch(pattern,label):
                issues.append(f"{group}[{index}]: invalid id {label!r}"); continue
            if label in known: issues.append(f"{group}: duplicate id {label}")
            known.add(label)
            if group=='evidence':
                for field in ('incident_id','scoped_source_event','original_artifact','retrieval_reference'):
                    if not isinstance(item.get(field),str) or not item[field].strip():
                        issues.append(f"{label}: missing {field}")
                scoped=item.get('scoped_source_event','')
                incident=item.get('incident_id','')
                if isinstance(scoped,str) and isinstance(incident,str) and incident and not scoped.startswith(incident+'/'):
                    issues.append(f"{label}: source event outside incident scope")
        ids[group]=known
    for group in ('hypotheses','claims','timeline'):
        for item in data.get(group,[]):
            if not isinstance(item,dict): continue
            for field in ('evidence_refs','contradictory_refs'):
                refs=item.get(field,[])
                if not isinstance(refs,list): issues.append(f"{item.get('id')}: {field} not list"); continue
                for ref in refs:
                    if ref not in ids['evidence']: issues.append(f"{item.get('id')}: unknown {field} {ref}")
    for item in data.get('report_claim_refs',[]):
        if item not in ids['claims']: issues.append(f"report: unknown claim {item}")
    for item in data.get('report_hypothesis_refs',[]):
        if item not in ids['hypotheses']: issues.append(f"report: unknown hypothesis {item}")
    return issues


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('manifest',type=Path)
    args=p.parse_args()
    data=json.loads(args.manifest.read_text(encoding='utf-8'))
    issues=validate(data)
    print('structural_check='+('PASS' if not issues else 'FAIL'))
    print('semantic_support=HUMAN_REVIEW_REQUIRED')
    for issue in issues: print('ERROR: '+issue)
    raise SystemExit(1 if issues else 0)

if __name__=='__main__': main()
