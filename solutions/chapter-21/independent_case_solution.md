# VQ-RLD-CASE-021 — Separate worked solution

The histogram population is 1,000 observations with cumulative counts 750 by 0.25s, 910 by 1.00s, 990 by 2.00s, and 1,000 total. Rank 950 falls within the 1–2 second bucket. Under standard linear interpolation: 1 + (950−910)/(990−910) × (2−1) = 1.5 seconds estimated p95. It is not an individual request's exact duration. Two fast traces (128 and 203 ms) do not contradict this aggregate; their sampling policy is unestablished.

One container's throttling counter increases from 0.4 to 5.2 seconds, a difference of 4.8 seconds under no-reset assumptions. That observation does not establish CPU throttling caused service-wide latency. Logs showing success or no ERROR do not negate a latency distribution. Next gather per-instance request-duration histograms and trace sampling policies, correlate slow requests with instance identity, and compare dependency timings and CPU quota/throttling observations. Root cause remains unresolved.
