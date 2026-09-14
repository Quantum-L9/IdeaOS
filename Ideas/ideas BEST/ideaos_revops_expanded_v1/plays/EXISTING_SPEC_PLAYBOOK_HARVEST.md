# Existing Uploaded RevOps Spec: Playbook Harvest

The current uploaded `spec.yaml` contributes six useful operator-facing playbooks. Preserve them, but rebind generic intelligence to EIE/CEG.

| Play | Keep | Rebind |
|---|---|---|
| Daily Sales Brief | pipeline snapshot, metrics, priorities, stale items, daily activities, delivery | priority ranking -> CEG; context/risk -> EIE |
| Pipeline Review | active deals, ranking, report | deal scoring/ranking -> CEG; deal risk/context -> EIE |
| Follow-Up Run | stale lead selection, per-lead context, drafts, approval batch | enrichment -> EIE; ranking -> CEG |
| Post-Call Log | structured extraction, CRM log, stage/follow-up decision, notify | inference -> EIE when semantic; graph outcome update -> CEG through Gate |
| Deal Close | fetch, terms summary, approval, stage update, confirmation | material close remains RevOps approval/execution; CEG records outcome |
| Account Expansion | event trigger, account priority, notify | signal interpretation -> EIE; expansion ranking -> CEG |

The compiler is retained as a possible DAG compiler, not as a place to recreate `query_neo4j`, `score_and_rank`, `deal_risk`, or generic research handlers.
