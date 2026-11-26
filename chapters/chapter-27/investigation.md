# Reader investigation worksheet — VQ-RLD-FINAL-001

Do not consult the instructor solution before completing the case.

1. Establish what `POST /orders` returned for each tenant and order. What does that response guarantee?
2. Record the original order, outbox, relay, broker delivery, worker, dedupe and projection event IDs for each order.
3. Separate `event_id` (log record), `message_id` (business message), `delivery_id` (delivery attempt), `dedupe_key` (application policy key), and `(tenant, order_id)` (business subject).
4. Investigate why `ord-2702` remains pending while two control orders are ready. Test message loss, transport failure, consumer crash, dedupe suppression, slow projection and unrelated release hypotheses.
5. Compare the domain-level idempotency contract to the observed dedupe-key configuration. Distinguish contract disagreement from proof of all affected orders.
6. Evaluate the zero-result worker-error search using its coverage field; evaluate 'delivery acknowledged' and 'worker duplicate suppressed' under their different source contracts.
7. Identify the smallest justified containment, any required operator approval, and independent evidence of durable fulfillment and correct replay behavior. Do not execute a real replay.
8. Deliver an evidence register, timeline, hypothesis matrix, written finding, outstanding-evidence register and verification plan.
