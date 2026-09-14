# QA and Red-Team Protocol

## Mission

Attempt to invalidate both the business thesis **and the proposed realization depth** before capital, reputation, or execution capacity is committed.

## Attack Surfaces

- problem may not be painful enough
- customer or budget owner may be wrong
- distribution may be uneconomic
- offer may be difficult to explain or trust
- economics may depend on optimistic assumptions
- autonomous agents may lack tools, authority, reliability, or observability
- L9 reuse may be overstated or create coupling
- data, legal, security, or privacy constraints may block operation
- operating complexity may erase margin
- incumbent or substitute responses may be underestimated
- founder or team dependencies may be hidden
- scaling may reduce quality or increase risk
- selected realization depth may be too deep and create unnecessary company/operations surface
- selected realization depth may be too shallow and leave avoidable proof discount or weak bargaining power
- a supposed strategic buyer may be hypothetical rather than evidence-backed
- an originator may be duplicating a downstream owner's existing distribution, manufacturing, fulfillment, support, or compliance stack
- sunk effort may be masquerading as required future work

## Realization-Depth Attacks

For every authorizing decision, ask:

1. What material uncertainty is removed by building one stage deeper?
2. What additional value or bargaining power is created by that deeper stage?
3. Could a credible partner/acquirer perform that deeper stage more efficiently using existing capabilities?
4. Does the originator need to own the deeper surface to prove the core invariant or defend the moat?
5. What proof discount remains if the project stops at blueprint, prototype, pilot, or repeatable proof?
6. What time, capital, people, and irreversible complexity are added by continuing?

If the incremental proof/value gain does not justify the incremental burden, recommend a shallower realization mode.

## Finding Contract

Each finding includes:

- id
- claim challenged
- evidence
- severity: critical, high, medium, low
- confidence
- failure mechanism
- business impact
- required repair or validation
- disposition: resolved, mitigated, accepted, converted_to_condition, unresolved

A realization-depth finding may challenge the selected mode itself, for example `BUILD_TO_SCALE is not justified because the downstream distribution stack already exists in a credible buyer class`.

## Refinement Loop

1. red-team issues findings
2. business-plan agent responds point by point
3. plan and/or realization mode is modified with visible change log
4. red-team verifies dispositions
5. unresolved critical findings force HOLD or NO_GO

The refined plan must not delete the original finding history.

## Anti-overbuild invariant

Never repair a weak strategic-owner thesis by automatically choosing `BUILD_TO_SCALE`. If buyer evidence is weak, the correct repair may be additional evidence acquisition, `BUILD_TO_PROVE`, or a bounded optionality plan rather than immediate vertical integration.
