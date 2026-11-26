import copy
from validate_investigation import validate
import json
from pathlib import Path

base=json.loads((Path(__file__).parent/'example/manifest.json').read_text())
assert validate(base)==[], validate(base)
for alteration in ('missing_ref','duplicate','wrong_scope','unknown_claim','missing_locator'):
    data=copy.deepcopy(base)
    if alteration=='missing_ref': data['claims'][0]['evidence_refs']=['E-999']
    if alteration=='duplicate': data['evidence'].append(copy.deepcopy(data['evidence'][0]))
    if alteration=='wrong_scope': data['evidence'][0]['scoped_source_event']='VQ-INC-026/application/app-2502'
    if alteration=='unknown_claim': data['report_claim_refs']=['C-999']
    if alteration=='missing_locator': data['evidence'][0]['original_artifact']=''
    assert validate(data), alteration
print('baseline=PASS negative_tests=5/5 semantic_support=HUMAN_REVIEW_REQUIRED')
