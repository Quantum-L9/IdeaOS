# Approval Contract

Approval is a first-class execution state, not a notification side effect.

A protected step declares:
- approval policy id and version;
- approving authority / role;
- evidence summary presented to the approver;
- exact proposed side effect;
- expiry / stale-decision behavior;
- approve, reject and timeout transitions;
- immutable decision receipt linked to the execution trace.

`deal-close` remains approval-gated for the actual close/source mutation in the initial autonomy posture. Follow-up outbound communication is supervised until trust metrics permit acceleration. Read-only briefs/reviews can auto-execute.
