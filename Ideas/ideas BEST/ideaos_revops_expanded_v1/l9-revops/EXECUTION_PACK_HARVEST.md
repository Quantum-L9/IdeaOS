# Historical Cypher Execution Pack Harvest

The Cypher folder is treated as an **execution-semantics donor**.

## Preserved nearly intact as semantics

- declarative Playbook / Step / Action / Terminal model;
- explicit success, failure, gate-failure and timeout transitions;
- per-step timeout and retry declarations;
- deterministic playbook hashing/version identity;
- entry-step and reachability model;
- execution + step execution history;
- resume after safely completed work;
- rollback/compensation intent;
- escalation on unrecoverable compensation failure;
- deterministic static validators;
- runtime and business observability questions;
- six concrete RevOps plays.

## Rewritten

- Neo4j is no longer the constitutional workflow runtime;
- local handler classes become semantic capability bindings;
- direct Neo4j queries disappear from l9-revops;
- Graphiti/MCP memory are not default authorities;
- packet lineage is referenced from Gate SDK rather than reimplemented as `EnvelopeNode`;
- retry exhaustion is mandatory and explicit;
- compensation is separate from ordinary failure routing;
- static step-definition hashes are not sufficient as runtime idempotency keys;
- generic intelligence actions route to EIE/CEG.

## Result

The donor's **formal execution language survives** while its obsolete topology is removed. The new `l9-revops` node can therefore remain small: it compiles and executes domain playbooks, while EIE understands and CEG reasons/ranks.
