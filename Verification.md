# Laboratory verification

These checks use synthetic evidence and disposable lab environments. Start with the requirements printed in your chapter. From the extracted companion root, run `sha256sum -c SHA256SUMS`. Each case may also provide an evidence manifest.

| Chapters | Workflows verified |
|---|---|
| 1–3 | Evidence inventory, correlation, structured log collection, and connection-pool reproduction on Linux. |
| 4–8 | Shared Compose setup and recovery, recorded evidence, live capture, request correlation, clock reconstruction, and an optional tracing exercise on Linux. |
| 9–10 | Recorded evidence analysis, request bursts, connection ownership and concurrency models on Linux. |
| 11–14 | Service startup and recovery, resource-limit reproductions, HTTP gateway failures, and container behavior on Linux. Chapter 14 was verified during its release pass. |
| 15–16 | Kubernetes failure and recovery in a local Kind cluster, and PostgreSQL lock waits, deadlock detection, and recovery. |
| 17–18 | Dependency diagnosis and log pipeline analysis in disposable environments. |
| 19 | Load comparison, profile equivalence, trace correlation and recovery, and Grafana-to-Prometheus p95 queries. |
| 20 | Recorded timeline, offline audit review and read-only host collection. The host needs audit tools and access to the kernel audit subsystem for the two audit probes. A partial capture remains useful when those probes are unavailable. |
| 21 | Offline evidence and report validation, input preparation, and policy checks on Linux. Optional local model and semantic search also ran on macOS. The model produced unsupported evidence IDs, which the exercise asks you to detect. |
| 22 | Four offline case archives, evidence checksums, independent findings, and order reconciliation. |
| 23–24 | Recorded recovery and reconciliation, live interruption and restoration of notification processing, and the final assessment with six unit tests. |

The supplemental report checker passed its baseline, eight malformed-source checks, and eleven evidence variations. The decision practicum passed five source-backed challenges without altering the original case archives.

The supplied checks validate specific behaviors in the documented environments. When a case asks you to judge what the records support, verify the claim against the evidence and document any uncertainty.
