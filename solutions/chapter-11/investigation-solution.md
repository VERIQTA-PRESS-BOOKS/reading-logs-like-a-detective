# Chapter 11 — Worked solution (open only after investigation)

**All records deliberately synthetic.** Original gateway: 200 request-completion records distributed across complete hours 09:00–10:00 UTC and 10:00–11:00 UTC. Worker: 32 retry-failed event records. Collector: four delivery records referring to **two** gateway source-event IDs; these are not additional HTTP requests. Physical total is 236 across three files.

| Window | Route | Requests | Failed | Rate |
|---|---|---:|---:|---:|
| Baseline | standard | 90 | 9 | 10% |
| Baseline | priority | 10 | 3 | 30% |
| **Baseline total** | | **100** | **12** | **12%** |
| Current | standard | 50 | 5 | 10% |
| Current | priority | 50 | 15 | 30% |
| **Current total** | | **100** | **20** | **20%** |

Under the constructed complete gateway event population, both within-route rates stay unchanged. The increased weight of priority traffic (10% to 50%) accounts arithmetically for the aggregate increase. Baseline-weight standardization yields 90% × 10% + 10% × 30% = 12%, not the observed current mix's 20%. The statistical conclusion is about observed log records, not underlying stochastic probabilities.

Worker retry errors rise from 8 to 24 but have no evidence-backed relation to the HTTP request IDs. The four collector-deliveries records are two source events observed twice at a later ingestion time; counting them as new HTTP errors would corrupt the denominator. The lab cannot establish why priority has a higher failure rate; request-path, version, dependency and collection checks remain hypotheses.

Fixture regression checks the totals and rejects six invalid inputs. Checksum verification is integrity relative to the local generated baseline, not independent authenticity.
