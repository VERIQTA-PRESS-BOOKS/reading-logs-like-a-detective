# Chapter 8 — VERIQTA validation record

Case VQ-INC-008, laboratory VQ-RLD-LAB-008; entirely synthetic.

Local execution:
- Python source compilation passed for generator, inspector, and logging excerpt.
- Generated 3 JSONL sources, 10 valid JSON objects (gateway 2, orders API 4, inventory 4).
- Request-ID matches 5; operation-ID matches 3.
- Inventory local duration 450 ms, matching the recorded field.
- Conditional completion interval on API clock is 09:42:13.020–13.220, overlapping API abandonment at 09:42:13.100.
- Inspector reported conditional_intervals_overlap=True, offset_measurement_verified=False and execution_root_cause=UNDETERMINED.
- SHA-256 baseline verification: all 3 source files passed.

No real system outage, NTP comparison, response delivery, or application logging coverage was reproduced. Cross-platform technical validation and final paperback/Kindle checks remain publication gates. Source filenames and technical component identifiers match the chapter's companion lab.
