# IdeaOS 11.4 — Lifecycle Complete

IdeaOS now has an explicit, fail-closed idea lifecycle:

```text
create -> expand -> decide -> execute
```

The shorthand expands mechanically to:

```text
CREATE
  -> modules/idea-expander
  -> ExpandedIdeaDossierPacket
  -> IdeaOS expansion_gate
  -> ExpansionGateReceipt
  -> IdeaOS decision_handoff
  -> IdeaExpanderDecisionNodeInput v3
  -> modules/idea-expander-decision-node
  -> IdeaDecisionPacket
  -> promotion / execution packet
  -> skills/l9-idea-execute
```

`Ideas/` at the repository root is the first-class idea corpus. Ingest from
there. The execute and foundry packs live in `skills/l9-idea-execute` and
`skills/l9-idea-foundry`.

## What 11.4 closes

11.3 added the expander and deterministic expansion gate. 11.4 closes the remaining trust seam:

- `modules/idea-expander/` is a first-class IdeaOS module.
- the lifecycle contract explicitly routes idea development through it before decision.
- the decision node no longer trusts `decision_node_handoff.status: READY` by itself.
- it requires the runtime-issued `ExpansionGateReceipt`.
- the receipt's `input_digest` must equal the semantic digest of the exact dossier consumed.
- a dossier changed after validation is rejected.
- direct decision entry is permitted only with the exact validated dossier + matching READY receipt.

## Authority boundary

The expander discovers and converges. It does not decide.
The decision node adjudicates. It does not retroactively rewrite the expansion history.
Execution begins only from a valid downstream decision and promotion state.

See `pipeline/IDEA_LIFECYCLE.yaml` for the machine-readable topology.

## Repository boundary

IdeaOS lives **outside** Constellation: it decides *whether* an idea should be
built, and hands an authorized decision downstream. It is not a Constellation
node and not a shared dependency, so it is not born from the sibling templates
that own those shapes — [L9-Node-Template](https://github.com/Quantum-L9/L9-Node-Template)
for nodes, [Constellation.PackageTemplate](https://github.com/Quantum-L9/Constellation.PackageTemplate)
for deps.

An authorized decision leaves via `IdeaExecutionPacket` to
`skills/l9-idea-execute`. A new unowned product repository is born through
`skills/l9-idea-foundry`. Website-Bot and Program Execution stay downstream
owners; this repository does not implement them.
