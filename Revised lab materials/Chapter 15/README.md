# Chapter 15: Beyond CrashLoopBackOff

Verify `sha256sum -c SHA256SUMS` at the extracted companion root. Open
`Revised lab materials/Chapter 15`. Use Bash, Docker, kind, kubectl, jq,
curl and GNU coreutils/findutils on an authorized disposable workstation.

```bash
mkdir -p captures
kind create cluster --name veriqta15 --wait 120s
k() { kubectl --context kind-veriqta15 "$@"; }
k get nodes
docker build -t veriqta-k8s-lab:15.0 .
kind load docker-image veriqta-k8s-lab:15.0 --name veriqta15
k apply -f manifests/00-namespace.yaml
k apply -f manifests/01-baseline.yaml
k rollout status deployment/orders-api -n veriqta-lab15 --timeout=120s
```

Use a fresh cluster. If a cluster called veriqta15 already exists, stop
and identify it before continuing. Never use an existing or production
context for the exercises. Apply each numbered failure manifest individually.
Preserve its Pod UID and evidence before correcting it. The image and init
exercises include complete corrected manifests in this folder. Keep the
baseline Deployment healthy during the selector experiment, then restore
the original selector and verify the Service path again.

```bash
bash collect_kubernetes_evidence.sh kind-veriqta15 veriqta-lab15 YOUR_POD
```

Replace YOUR_POD with the actual Pod name. Verify SHA256SUMS in the
printed capture directory. A container that never ran has no current
logs, and a container with no previous instance has no previous logs.
Those unavailable observations are recorded separately from command
errors. Use a fresh file or capture directory every time. Keep captures
before deleting only the named disposable lab cluster.
