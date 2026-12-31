# Chapter 13: The Mystery Behind HTTP Errors

Verify the ZIP with `sha256sum -c SHA256SUMS` from the extracted archive
root. Use Bash, Python 3.10 or newer, jq, grep and GNU coreutils.
For the live labs you also need curl, Docker Engine and Compose on an
authorized disposable Linux VM.

## 013-A: Recorded evidence

From the extracted Chapter 13 directory, run:

```bash
CH13=$PWD
RUN=$(bash prepare-recorded.sh) || exit 1
cd "$RUN"
python3 "$CH13/correlate_http.py" --directory working --output reports/correlated.jsonl
```

Preparation creates a new directory, verifies all eight evidence files
and keeps the original and working copies separate. Start another run
from Chapter 13, or choose a new report filename. Verify original bytes
with `(cd evidence && sha256sum -c ../SHA256SUMS)`.

## 013-B: Isolated HTTP lab

From Chapter 13, verify the Docker endpoint is your authorized local
engine and confirm loopback port 8083 is available. Use a unique project.

```bash
export COMPOSE_PROJECT_NAME=veriqta-http13-yourname
docker compose config --quiet
docker compose up -d --wait --wait-timeout 90
docker compose exec -T gateway nginx -t
docker compose ps
BASE_URL="http://$(docker compose port gateway 80)"
curl -fsS "$BASE_URL/ok"
```

Use the printed endpoint sequence, and check the response request ID
against gateway and upstream logs. The one-second client deadline is
expected to return curl exit 28 with display code 000. Look for 499 in
the gateway logs. Run `bash capture-http.sh` before shutting down.
Inspect the command-status manifest and retained streams. In the same
Chapter 13 project and shell, run `docker compose down` after capture.

## 013-C: Shared stack

Open the extracted Chapter 04 folder and follow its README. Check the
local endpoint, project and URL with `bash validation/lab-scope.sh --url`.
Follow the chapter's authorized Redis interruption, prepared recovery
trap, database verification and bounded readiness check. Keep the
original request ID through all observations. Use the Chapter 4 smoke
test to verify a new transaction and its worker event after recovery.
The failed request's order and notification require separate verification.
