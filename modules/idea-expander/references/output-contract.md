# Output Contract

## Human dossier

Always include:

1. Executive summary
2. Source inventory / authority when sources exist
3. Original center: Dream / Invariant / Wedge / Proof
4. Portfolio context when material, including CEG evidence that changed the idea or sequencing
5. Wide discoveries
6. Deep discoveries
7. Compounding loops
8. Persona/archetype decision effects
9. Substrate assessment when material
10. Candidate disposition table
11. Revised center
12. Evidence / contradictions / Unknowns
13. Required pack modifications
14. Downstream decision-node handoff
15. Validation / manifest

## Machine output

Emit `expansion_packet.json` with:

- `idea_id`
- `source_refs`
- `original_center`
- `wide_discoveries`
- `deep_discoveries`
- `compounding_loops`
- `persona_effects`
- `substrate_assessment`
- `candidate_dispositions`
- `revised_center`
- `evidence_register`
- `unknowns`
- `modifications`
- `decision_node_handoff`

When portfolio context is material, also retain the separately validated adjunct artifacts:

- `IdeaGraphProjection` (`ideaos.idea-graph-projection/v1`), authored from IdeaOS source truth;
- `IdeaGraphContextPacket` (`ideaos.idea-graph-context-packet/v1`), supplied by the CEG-owned provider boundary.

Do not copy CEG rank, centrality, learned weights, or inferred graph edges into the IdeaGraphProjection. The exact context packet may be embedded in `DecisionContext`, which binds it into `IdeaExpanderDecisionNodeInput`.

## Handoff rule

The decision node receives the **revised center plus the full evidence/Unknown surface**, not only the attractive discoveries. When CEG portfolio evidence materially affected expansion, hand off the exact validated context packet rather than a prose reconstruction of it.

The expander must not emit `GO`, `CONDITIONAL_GO`, `HOLD`, or `NO_GO` as its own final decision. CEG portfolio ranking likewise does not authorize execution.
