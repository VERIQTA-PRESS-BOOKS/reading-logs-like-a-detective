# Chapter 20 — When Your Logs Outgrow Your Terminal

VERIQTA PRESS / Reading Logs Like a Detective.

These are original **synthetic** teaching records, not production logs. Python 3.10+; no third-party Python packages or cloud services required.

In an empty copy of this companion folder run:

```bash
python3 -m py_compile generate_evidence.py inspect_collection.py validate_fixture.py
python3 generate_evidence.py
python3 inspect_collection.py evidence/ --operation op-2007 --environment prod
python3 validate_fixture.py
sha256sum evidence/*.jsonl > evidence.sha256
sha256sum -c evidence.sha256
```

Do not run `generate_evidence.py` over existing evidence; the generator intentionally refuses overwriting.

The analyzer supports explicit source, operation, environment, event-time and ingestion-time windows, and a query limit with truncation metadata. It derives source-event identities, unique counts, and stream gaps from the supplied evidence. The original simulation has 14 raw records, 10 selected records, 9 unique source events, 4 early and 5 late ingested unique events, 1 retry copy, and an unresolved inventory sequence 15. Validation: 10 negative tests, 4 query tests, 2 identity tests. No live Loki or collector failure is reproduced.
