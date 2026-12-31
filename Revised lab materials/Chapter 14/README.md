# Chapter 14: The Container That Would Not Stay Alive

From the extracted companion root, verify `sha256sum -c SHA256SUMS`.
Open `Revised lab materials/Chapter 14` and use the files supplied there.
Use a disposable Linux VM with local Docker Engine and Compose v2, Bash,
curl, jq, sudo, Python 3 and GNU coreutils/findutils. For the printed
ownership correction, use a conventional Docker engine with direct
UID/GID mapping and a local Unix filesystem visible to the daemon.
Use free loopback port 8084; the image-only baseline publishes an
automatically selected loopback port.

## 014-A: Runtime permission failure

Use a fresh extraction, verify the authorized Docker endpoint, and set
a unique project: `export COMPOSE_PROJECT_NAME=veriqta-ch14-yourname`.
Replace yourname with a unique suffix. From Chapter 14, run
`mkdir -m 0555 storage`, `docker compose config --quiet` and
`docker compose build orders-api`. Follow the chapter's image-only
baseline, the bounded restart observation, and the two ownership checks.
After starting the failing Compose service, resolve its exact container
with `CID=$(bash lab-scope.sh) || exit 1`. Confirm the reported endpoint,
project and bind source before collecting evidence or changing ownership.

Run `bash collect_container_evidence.sh "$CID"`, then verify its manifest
inside the printed capture directory before modifying storage. Live process
and stats probes are unavailable if the container is stopped. A real
collection error still returns a nonzero status. The command-status manifest
records all observations. Verify the same capture again after recovery.
Make a separate recovery capture and observe the service for at least 30
seconds after readiness. Keep non-root execution.

Before cleanup, verify the same scope with lab-scope.sh. From the verified
Chapter 14 project, run `docker compose down`. Keep the captures. The old
storage directory and runtime lock can remain owned by UID 10001. Use a new
extraction and unique project for a repeat run. Do not reuse a storage
directory from a previous recovery as the deliberately unwritable fixture.

## 014-B: Same exit code, different causes

Use the supplied memory_probe.py. Keep the chapter's 64 MiB limit, 64 MiB
memory-plus-swap bound, PID limit and disabled networking. Use unique names
for the OOM container and the separate sleeping container. Limit the time
you wait for the Docker result and inspect the specific container state
before classifying termination. Capture both before removing those exact
containers.

## 014-C: Shared stack

From the extracted companion root, open Revised lab materials/Chapter 04
and follow its README. Verify the project and discovered gateway URL with
`bash validation/lab-scope.sh --url`. Inspect the five expected services,
PostgreSQL's named volume and the Orders API network, then run the Chapter 4
smoke test to check persistence and worker processing.
