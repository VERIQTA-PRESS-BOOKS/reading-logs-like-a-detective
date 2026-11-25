# Chapter 17 — Companion investigation solution

Guided: Selected Pod UID a1111111-2222-4333-8444-555555555555. Application listener reported 8080. Effective liveness spec and all three synthetic kubelet probe URIs target 9090. Three attempts precede kubelet killing action, application SIGTERM, graceful shutdown and last termination. The recorded restart count is 3, but only the most recent termination is detailed. Root origin of port mismatch unknown.

Independent: Old Pod container OOM history at 15:29:10 does not alone establish cause of later Pod eviction; eviction status reports ephemeral-storage pressure and node record corroborates a related concern. ReplicaSet SuccessfulCreate references a new Pod UID. New Pod's readiness observation does not negate its later payment dependency timeout. No proven causal link connects old eviction and new timeout. Investigate node resource evidence, old kernel/container history and new upstream dependency logs.
