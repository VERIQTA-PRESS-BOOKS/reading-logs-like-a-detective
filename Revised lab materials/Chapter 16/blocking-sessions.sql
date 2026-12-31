SELECT
    waiting.pid AS waiting_pid,
    waiting.application_name AS waiting_application,
    blocking.pid AS blocking_pid,
    blocking.application_name AS blocking_application,
    blocking.state AS blocking_state,
    clock_timestamp() - blocking.xact_start
        AS blocking_transaction_age
FROM pg_stat_activity AS waiting
CROSS JOIN LATERAL
    unnest(pg_blocking_pids(waiting.pid)) AS blocker(pid)
JOIN pg_stat_activity AS blocking
    ON blocking.pid = blocker.pid
ORDER BY waiting.pid;