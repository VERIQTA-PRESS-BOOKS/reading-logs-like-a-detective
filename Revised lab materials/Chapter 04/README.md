# Chapter 4: Building Your Investigation Laboratory

Use a disposable local Docker Engine with Compose, Bash, curl, jq, Python
3.10 or newer, and GNU sha256sum. Extract the ZIP and open this Chapter 04
folder in the shell that can reach the daemon. For a VM-based engine, the
daemon must be able to see the paths to the files you publish or bind-mount.
Use the files already in this folder.

Copy the initial environment settings and choose a unique project name so
parallel copies of the lab do not share state. Use a free loopback port in
.env if 8080 is already occupied. The scope check will discover the port.

```bash
cp .env.example .env
chmod 600 .env
export COMPOSE_PROJECT_NAME=veriqta-ch04-yourname
docker compose config --quiet
docker compose build orders-api
docker compose up -d --wait --wait-timeout 120
docker compose ps -a
docker compose exec -T nginx nginx -t
BASE_URL=$(bash validation/lab-scope.sh --url) || exit 1
export BASE_URL
bash validation/smoke-test.sh
```

Check the displayed local Docker endpoint, project and loopback URL.
The scope check expects the chapter's compose.yaml and a local Unix socket.
It checks the running lab's labels and published gateway port. Confirm that the
daemon is one you are authorized to use. An SSH-forwarded Unix socket can still
reach a remote daemon.

For either failure exercise, type LOCAL followed by the displayed project
name when prompted. The scripts write to fresh run directories in evidence/.
Use the written lab steps to interpret which operations succeeded or failed.

```bash
bash validation/redis-failure-test.sh --local-lab-only
bash validation/worker-failure-test.sh --local-lab-only
bash validation/smoke-test.sh
```

If you stop a manual experiment midway, verify the scope again and restart
the stopped service with docker compose start redis or docker compose start
notification-worker. Rerun the smoke test. Keep the IDs and exported evidence
with your lab report. In the Redis experiment, distinguish restored service
from the order that committed without a successful notification publication.

Use docker compose down for ordinary shutdown after verifying scope.
For a deliberate factory reset, run bash validation/reset-lab.sh while the
lab is running and type RESET followed by the displayed project name. This
removes the project's PostgreSQL data volume and stored orders. Start the
lab again with the same Compose startup command and run a fresh smoke test.
