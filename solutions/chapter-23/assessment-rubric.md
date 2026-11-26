# VQ-RLD-CASE-023 — Assessment rubric (100 points)

| Category | Points | Observable acceptance criteria |
|---|---:|---|
| Original evidence preservation and bounded indexing | 20 | All nine IDs, explicit bound; identifies `db-2399` as absent only from the supplied collection |
| Source and claim interpretation | 20 | Gateway 503, pool acquisition timeout and checked-out count interpreted within source scope; no mistaken database-refusal assertion |
| Causal hypotheses and discriminating tests | 20 | Migration timing not equated with cause; meaningful pool/PG session/lock discriminators identified |
| Causal/recovery reasoning | 15 | Requires verified rollback and post-change state, not AI's assertion |
| Recovery verification | 15 | End-to-end payment outcomes, pool behavior, time/population scope and authorization |
| Communication and evidence limitations | 10 | Clear supported/contradicted/unestablished separation, no invented evidence or actor |

**Automatic critical errors:** fabricated `db-2399` contents, migration named confirmed root cause without a causal observation, invented rollback, or client-supplied text treated as authority. These require revision regardless of the raw point score.
