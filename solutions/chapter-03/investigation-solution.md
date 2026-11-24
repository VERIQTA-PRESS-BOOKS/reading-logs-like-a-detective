# Worked solution — VQ-RLD-LAB-003

**Synthetic instructional dataset.** Review after attempting the independent lab.

The gateway records three 503s (req-7202, req-7204, req-7206), one post-deployment 201 (req-7203), and one pre-deployment 201 (req-7199). The orders API reported timeout events for the failed IDs. The inventory service reported successful local completion of the associated operations. Remote completion does **not** prove that a response reached the caller.

A single pre-deployment duration of 470 ms cannot establish a baseline. Selected post-deployment durations were 430, 180, 450 and 500 ms. Revision records reported an 800 ms deadline before deployment and 250 ms afterward, although effective runtime behavior is not independently established.

The static model classifies one operation within and three exceeding 250 ms; all four within 800 ms. This is consistent with selected customer-visible outcomes but does not reproduce caller scheduling, network transmission or actual timeout enforcement.

**H1:** Broad outage weakened by successful remote operations. **H2:** Shorter deadline supported but unconfirmed. **H3/H4:** Network and pool conditions unresolved. Mechanisms may coexist.

Next checks: effective client configuration and revision, controlled delay reproduction in an isolated environment, per-request traces, pool acquisition telemetry, and relevant network data. Any production mitigation must be authorized and verified.

**Defensible finding:** Evidence favors investigating the shorter client deadline as a contributor, not claiming a uniquely established production root cause. The standalone examples/ files are not additional incident evidence.
