# Chapter 19: When Logs Alone Are Not Enough

Verify the extracted ZIP from its root using `sha256sum -c SHA256SUMS`.
Open `Revised lab materials/Chapter 19`. Use a disposable Linux VM with
an authorized local Docker Engine, Compose, Python 3.10+, Bash, curl, jq
and GNU coreutils. Allow about 4 GiB of available memory for the stack.

Use one unique project and keep it selected through cleanup. Verify
the Docker endpoint and that ports 19081, 19082, 19090, 19300 and 19686
are free before starting. All published ports are loopback-only.

```bash
export COMPOSE_PROJECT_NAME=veriqta-observability19-yourname
docker compose config --quiet
docker compose build defective
docker compose up -d --wait --wait-timeout 120
bash wait-observability.sh
```

Run the two single-client baselines and the two bounded concurrent loads
from the chapter. Use pipefail when using tee. The load script reports
HTTP 503 as an experimental outcome and exits 2 for transport errors.
Read exact counts in the workload output and use Prometheus for sampled
measurements. In Grafana the internal Prometheus URL is
http://prometheus:9090. Use Jaeger service orders-api-observability,
and match a logged trace_id to its Jaeger trace.

For profiling, use a fresh capture directory even if running the exercise
independently. Record both cProfile outputs and compare response hashes.

For the trace-delivery exercise, stop only otel-collector in the current
Chapter 19 project. Confirm the corrected application still works and its
Prometheus target remains up. Restore the Collector and verify a trace
generated after restoration. Earlier buffered spans may arrive later.
Export metrics, traces, profiles and logs before `docker compose down`
in the same project.
