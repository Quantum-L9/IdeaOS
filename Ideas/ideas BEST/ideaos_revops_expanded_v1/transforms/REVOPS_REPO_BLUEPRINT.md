# Proposed `l9-revops` Repository Blueprint

```text
l9-revops/
├── pyproject.toml
├── README.md
├── AGENTS.md
├── src/l9_revops/
│   ├── app.py                    # SDK node bootstrap only
│   ├── handlers.py               # semantic RevOps actions
│   ├── orchestration/
│   │   ├── play_runner.py
│   │   ├── convergence.py
│   │   ├── state.py
│   │   └── compiler_adapter.py
│   ├── policy/
│   │   ├── eligibility.py
│   │   ├── suppression.py
│   │   ├── autonomy.py
│   │   └── approvals.py
│   ├── execution/
│   │   ├── action_plan.py
│   │   ├── idempotency.py
│   │   ├── verifier.py
│   │   └── outcomes.py
│   ├── trace/
│   │   └── decision_trace.py
│   └── adapters/
│       └── <only sanctioned source-system/communication adapters not already owned elsewhere>
├── plays/
│   ├── pipeline_hygiene.yaml
│   ├── collections.yaml
│   ├── dark_funnel.yaml
│   ├── winback.yaml
│   └── event_triggers.yaml
├── contracts/
│   ├── play.schema.json
│   ├── decision_trace.schema.json
│   ├── outcome.schema.json
│   └── approval.schema.json
├── tests/
│   ├── unit/
│   ├── contracts/
│   ├── integration/
│   └── e2e/
└── docs/
    ├── architecture.md
    ├── runbook.md
    └── proof-plan.md
```

## Cross-repo changes

EIE:
- land RevOps inference/KB additions needed by the field model
- expose/confirm semantic actions used by RevOps through current SDK registration

CEG:
- land `domains/revops_domain_spec.yaml`
- add only genuinely missing computation/gate primitives, never hardcode RevOps logic in engine Python if domain YAML can express it

Gate / registry:
- register `l9-revops` semantic actions and routes using existing birth/registration process
