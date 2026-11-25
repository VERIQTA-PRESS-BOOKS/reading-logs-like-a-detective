# VQ-RLD-LAB-017 validation record

Environment: Python 3, local filesystem only.
Classification: execution-verified synthetic fixture; documentation-verified Kubernetes behavior; no live Kubernetes reproduction.
Observed: 6 JSONL sources, 14 generated records, 12 matching selected Pod UID; 3 synthetic probe observations, 1 kubelet killing action, 1 application SIGTERM. One historical execution explained, reported restartCount=3. Nine negative tests expected to reject contradictory fixtures.
No external network, cluster writes, privileges, actual OOM or container termination used.
