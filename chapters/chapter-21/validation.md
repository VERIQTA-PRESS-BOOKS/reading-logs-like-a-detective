# Chapter 21 — Laboratory validation

- Synthetic: 7 JSONL evidence files, 14 initial records.
- Compiled and executed Python generator, analyzer and tests.
- Fixed fixture: PASS.
- Contradictory/malformed mutations: 12/12 rejected.
- Valid alternative histories: 4/4 accepted/classified (later completion, completed state, declining backlog, pre-snapshot completion requiring requeue evidence).
- Original-source integrity SHA-256: 7/7.
- Observed queue-ready gauge increased 5 to 71; submitted counter increase 68; completed increase 2.
- Worker concurrency reduction observed on one instance; causal origin NOT ESTABLISHED.
- Real broker or production trace sampling NOT reproduced.
