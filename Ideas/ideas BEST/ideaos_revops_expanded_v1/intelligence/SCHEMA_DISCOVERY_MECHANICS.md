# RevOps Schema Discovery Mechanics

## Purpose

Turn an arbitrary customer's imperfect CRM/ERP schema into the minimum semantic field set required to make reliable RevOps decisions, without demanding a giant upfront implementation project.

## Current architecture

```text
1. CUSTOMER SCHEMA SNAPSHOT
   CRM / ERP / billing fields + mappings + recent records

2. EIE DISCOVERY PASS
   detect missing/weak RevOps evidence
   infer candidate fields and confidence

3. CEG DECISION IMPACT PASS
   determine which missing fields block gates or materially alter scores/ranks

4. INFORMATION-GAIN PRIORITIZATION
   rank gaps by:
     gate criticality
     scoring contribution
     inference unlock value
     expected outcome lift
     acquisition cost / latency

5. TARGETED EIE PASS
   acquire only highest-value missing evidence

6. PROPOSED SEMANTIC DELTA
   proposed field
   evidence source
   confidence
   graph owner/consumer
   gate/scoring impact
   storage/writeback recommendation

7. HUMAN / POLICY ADMISSION
   schema-changing or source-of-record writes require the owning system's policy

8. RE-SCORE AND CONVERGE
```

## Field disposition

Every discovered field receives exactly one disposition:

- `graph_required`: material to CEG matching/scoring/causality
- `enrichment_only`: useful context but not graph semantics
- `source_writeback`: appropriate for source-of-record persistence
- `workflow_ephemeral`: useful only for current play execution
- `defer`: insufficient evidence or low information gain
- `reject`: noisy, prohibited, duplicative, or not decision-relevant

## Highest-leverage gap formula

A downstream implementation should use a value-of-information score approximately proportional to:

```text
priority(field) =
    uncertainty
  x decision_impact
  x inference_unlock_value
  x expected_reliability_gain
  / acquisition_cost_and_latency
```

This operationalizes the old schema-discovery loop using EIE's current adaptive meta-prompt planning and CEG's current gate/scoring semantics.

## Schema evolution must not become schema sprawl

A field is not admitted merely because an LLM can infer it. Admission requires a named consumer and a measurable decision role.
