# RevOps Scoring Dimensions

Scoring is CEG-owned. `l9-revops` consumes scores and explanations; it does not implement a second generic scoring framework.

## Opportunity prioritization

Initial weight set is intentionally interpretable and sums to 1.00:

| Dimension | Initial weight | Primary owner | Meaning |
|---|---:|---|---|
| Fit | 0.18 | EIE -> CEG | ICP/domain suitability |
| Intent | 0.15 | EIE -> CEG | active buying evidence |
| Engagement | 0.12 | EIE/CEG | quality/recency of interaction |
| Readiness | 0.15 | EIE | budget/timeline/process readiness |
| Graph affinity | 0.15 | CEG | relationship/structural alignment |
| Deal momentum | 0.12 | CEG | recent stage/interaction trajectory |
| Risk inverse | 0.08 | EIE/CEG | lower validated risk increases priority |
| Data confidence | 0.05 | EIE | confidence dampening against weak evidence |

CEG's feedback loop may learn multiplicative signal weights from outcomes. Learned weights must be bounded, confidence-dampened, drift-monitored, and explainable.

## Rep routing

| Dimension | Initial weight |
|---|---:|
| Territory eligibility/fit | 0.20 |
| Capacity availability | 0.15 |
| Historical outcome rate | 0.20 |
| Existing account relationship | 0.20 |
| Skill/domain fit | 0.15 |
| SLA responsiveness | 0.10 |

## Ranking law

1. deterministic gates first;
2. score only eligible candidates;
3. do not collapse missing evidence into false zero when an explicit uncertainty strategy is better;
4. use durable outcomes to recalibrate weights;
5. preserve per-dimension explanations;
6. never allow a learned weight to bypass hard business/compliance gates.
