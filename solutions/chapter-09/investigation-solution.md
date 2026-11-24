# VQ-RLD-LAB-009 — Worked solution

**Read after the independent exercise. All sources are synthetic.**

- Source counts: 3 gateway, 4 orders API, 4 clock comparisons = 11 records; six target-request records.
- The gateway reports HTTP 504 at `16:08:21.200`, with normalized request duration 1200 ms and an invented single-upstream timeout measurement of 900 ms. The remaining 300 ms cannot be labeled network delay.
- The orders API records response preparation at `16:08:23.050`; local monotonic elapsed duration is 600 ms. This records preparation, not delivery.
- Two incident-bracketing comparisons estimate the orders-api host ahead of the gateway by 2150 ms ±50 ms. The **conditional** offset range is 2100–2200 ms.
- The derived application preparation interval on the gateway clock is `16:08:20.850–16:08:20.950`. This lies entirely **before** the gateway log time `16:08:21.200`; under the stated assumptions, the initial claim of later application preparation is contradicted.
- The `wrong-host` entry compares a different clock, so it must not be used. The `late` entry is beyond the event and cannot replace historical measurements without additional clock-change evidence.
- A valid ordering claim is not the same as an explanation of the gateway's 504. Potential issues include upstream response handling, timeout and error paths, and a missing delivery observation. No root cause is verified.
- The generated records cannot independently corroborate an actual NGINX or chrony event. The pre/post comparison only yields a valid historical bound when its applicability is assumed.
