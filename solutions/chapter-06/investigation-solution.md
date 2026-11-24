# VQ-RLD-LAB-006 — Worked solution (do not read before the exercise)

The default source has 60,006 physical lines: 60,005 valid JSON objects and one malformed line at 30008. There are five related records for `req-8607` (lines 30002–30006). The strict JSON parser returns five matches before failing on malformed input, proving only partial extraction. The tolerant parser returns five matches but silently skips the bad line.

The relevant events have consistent synthetic times: lookup starts 14:10:00.001Z, caller timeout 14:10:00.251Z (250 ms), caller abandons 14:10:00.255Z, dependency completes 14:10:00.421Z (420 ms after assumed same start boundary), note 14:10:00.430Z. This does **not** establish caller response delivery, latency measurement semantics or production clock reliability.

`grep ERROR` selects two records, including an INFO record mentioning ERROR inside a note. One event is genuinely error-level. Three routine categories have 20,000 records each; five case events have one each. There are 60,001 unique request IDs, not 60,005 requests. Do not invent an error rate from a dataset lacking verified customer-journey totals.

The initial claim that inventory-service necessarily failed is unsupported. The remote service reports an operation completed after the caller timeout; a short caller deadline is a plausible contributing mechanism but no unique root cause is confirmed.
