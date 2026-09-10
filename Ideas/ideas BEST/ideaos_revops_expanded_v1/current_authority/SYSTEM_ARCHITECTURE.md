# Current `l9-revops` Architecture

## System identity

`l9-revops` is a **RevOps domain execution orchestrator**. It is not an enrichment engine, graph engine, generic agent platform, event bus, or CRM.

## Runtime topology

```text
[Trigger]
  schedule | webhook | user | CRM event | payment event | external signal
      |
      v
[l9-revops]
  normalize trigger
  instantiate play
  load tenant policy
      |
      v
[Gate SDK / Gate]
      |
      +--> [EIE]
      |      research + enrich + infer
      |      confidence + uncertainty
      |      data hygiene + next evidence targets
      |
      +--> [CEG]
             sync graph facts
             evaluate gates
             score/rank
             explain contributions
             learn from outcomes
      |
      v
[l9-revops]
  eligibility
  suppression
  autonomy policy
  approval if required
  action plan
      |
      v
[Sanctioned operational adapters]
  CRM / ERP / billing / email / notifications
      |
      v
[Outcome capture]
      |
      +--> Gate --> CEG outcomes
      +--> Gate --> EIE targeted follow-up when new evidence is required
```

## The historical services after convergence

The old SCORE, ROUTE, HEALTH, INSIGHTS, TARGETING, SIGNAL, HANDOFF, OUTREACH, NEGOTIATE, CLOSE, ONBOARD, and METRICS service ideas are not blindly reborn as repositories.

- SCORE -> CEG scoring dimensions + learned outcome weights.
- ROUTE -> CEG candidate ranking + `l9-revops` assignment execution.
- HEALTH -> EIE/CEG readiness and uncertainty signals + RevOps operational health views.
- INSIGHTS -> EIE inference + CEG graph/causal analysis.
- TARGETING -> EIE discovery + CEG ranking.
- SIGNAL -> normalized RevOps trigger/event contract, with EIE/CEG interpretation where needed.
- HANDOFF / OUTREACH / NEGOTIATE / CLOSE / ONBOARD -> RevOps plays unless they later prove independent capability-owner status.
- METRICS -> existing observability substrate plus RevOps-specific metrics definitions.

## Architecture test

A proposed component belongs in `l9-revops` only when all are true:

1. It is domain-specific RevOps orchestration or side-effect policy.
2. EIE cannot own it as enrichment/inference.
3. CEG cannot own it as graph/ranking/learning.
4. Gate SDK cannot own it as transport/runtime/orchestration plumbing.
5. Keeping it in `l9-revops` does not create a second source of truth.
