# Routing Factors

The donor ROUTE engine becomes a CEG ranking problem plus an `l9-revops` assignment action.

## Candidate eligibility

- active rep
- tenant/team membership
- territory / segment eligibility
- capacity below configured ceiling
- required language/product/industry capability where applicable
- no exclusion / conflict edge

## Ranking factors

- territory fit
- current capacity
- historical win/conversion rate for comparable work
- existing relationship with account/contact
- skill/domain fit
- SLA performance
- graph community/affinity when useful
- current strategic load and account continuity

## Routing decision record

The result consumed by `l9-revops` must include:

- query identity and match direction
- eligible candidate set
- rejected candidates with failed gates
- per-candidate dimension scores
- total score and rank
- learned-vs-default weight versions
- missing evidence
- selected rep
- policy reason
- assignment idempotency key
- eventual outcome

## Important correction

`l9-revops` does not issue raw Neo4j queries and does not own a local `score_and_rank` handler. It asks CEG through Gate for a semantic match/rank operation and then executes the assignment through the sanctioned operational adapter.
