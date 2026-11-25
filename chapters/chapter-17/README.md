# Chapter 17 — Beyond CrashLoopBackOff (public companion)

Synthetic teaching evidence, not live VERIQTA production logs. Python 3.10+; standard library only.

From this directory run `python3 generate_evidence.py` (only once), `python3 inspect_pod_evidence.py evidence/`, `python3 validate_fixture.py`, and `sha256sum -c evidence.sha256`. The generator refuses overwrites. For a second run use a fresh copy of the source directory without `evidence/`.

Six source files distinguish Pod status, effective spec, per-probe synthetic kubelet observations, aggregated API Event, application output, and unrelated context. One of three reported restarts is documented; previous causes are unestablished. Never treat constructed per-probe records as native Kubernetes Events. The full commercial manuscript is excluded.
