# Chapter 21 — When Logs Alone Are Not Enough

VERIQTA PRESS public companion for *Reading Logs Like a Detective*.

Original **synthetic** evidence; no real customer or production data. Requires Python 3.10+ and standard library only.

The generated evidence is already supplied. Do not overwrite originals. In this directory run:

```bash
python3 -m py_compile generate_evidence.py investigate_signals.py validate_fixture.py
python3 investigate_signals.py evidence/ --job-id receipt-2107 --queue receipts-priority
python3 validate_fixture.py
sha256sum -c evidence.sha256
```

To regenerate, copy the three scripts to a fresh folder without `evidence/`, then run `python3 generate_evidence.py`.

**Queue contract:** publisher ack reports retained work; `ready` is eligible for delivery at snapshot time; `running` is claimed; jobs may be requeued, and `completed` is not proof of customer delivery. The analyzer supports later completions and different valid states, rather than forcing the baseline answer.

Metrics are a stable queue-scoped series and generation; trace IDs are tied to the selected application request/job and parent-child spans. Backlog and worker configuration are **observations**, not confirmed root cause. No live broker, worker or telemetry infrastructure is reproduced.
