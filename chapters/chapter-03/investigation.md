# Independent investigation — VQ-RLD-LAB-003
**Simulated incident:** VQ-INC-003; 60–75 minutes; Python 3 and shell; no paid services.

Some orders return HTTP 503 after a deployment. An operator alleges broad inventory-service performance deterioration and proposes restarting or scaling the service. Assess this claim without assuming the answer.

1. Preserve five original evidence files, create working copies and a SHA-256 baseline.
2. Examine gateway and orders API evidence for the affected request IDs.
3. Compare inventory-side records while distinguishing remote completion from caller response receipt.
4. Inspect the revision and runtime configuration, recognizing unverified effective settings.
5. Form four competing hypotheses and their contradiction tests.
6. Run evaluate_deadlines.py. Identify what the static comparison supports and cannot reproduce.
7. Create an evidence register and a defensible report with customer impact, observations, hypotheses, predictions, tests, leading interpretation, uncertainties and safe next actions.
8. Verify original files with sha256sum -c evidence.sha256.

The initial diagnosis and selected evidence do not establish a unique production cause.
