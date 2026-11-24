# Chapter 15 evidence worksheet

For each client request preserve: request ID; original access source line; NGINX client connection serial; request line; upstream address and status; connect/header/response timing strings; candidate error source line; supporting and contradictory application records; classification; uncertainty; and the next discriminating evidence.

Do not replace `-` with numeric zero. Treat multiple upstream addresses as a list of attempts with corresponding values. Explicitly mark candidate joins as derived; do not invent an NGINX error-log `$request_id`.
