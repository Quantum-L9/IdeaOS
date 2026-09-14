# Harvest v2 Validation Report

Status: **PASS**

## Coverage

- Dropbox donor files accounted for: 44
- Semantically unique donor files: 42
- Historical duplicate files: 2
- Prior v1 baseline embedded: yes
- v1 mandatory integration set preserved: 19/19
- Six historical Cypher plays transformed: 6/6

## Structural checks

- YAML parse errors: 0
- Playbook static errors: 0
- CEG `prioritize_opportunity` default weight sum: 1.0000
- CEG `route_to_rep` default weight sum: 1.0000
- Side-effect idempotency required: enforced in generated playbooks
- Retry exhaustion explicit: enforced in generated playbooks
- Compensation separated from failure routing: contract present
- Direct peer/Neo4j negative architecture: explicitly forbidden

## Known qualifications, not harvest failures

1. Exact Odoo field names must be checked against the live/current Odoo model.
2. The EIE RevOps domain candidate must be run through current EIE domain/rule tests. Current EIE `rule_engine.py` treats `value_expr` as a literal, so donor computation expressions are intentionally not copied as executable rules.
3. The CEG RevOps candidate must be run through current `tools/validate_domain.py` and contract scanner in-repo.
4. The current communications capability owner and approved Gate SDK version pin must be resolved during implementation.

## Errors

YAML: []

Playbooks: []
