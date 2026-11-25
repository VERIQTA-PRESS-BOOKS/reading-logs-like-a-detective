# Guided evidence worksheet

- Preserve all three sources and verify SHA-256.
- Select only operation op-1901 / order ORD-1901, excluding two context records.
- Reconstruct both physical attempts under a single logical operation.
- Compare tenant, fingerprint, attempt, trace context and idempotency identity.
- Establish receiver-reported effects and caller-observed results separately.
- Note the 400ms timeout and late first response-write attempt.
- Explain why neither packet loss nor current durable inventory state is established.
- Identify the code/configuration evidence needed to explain the changed retry key.
