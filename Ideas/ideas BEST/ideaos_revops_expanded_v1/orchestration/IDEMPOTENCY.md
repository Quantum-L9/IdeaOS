# Idempotency

Business idempotency is separate from SDK transport idempotency and both must be preserved.

## Deterministic business keys

- scheduled rule: `tenant:play:entity:rule:business_window`
- stable external event: `tenant:provider:provider_event_id`
- unstable external event: `tenant:provider:event_type:entity_key:payload_hash`
- action: `play_run_id:action_name:target_identity:action_version`
- approval: `play_run_id:approval_policy_id:subject_identity`

## Required behavior

1. write receipt before material execution;
2. unique key prevents duplicate execution;
3. retry may resume from the last verified action;
4. successful action replay returns prior result rather than re-running the side effect;
5. partial failure records exactly what succeeded;
6. compensating action, if supported, is a new traceable action rather than deleting history.
