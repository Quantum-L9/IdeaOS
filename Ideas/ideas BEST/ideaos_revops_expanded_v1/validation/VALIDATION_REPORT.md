# Validation Report

```json
{
  "yaml_parse": {
    "proof/TRUST_ACCELERATE_AUTONOMY.yaml": "PASS",
    "proof/BENCHMARK_REQUIREMENTS.yaml": "PASS",
    "intelligence/CEG_REVOPS_DOMAIN_SPEC.yaml": "PASS",
    "intelligence/GRAPH_EDGE_OUTCOME_TAXONOMY.yaml": "PASS",
    "intelligence/EIE_REVOPS_INFERENCE_RULES.yaml": "PASS",
    "current_authority/AUTHORITY_MAP.yaml": "PASS",
    "harvest/SOURCE_HARVEST_MATRIX.yaml": "PASS",
    "orchestration/DECISION_TRACE_CONTRACT.yaml": "PASS",
    "orchestration/SUPPRESSION_POLICY.yaml": "PASS",
    "orchestration/EXECUTION_CONTRACT.yaml": "PASS",
    "orchestration/APPROVAL_POLICY.yaml": "PASS",
    "transforms/OLD_SERVICE_TO_CURRENT_OWNER.yaml": "PASS",
    "plays/pipeline_hygiene.yaml": "PASS",
    "plays/winback.yaml": "PASS",
    "plays/event_triggers.yaml": "PASS",
    "plays/dark_funnel.yaml": "PASS",
    "plays/collections.yaml": "PASS"
  },
  "required_capabilities": {
    "EIE\u2194CEG convergence loop": {
      "file": "intelligence/EIE_CEG_CONVERGENCE_LOOP.md",
      "status": "PASS"
    },
    "schema discovery mechanics": {
      "file": "intelligence/SCHEMA_DISCOVERY_MECHANICS.md",
      "status": "PASS"
    },
    "RevOps ontology concepts": {
      "file": "intelligence/REVOPS_ONTOLOGY.md",
      "status": "PASS"
    },
    "scoring dimensions": {
      "file": "intelligence/SCORING_DIMENSIONS.md",
      "status": "PASS"
    },
    "routing factors": {
      "file": "intelligence/ROUTING_FACTORS.md",
      "status": "PASS"
    },
    "graph edge/outcome taxonomy": {
      "file": "intelligence/GRAPH_EDGE_OUTCOME_TAXONOMY.yaml",
      "status": "PASS"
    },
    "play lifecycle": {
      "file": "orchestration/PLAY_LIFECYCLE.md",
      "status": "PASS"
    },
    "pipeline hygiene": {
      "file": "plays/pipeline_hygiene.yaml",
      "status": "PASS"
    },
    "collections": {
      "file": "plays/collections.yaml",
      "status": "PASS"
    },
    "dark funnel": {
      "file": "plays/dark_funnel.yaml",
      "status": "PASS"
    },
    "winback": {
      "file": "plays/winback.yaml",
      "status": "PASS"
    },
    "event-trigger semantics": {
      "file": "plays/event_triggers.yaml",
      "status": "PASS"
    },
    "idempotency": {
      "file": "orchestration/IDEMPOTENCY.md",
      "status": "PASS"
    },
    "suppression": {
      "file": "orchestration/SUPPRESSION_POLICY.yaml",
      "status": "PASS"
    },
    "approvals": {
      "file": "orchestration/APPROVAL_POLICY.yaml",
      "status": "PASS"
    },
    "decision traces": {
      "file": "orchestration/DECISION_TRACE_CONTRACT.yaml",
      "status": "PASS"
    },
    "pilot proof structure": {
      "file": "proof/PILOT_PROOF_STRUCTURE.md",
      "status": "PASS"
    },
    "benchmark requirements": {
      "file": "proof/BENCHMARK_REQUIREMENTS.yaml",
      "status": "PASS"
    },
    "trust\u2192accelerate autonomy": {
      "file": "proof/TRUST_ACCELERATE_AUTONOMY.yaml",
      "status": "PASS"
    }
  },
  "ceg_spec_checks": {
    "prioritize_opportunity_weight_sum": {
      "value": 1.0,
      "status": "PASS"
    },
    "route_to_rep_weight_sum": {
      "value": 1.0,
      "status": "PASS"
    },
    "edge_node_refs": "PASS",
    "gds:revops_louvain": "PASS"
  },
  "errors": [],
  "overall": "PASS"
}
```
