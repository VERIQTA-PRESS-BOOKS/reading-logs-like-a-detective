# VERIQTA Lab — Chapter 4 baseline

Synthetic and strictly local **non-production** Flask, NGINX, PostgreSQL, Redis and Python-worker environment.

Requirements: Docker Engine/Compose V2, Bash, host Python 3, curl, grep, about 4 GB RAM. Docker daemon access may be root-equivalent.

```bash
cd lab-environment
cp .env.example .env
docker compose config --quiet
docker compose build
docker compose up -d
bash validation/smoke-test.sh
```

The smoke test requires HTTP 201, a committed PostgreSQL row and a matching worker event. The test fails when correlation cannot be established.

### Controlled failure — isolated laboratory ONLY

After healthy baseline, run:

```bash
bash validation/redis-failure-test.sh
```

The test intentionally stops Redis, expects liveness=200, readiness=503, order=503, and checks the failed order's *committed database row*. It sends exactly one order request. Do **not** retry that order: no idempotency or atomic outbox exists.

Preserve evidence before restoring:

```bash
docker compose logs --tail 100 orders-api notification-worker nginx
docker compose start redis
bash validation/smoke-test.sh
```

Redis persistence is disabled and the worker uses destructive BRPOP: queued messages may be lost. `docker compose down` retains the named PostgreSQL volume; `docker compose down -v` destroys the named PostgreSQL data volume. Preserve evidence first.

**Validation status:** The baseline and controlled Redis failure were exercised on disposable Ubuntu Docker before pinning. The reproducible candidate pins the Python, PostgreSQL, Redis and NGINX image digests and Python dependencies; verify the candidate's current CI run and supported platform before use. This educational lab is not production software.

**Reproducibility and maintenance:** Image digests and Python package versions are intentionally fixed. Update them together in a maintenance change, rebuild, and rerun both the healthy and controlled-failure checks. The recorded validation is for Linux amd64; other architectures and environments require their own verification.
