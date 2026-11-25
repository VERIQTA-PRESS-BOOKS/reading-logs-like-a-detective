# Chapter 16 — Companion evidence

VERIQTA PRESS · Reading Logs Like a Detective. This public package contains no commercial chapter prose. The fixed evidence is synthetic, not live Docker capture.

Run `python3 generate_evidence.py` in a fresh directory without `evidence/`, then `python3 inspect_lifecycle.py evidence/` and `python3 validate_fixture.py`. Current package includes generated originals: do not overwrite them.

Native-like fields: `Type`, `Action`, `Actor.ID`, `Actor.Attributes`. Synthetic normalization fields: `scope.boot`, `scope.environment`, application `container_id`, and invented process IDs. Derived IDs `run-01` etc are produced only in analysis, never supplied in raw records.

The first run lasts over 10 seconds; the restart policy remains contextual configuration and does not prove daemon-specific restart decisions or backoff. Root cause of configuration origin remains unresolved.
