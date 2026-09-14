# Standard RevOps Play Lifecycle

Every RevOps play uses the same bounded lifecycle.

```text
TRIGGER
  -> NORMALIZE
  -> IDEMPOTENCY CHECK
  -> COLLECT CANDIDATES / SUBJECT
  -> EIE CONTEXT + CONFIDENCE
  -> CEG GATES / SCORE / RANK (when decision-relevant)
  -> ELIGIBILITY
  -> SUPPRESSION
  -> AUTONOMY CLASSIFICATION
  -> APPROVAL (when required)
  -> ACTION PLAN
  -> EXECUTE
  -> VERIFY SIDE EFFECTS
  -> DECISION TRACE FINALIZE
  -> OUTCOME CAPTURE
  -> CEG FEEDBACK
  -> OPTIONAL EIE TARGETED RE-ENRICHMENT
  -> TERMINAL STATUS
```

## Terminal states

- `completed`
- `completed_with_suppression`
- `awaiting_approval`
- `rejected_by_policy`
- `blocked_missing_evidence`
- `failed_retryable`
- `failed_terminal`
- `cancelled`

## Play compiler rule

The historical playbook compiler remains useful as a **declarative workflow compiler**, but intelligence actions must compile to Gate-routed semantic steps rather than local generic handlers.

Examples:

- old `research_company` -> Gate -> EIE
- old `deal_risk_evaluate` -> Gate -> EIE
- old `score_and_rank` -> Gate -> CEG
- old `query_neo4j` -> forbidden; replace with CEG semantic action
- old local Graphiti/MCP memory -> do not create a new memory authority without explicit architecture authorization
