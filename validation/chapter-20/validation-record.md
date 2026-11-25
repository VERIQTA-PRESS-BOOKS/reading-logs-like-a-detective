# Chapter 20 — Synthetic validation record

Fixed fixture: 14 raw records across gateway, orders, inventory and collector; 10 selected, 9 unique, 4 early, 5 late, 1 duplicate copy. Stream gap [15] is derived from retained source sequences. Locally verified Python compilation, analyzer, 10 negative tests, 4 query tests, 2 identity tests, and 4 source-file SHA-256 checks. These are synthetic fixtures; no real Grafana Loki/Elastic/OpenTelemetry collector behavior was reproduced. The origin of the inventory capacity policy and missing sequence's content are unknown.
