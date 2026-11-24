# Worked solution — VQ-RLD-LAB-008

Synthetic instructional data. Keep separate from the independent case.

Three JSONL sources contain 10 records: gateway 2, orders-api 4, inventory 4. Request req-8819 appears in five lines; operation reserve-8819 appears in three. Inventory received-to-completed duration is 450 ms.

One synthetic clock-comparison-agent record estimates inventory-host offset relative to orders-api-host at +4000 ms with ±100 ms uncertainty. It is not independently measured or verified. If applicable, inventory completion at 09:42:17.120 implies API-clock completion between 09:42:13.020 and 09:42:13.220. API abandonment at 09:42:13.100 falls inside this interval: the record does not settle their cross-host ordering. A verified interval entirely on one side would constrain ordering and must be acknowledged.

The caller-side inventory response receipt and order persistence are not independently documented. The logging-contract excerpt is illustrative only, not a verified deployed revision. The gateway's 504 is a recorded HTTP response, not proof of client receipt or of failed persistence.

Possible explanations include response delivery failure, response received followed by caller-side blocking, deadline expiration on another stage and logging loss. No unique root cause is supported. These are fabricated coordinated extracts, not independent field observations.
