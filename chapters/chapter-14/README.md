# Chapter 14 — What the Operating System Was Trying to Tell You

Synthetic operating-system evidence for *Reading Logs Like a Detective*. The book manuscript is private.

## Reproduce

```bash
python3 -m py_compile *.py
python3 generate_evidence.py
python3 inspect_os_evidence.py evidence/
python3 validate_fixture.py
sha256sum evidence/*.jsonl > evidence.sha256
sha256sum -c evidence.sha256
```

The generator refuses to overwrite existing evidence. All events are synthetic; Linux kernel, systemd and cgroup mechanics were not reproduced live. The dataset includes six sources, a gateway post-termination observation, declared process-instance identity, cgroup-local counters and a prior-boot distractor.
