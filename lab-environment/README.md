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

**Validation status:** local static syntax/structure checks completed; live Docker five-container execution and image digest locking remain pending. Do not describe as production tested.
