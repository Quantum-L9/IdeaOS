# Idempotency Contract

The donor compiler hashes `{playbook, step, version}`. That is useful as a **step definition identity**, but insufficient as a runtime idempotency key.

Every side-effecting current step MUST derive its runtime idempotency identity from:

`tenant + playbook_id + playbook_version + source_event_id + target_entity_id + step_id + semantic_input_digest`

Rules:

1. Retrying the same semantic event MUST not duplicate side effects.
2. Two legitimate executions of the same playbook step for different events MUST not collide.
3. Source-system writes MUST carry the same idempotency identity or a deterministic external key where supported.
4. Approval requests, outbound messages, CRM mutations, payment/collection actions, and outcome writes are side effects.
5. Read-only EIE/CEG calls should still carry transport idempotency/correlation through Gate SDK, but business idempotency is mandatory only where replay changes external state.
6. The decision trace MUST record the idempotency key digest, not secrets or raw sensitive payloads.
