# Chapter 16: Investigating Database Failures

Verify the companion manifest from the extracted ZIP root. Use Bash, jq,
Python 3, GNU coreutils, and a disposable local Docker Engine with Compose.
Open the extracted Chapter 04 folder and follow its README. Use a fresh,
unique Compose project. In that shell, record the absolute path to the
sibling Chapter 16 directory before opening any SQL session.

```bash
CH16=$(cd "../Chapter 16" && pwd -P)
BASE_URL=$(bash validation/lab-scope.sh --url) || exit 1
docker compose exec -T postgres psql -X -v ON_ERROR_STOP=1 -U orders_app -d orders     < "$CH16/setup_lab.sql"
```

The setup creates only the dedicated chapter16 schema and inventory table.
It fails if the schema already exists. Use the three sessions in the chapter
for lock waiting and timeout. Prepare Session C and your capture directory
before starting the wait in Session B. Record the actual backend IDs,
SQLSTATE 55P03 and the recovery inventory counts. The deadlock exercise
requires both sessions to begin transactions and take the first two locks
before attempting the conflicting updates; either session can receive
SQLSTATE 40P01. Roll both sessions back before scoped cleanup.

For the recorded investigation open Chapter 16. The six evidence files
are already here. No manual transcription or live database is needed.
Verify their dedicated manifest, then analyze the supplied blocking.csv:

```bash
sha256sum -c incident-016.sha256
python3 analyze_blocking.py blocking.csv
```

Expect eight backends, seven edges, seven direct waiters behind PID 4101,
and no cycle in the supplied snapshot. These files are constructed
evidence. Keep live captures and recorded evidence separate.
