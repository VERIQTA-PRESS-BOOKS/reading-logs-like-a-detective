# VQ-RLD-LAB-010 — Worked solution (do not read before the case)

The independent case uses `edge-1047`, not the guided teaching identifier `edge-1002`. The evidence package contains **17 JSON objects across six sources**, plus one synthetic NGINX-style error line. `follow_request.py` reports seven direct request matches, one operation key, one staging operation-ID collision, and nine unique source-position records in the target production journey.

The source journey includes two gateway access observations, one normalized gateway error association, four application records and two production inventory records. The staging inventory key collision must not be joined. The `postgres` pool warning, worker job error, and another HTTP request reusing `client-key-reused` are unrelated to this journey.

The orders API reports an inventory result and preparing HTTP 200. The normalized gateway error reports an invalid upstream header, and gateway access reports a final 502 after one modeled upstream attempt, with no recorded retry. **Do not** conclude the app emitted HTTP 502 or that it transmitted a valid response. The NGINX-style error line is fabricated; the normalized `edge_request_id` on its projected record is derived through a simulated connection/route join, not native error-log content. No real invalid-header traffic was executed.

The defensible next step is inspecting actual NGINX error/access data, effective proxy config, app-server response writing, or reproducing specific invalid upstream header behavior. This case locates the suspicious boundary but does not prove an exact root cause.
