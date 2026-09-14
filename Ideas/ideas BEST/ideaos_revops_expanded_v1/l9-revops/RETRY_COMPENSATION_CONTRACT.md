# Retry and Compensation Contract

The historical executor contained useful retry, resume, rollback and dead-letter semantics. The current architecture separates them cleanly.

## Retry

A retry policy declares `max_attempts`, backoff, retryable error classes, and an explicit `on_exhausted` transition. Missing retry-exhaustion behavior is a compile-time failure.

## Compensation

Compensation is NOT an `on_fail` edge. A side-effecting step may declare a distinct compensation operation with its own capability, authority, idempotency and failure policy.

Execution order after a compensatable failure:

1. classify failure;
2. retry when retryable;
3. if retry exhausted and prior side effects require reversal, walk completed compensatable steps in reverse semantic order;
4. run compensation idempotently;
5. if compensation fails, enter `ESCALATED` and create a human-actionable incident packet;
6. preserve the original failure plus every compensation result in the decision trace.

Examples: a CRM stage update may be reversible; an already-delivered email is not. Non-reversible actions must be modeled as such rather than pretending rollback is possible.
