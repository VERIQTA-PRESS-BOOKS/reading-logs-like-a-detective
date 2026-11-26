# VQ-RLD-CASE-023 — The Incident Report That Cited an Event That Never Existed

This is the complete **bounded nine-record synthetic evidence export** supplied for the independent case. It is not claimed to be an exhaustive real production history. Event `db-2399` is not represented in this collection.

Verify the provided population with:

```bash
python3 - <<'PY'
import json
from pathlib import Path
p=Path('independent-evidence.jsonl')
rows=[json.loads(x) for x in p.read_text().splitlines()]
assert len(rows)==9
print('records',len(rows))
print('db-2399 in supplied collection',any(x['event_id']=='db-2399' for x in rows))
PY
```

Identify source/event IDs, compare the simulated model summary in Chapter 23 with the original records, distinguish pool exhaustion from database refusal, evaluate temporal migration association without asserting causation, and specify rollback and customer recovery verification. A separate instructor solution and rubric are in `solutions/chapter-23/`, not in this case file.
