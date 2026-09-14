# Pilot Proof Structure

The old Sprint01 proof cadence is preserved and updated around the current Constellation.

## Proof objective

Demonstrate a closed loop that is smaller than the old platform proposal but measurably stronger:

```text
source data -> EIE understanding -> CEG ranking -> l9-revops action -> verified outcome -> learned feedback
```

## Suggested gates

| Gate | Evidence |
|---|---|
| Day 7 | `l9-revops` boots with Gate SDK, handlers registered, no peer URLs, play validation green |
| Day 10 | pipeline hygiene runs end-to-end against staging data with 100% decision traces and no duplicate side effects |
| Day 15 | collections runs end-to-end with suppression + approval paths demonstrated |
| Day 20 | EIE -> CEG -> RevOps convergence demonstrated on missing evidence and re-ranking |
| Day 25 | benchmark baseline locked; tenant isolation PASS; >10% p99 regression blocks CI |
| Day 30 | first paid/design pilot agreement or equivalent internal proof customer |
| Day 45 | three live pilots/design partners or equivalent repeatability evidence |
| Day 60 | quantified case study plus formal SELL / RAISE / CONTINUE gate |

## Weekly pilot review

Capture:

- pre/post data completeness and confidence
- ranking surprises and explanations
- actions actually taken
- time saved
- revenue/pipeline/cash outcome
- suppressions/approvals
- integration friction
- operator trust score
- strongest customer quote
- next week's proof target

## Proof hierarchy

`demo < operator use < repeated workflow success < paid pilot < retained paying customer < measurable revenue/cash outcome < repeatable cross-customer outcome`

Higher levels should dominate vanity usage metrics in commercialization decisions.
