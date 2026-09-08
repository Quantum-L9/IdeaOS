---
name: idea-expander
description: Expand and harden a raw or developed idea into an IdeaOS-native deep dossier before decision-node evaluation. Use when an idea needs wide/deep opportunity expansion, Dream-Invariant-Wedge-Proof refinement, persona/archetype effects, substrate leverage, compounding loops, portfolio context, candidate convergence, explicit Unknowns, and a validated handoff to the idea-expander-decision-node. Do not use for go/no-go adjudication, portfolio ranking, graph computation, implementation planning, repository creation, or execution routing.
---

# Idea Expander

Turn an idea into a stronger, focused, evidence-aware dossier without replacing it with an unrelated platform fantasy.

## Authority

1. Explicit current user intent and locked constraints.
2. Source pack authority/supersession rules.
3. Current IdeaOS doctrine for Dream/Invariant/Wedge/Proof, Wide/Deep/Return-to-Center, persona/archetype evaluation, substrate leverage, evidence/Unknown handling, and deep-dossier structure.
4. CEG-derived Idea Graph context when available. It is evidence, never IdeaOS source authority.
5. This module's expansion and handoff contracts.
6. `Unknown` rather than invention.

Read `references/composition.md` before expanding. Read `references/output-contract.md` before emitting the final dossier.

## Workflow

1. **Bind the source.** Inventory the supplied idea/pack, separate locked facts from proposals, hypotheses, Unknowns, deferred/rejected material, and preserve explicit supersession.
2. **Extract the center.** Resolve Dream, Invariant, Wedge, Proof, customer/beneficiary, economic thesis, constraints, and anti-goals. Do not improve yet.
3. **Project graph-safe source truth.** When portfolio context is material, form an `IdeaGraphProjection` from source-grounded capabilities, substrate, proof/data assets, markets, customer types, and explicit dependencies. Do not add cross-idea rank, centrality, or inferred relationships.
4. **Obtain portfolio context.** When multiple first-class ideas exist and an Idea Graph provider is available, use the IdeaOS `idea_graph_context` operation. Ask CEG for incoming leverage, outgoing leverage, conflicts, and ranking context. Treat the returned `IdeaGraphContextPacket` as external evidence. If material context cannot be obtained, record that as an Unknown rather than inventing intersections.
5. **Expand wide.** Explore adjacent customers, use cases, partners, channels, geographies, business models, wedges, proof environments, commercialization paths, and CEG-evidenced portfolio adjacencies that could materially improve the idea.
6. **Expand deep.** Explore hidden capability, proprietary data/evidence, reusable substrate, learning loops, network effects, standards, ecosystem leverage, defensibility, switching cost, option value, downstream strategic value, and evidence-backed cross-idea leverage.
7. **Apply independent lenses.** Use only personas/archetypes that can change the decision. Preserve at least one skeptic/opposition lens for material ideas. Record the concrete modification caused by each lens.
8. **Find compounding loops.** Identify loops where usage or proof improves data, learning, distribution, economics, trust, switching cost, strategic option value, or evidence-backed leverage across other ideas.
9. **Return to center.** Give every candidate exactly one disposition: `integrate_now`, `sequence_later`, `preserve_option`, or `discard`. The revised center must be more powerful but still focused and executable. CEG ranking may inform sequencing; it never becomes GO/NO_GO authority.
10. **Harden the pack.** Surface contradictions, hidden dependencies, proof gaps, capture risks, overreach, ownership ambiguity, material Unknowns, and portfolio-context freshness limits. Do not silently convert them into confidence.
11. **Emit the dossier.** Produce the adaptive deep-dossier outputs in `references/output-contract.md` and a machine-readable `expansion_packet.json` matching `references/expansion-packet.schema.json`.
12. **Validate.** Run `python scripts/validate_expansion_package.py <expansion_packet.json>`. Fix deterministic failures before handoff.
13. **Gate.** Pass the exact `expansion_packet.json` through the IdeaOS `expansion_gate`; retain the resulting `ExpansionGateReceipt`.
14. **Bind handoff.** Use the IdeaOS `decision_handoff` operation to bind the exact packet + matching READY gate receipt + decision context. When material portfolio context was used, embed the exact validated `IdeaGraphContextPacket` in decision context.
15. **Handoff.** Pass only that validated input to `idea-expander-decision-node`. Do not make the final GO/HOLD/NO_GO decision here.

## Portfolio boundary

IdeaOS does not calculate cross-idea intersections, leverage, centrality, matching, or portfolio ranking. `Quantum-L9/Cognitive.Engine.Graphs` owns those computations through its `idea-portfolio` domain.

The expander may author source-grounded `IdeaGraphProjection` assertions. It may consume CEG-derived `IdeaGraphContextPacket` evidence. It must not:

- query Neo4j directly;
- implement local graph traversal or ranking;
- infer portfolio scores itself;
- rewrite CEG-derived relations into canonical IdeaOS truth;
- treat a high portfolio rank as execution authorization;
- hide graph persistence inside the read-only context query.

## Expansion rules

- Expansion is opportunity discovery, not source-plan auditing.
- Preserve the original invariant even when the revised business surface grows.
- Prefer a stronger wedge over a bigger vision.
- Separate direct commercial value from substrate/platform value.
- Treat a powerful substrate as leverage, not permission to avoid proving demand.
- Distinguish `VERIFIED`, `SUPPORTED_INFERENCE`, `HYPOTHESIS`, and `UNKNOWN` evidence states.
- Do not force every attractive branch into the revised center.
- Preserve options explicitly when they are valuable but premature.
- Reject branches that require changing the identity of the idea.
- When the idea already contains extensive expansion work, consolidate and sharpen it rather than adding decorative branches.
- When portfolio context changes the wedge, sequencing, substrate decision, or proof path, record the exact CEG evidence that caused the modification.

## Failure conditions

Fail the handoff when:

- Dream/Invariant/Wedge/Proof is missing or contradictory;
- candidate dispositions are absent;
- a material Unknown is presented as fact;
- wide/deep expansion merely mirrors the source;
- the revised center absorbs every attractive branch;
- IdeaOS invents portfolio rank/intersections instead of using CEG evidence;
- material CEG-derived context is represented as canonical source truth;
- an execution plan is emitted instead of an idea dossier;
- final investment/business GO/NO_GO judgment is made here.

## Resources

- `references/composition.md` - IdeaOS ownership and upstream/downstream seam.
- `references/expansion-protocol.md` - wide/deep lenses, compounding loops, portfolio context, and convergence rules.
- `references/output-contract.md` - required dossier and handoff outputs.
- `references/expansion-packet.schema.json` - deterministic machine contract.
- `references/integration-patch.md` - exact IdeaOS module placement and wiring.
- `scripts/validate_expansion_package.py` - package validator.
- `../../architecture/07_IDEA_GRAPH_PORTFOLIO_CONTEXT.md` - IdeaOS/CEG authority boundary.
