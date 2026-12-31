SELECT
    pid,
    application_name,
    usename,
    state,
    xact_start,
    query_start,
    clock_timestamp() - xact_start AS transaction_age,
    wait_event_type,
    wait_event,
    backend_xmin
FROM pg_stat_activity
WHERE xact_start IS NOT NULL
  AND pid <> pg_backend_pid()
ORDER BY xact_start
LIMIT 20;