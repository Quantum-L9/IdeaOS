# Architecture Rewrite Map

## Superseded assumptions

| Donor assumption | Current replacement |
|---|---|
| 8 or 13 RevOps microservices | one `l9-revops` orchestrator plus existing EIE/CEG/Gate owners |
| direct ENRICH <-> GRAPH packet path | Gate-routed SDK transport |
| local `query_neo4j` action | CEG semantic match/sync/outcome actions |
| local score-and-rank handler | CEG domain scoring |
| local generic research / Claude analysis brain | EIE where enrichment/inference is the purpose |
| Graphiti/MCP memory as default RevOps authority | existing constellation context/memory owner only when explicitly required |
| LangGraph/A2A as internal routing authority | Gate + Constellation Node SDK |
| dedicated Health/Insights/Targeting engines | EIE + CEG + observability |
| custom standalone queue/scheduler as architecture law | use current platform/runtime capabilities first; add only if proof requires |
| old PacketEnvelope definitions | canonical `TransportPacket` from Gate SDK |

## Preserved donor strengths

- schema discovery
- EIE/CEG iterative convergence
- graph-native outcome learning
- routing factors
- revenue edge taxonomy
- five operational plays
- play lifecycle consistency
- idempotency/suppression/approval controls
- decision trace requirement
- proof-first pilot cadence
- regression benchmarks
- trust-then-accelerate autonomy
