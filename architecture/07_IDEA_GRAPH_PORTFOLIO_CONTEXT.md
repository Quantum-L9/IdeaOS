# Idea Graph Portfolio Context

## Decision

IdeaOS is portfolio-aware but is not the portfolio graph engine.

`Ideas/` is the first-class corpus and IdeaOS remains authoritative for idea identity, source lineage, lifecycle state, Dream/Invariant/Wedge/Proof, decisions, proof state, and execution state. `Quantum-L9/Cognitive.Engine.Graphs` (CEG) is the semantic owner of cross-idea graph intelligence: intersections, leverage, centrality, matching, graph-derived ranking, and learned portfolio signals.

This is a strict ownership boundary, not an implementation convenience.

## Canonical flow

```text
Ideas/
  |
  v
IdeaOS source binding / expansion
  |
  v
IdeaGraphProjection
  |  source truth only; no rank or derived intersections
  v
external L9 transport adapter
  |
  v
CEG / idea-portfolio domain
  |  graph traversal, matching, leverage, centrality, ranking
  v
IdeaGraphContextPacket
  |  versioned evidence bound to the request
  v
IdeaOS expansion / decision context
```

IdeaOS must not import a CEG driver, Neo4j driver, Gate client, TransportPacket implementation, or local portfolio scorer to make this work. The production adapter is supplied by the host runtime through `IdeaGraphProvider`, the same boundary style used for external commercial evidence.

## IdeaGraphProjection

`ideaos.idea-graph-projection/v1` is the only IdeaOS-authored graph input contract.

It may state only source-grounded assertions such as:

- an idea produces or requires a capability;
- an idea produces or uses a substrate;
- an idea produces or requires a proof or data asset;
- an idea targets a market or customer type;
- an explicit idea dependency exists.

Every assertion carries an epistemic state and source references. The projection may not contain portfolio score, rank, centrality, graph community, inferred cross-idea relation, or learned weight.

The projection is derived evidence, not a replacement for the underlying canonical idea artifact.

## CEG-derived relationships

The `idea-portfolio` CEG domain may derive relationships including:

- `ENABLES`
- `ACCELERATES`
- `DE_RISKS`
- `SHARES_SUBSTRATE`
- `SHARES_MARKET`
- `CREATES_DATA_FOR`
- `VALIDATES`
- `BLOCKS`
- `COMPETES_WITH`
- `CANNIBALIZES`
- `SUBSUMES`

These relationships are graph evidence. They never silently become IdeaOS source truth.

## Portfolio context intake

The IdeaOS runtime exposes `idea_graph_context` as a provider-backed `external_read` operation. It validates the request, requires the provider's semantic owner to be CEG, binds the result to the exact request digest, and validates the returned graph snapshot and evidence.

A graph-context result includes:

- the CEG domain and graph revision used;
- CEG engine/domain-spec provenance sufficient for replay;
- incoming, outgoing, bidirectional, and conflict intersections;
- evidence state and confidence for every derived relation;
- optional CEG-owned portfolio ranking context;
- the exact IdeaOS request digest.

Runtime execution is non-deterministic because current external state may change between calls. The returned artifact must nevertheless identify the graph and domain snapshot used so a decision can be audited against the evidence actually observed.

## Expansion integration

After binding and extracting the original center, the expander should request portfolio context when multiple first-class ideas exist and an Idea Graph provider is available. It asks CEG both directions:

1. what existing ideas, capabilities, proof, data, or substrate materially help this idea;
2. what other ideas this idea would materially enable, accelerate, validate, or de-risk;
3. what ideas conflict, duplicate, cannibalize, block, or subsume it;
4. CEG's portfolio ranking context when material to sequencing.

The expander consumes those results as evidence during Wide / Deep / Return-to-Center. It does not reproduce CEG calculations.

If a material portfolio query cannot be performed, record the missing context as an `UNKNOWN`; do not invent portfolio relationships from memory merely to complete the dossier.

## Decision integration

An exact `IdeaGraphContextPacket` may be embedded in `DecisionContext`. The decision handoff binds that packet into `IdeaExpanderDecisionNodeInput`, ensuring the board evaluates the actual portfolio evidence observed by expansion.

Portfolio ranking is not decision authority:

```text
IdeaOS decision node: should this idea proceed?
CEG Idea Graph: how does this idea intersect with and rank within the portfolio?
```

A high CEG rank cannot convert HOLD or NO_GO into authorization. A GO does not imply that IdeaOS should calculate or override portfolio priority.

## Corpus hydration

The current first-class `Ideas/` corpus contains heterogeneous historical notes, directories, and ZIP packs. File presence is not equivalent to semantic graph readiness.

Hydration therefore has two separate phases:

1. deterministic corpus inventory and source identity;
2. semantic IdeaGraphProjection generation through the IdeaOS source/expansion path.

Do not infer semantic idea identity from a filename alone, and do not push raw ZIP filenames into CEG as if they were normalized idea nodes. A projection must bind to the source digest and evidence used to derive it.

Current-idea queries need not persist the current draft projection before CEG can compare it with already hydrated portfolio ideas. A host adapter may present the projection as the query entity while CEG's existing Idea nodes remain candidates. Persistence/sync of accepted projections is a separate owner-native CEG operation and is not hidden inside the read-only IdeaOS context operation.

## Invariants

1. **Portfolio Context**: when other first-class ideas exist, material expansion should obtain relevant portfolio context from the authoritative Idea Graph or record its absence as an Unknown.
2. **Graph Authority**: CEG exclusively owns cross-idea graph computation, graph-derived leverage, centrality, matching, and portfolio ranking.
3. **Evidence Boundary**: CEG-derived context is evidence consumed by IdeaOS, not canonical IdeaOS truth.
4. **Decision Separation**: portfolio ranking never grants or revokes IdeaOS lifecycle authorization.
5. **No Shadow Graph**: IdeaOS contains no Neo4j access, local graph traversal engine, ranking engine, or duplicate learned-weight system.
6. **No Hidden Write**: `idea_graph_context` is read-only. A provider must not smuggle CEG sync/persistence into that operation.
7. **Replayable Evidence**: a context packet identifies the CEG graph revision, domain version/spec digest, engine version, and request digest used to produce it.
8. **Epistemic Discipline**: derived relationships preserve `VERIFIED`, `SUPPORTED_INFERENCE`, `HYPOTHESIS`, or `UNKNOWN`; confidence never upgrades evidence state by rhetoric.
