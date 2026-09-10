# Playbook Compiler Harvest

The uploaded RevOps compiler and YAML spec are useful, but their local handler registry must be narrowed.

## Keep

- declarative action registry concept
- deterministic play graph compilation
- explicit transitions
- timeout/retry metadata
- terminal outcomes
- compile-time validation
- play versioning
- deterministic artifact hashing

## Change

Generic intelligence handlers become semantic Gate steps:

| Historical action | Current compilation target |
|---|---|
| `research_company` | Gate -> EIE enrichment/research |
| `claude_analyze` | EIE inference where domain inference is the purpose; local LLM only for presentation tasks explicitly owned by RevOps |
| `deal_risk_evaluate` | Gate -> EIE |
| `champion_detect` | EIE + CEG graph context |
| `score_and_rank` | Gate -> CEG `match` |
| `query_neo4j` | forbidden in `l9-revops`; CEG semantic operation |
| `query_graphiti` / `mcp_memory_store` | remove as default authority; use existing constellation memory/context owner if explicitly required |
| `odoo_api_call` | sanctioned operational adapter, ideally behind the current execution capability owner |
| `create_approval_batch` | `l9-revops` approval subsystem |
| `render_template` | `l9-revops` presentation step |
| `telegram_send` / email send | sanctioned communications capability / adapter |

## Compiler output

The compiler should emit an execution DAG whose node types are domain-semantic operations, not service implementation details. The DAG must be transport-agnostic; runtime binds Gate steps through the SDK.
