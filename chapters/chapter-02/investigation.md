# VQ-RLD-LAB-002 — The Timestamp That Changed the Story

**Incident:** VQ-INC-002 · **Duration:** 45–60 minutes · **Cost:** Free · **Synthetic evidence**

## Incident notification
After a logging-pipeline configuration change, order failures are reported. Initial assessment:

> The collector shows that the inventory service failure occurred before the orders API attempted the dependency request. The application must have received an earlier failure notification.

Evaluate the claim without inventing any inventory-service behavior.

## Procedure
1. Create a `working/` directory and copy `evidence/*.jsonl` and `evidence/*.txt` into it.
2. Create a baseline: `sha256sum evidence/*.jsonl evidence/*.txt > evidence.sha256`.
3. Validate files with `python3 inspect_records.py working/application.jsonl` and the corresponding collected file.
4. Confirm `python3 -m json.tool working/application.jsonl` fails because it is a multi-record JSON Lines file.
5. Run `python3 compare_evidence.py` and document field differences, source and collector timestamps, and instance attribution.
6. Complete the evidence register and the preliminary report.
7. Verify the four originals using `sha256sum -c evidence.sha256`.

## Assessment questions
1. Which timestamp is source event time?
2. Which timestamp is collector observation time?
3. Is their arithmetic difference a verified transport delay?
4. Which instance emitted the failed request?
5. Which source fields are missing from collected data?
6. Can original event time be recovered from the collector dataset alone?
7. Is there evidence that inventory failed before the dependency request began?
8. What would establish inventory-side behavior?
9. What is the strongest defensible finding?
10. Which identity, completeness and clock uncertainties remain?

## Report headings
Reported condition; Evidence sources and provenance; Record format and field interpretation; Timestamp assessment; Source identity and request correlation; Missing or transformed evidence; Assessment of initial explanation; Alternative interpretations; Additional evidence required; Confidence and limitations.

**Do not infer an unobserved remote service event or unique root cause.**
