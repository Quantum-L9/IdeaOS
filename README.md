# IdeaOS 12.0 — Assured Execution

IdeaOS preserves the fail-closed lifecycle introduced in 11.4 and hardens the final promotion boundary:

```text
create -> expand -> expansion_gate -> decision_handoff -> decide -> execution_assurance -> execute
```

The public shorthand is:

```text
create -> expand -> decide -> assure -> execute
```

`Ideas/` remains the first-class idea corpus. The expander discovers and converges; it does not decide. `modules/idea-expander-decision-node` remains the sole decision authority. IdeaOS runtime may narrow or block an authorizing decision, but it cannot widen or rewrite one.

## What 12.0 adds

11.4 closed the expansion-to-decision trust seam with a digest-bound `ExpansionGateReceipt`. 12.0 applies the same fail-closed discipline to decision-to-execution promotion.

An otherwise authorizing `GO` or satisfied `CONDITIONAL_GO` must now carry `execution_assurance` before `IdeaExecutionPacket.status` can become `execution_authorized`. Assurance covers architectural integrity, epistemic integrity, and protected actions. Material `UNKNOWN`, `DISPUTED`, or `VIOLATED` states block execution. A protected action marked `SATISFIED` must carry an approval reference scoped by action, target, and scope.

The architectural assurance vocabulary is harvested, portable intelligence. It is not a new decision authority. Donor semantics are evidence, never authority.

## Preserved 11.4 invariants

- `modules/idea-expander/` remains the expansion owner.
- the decision node still requires the runtime-issued `ExpansionGateReceipt`.
- the receipt digest must match the exact dossier consumed.
- a dossier changed after validation is rejected.
- direct decision entry still requires the exact validated dossier and matching READY receipt.
- execution remains downstream of a valid `IdeaDecisionPacket`.

## Repository boundary

IdeaOS lives **outside** Constellation: it decides *whether* an idea should be
built, and hands an authorized decision downstream. It is not a Constellation
node and not a shared dependency, so it is not born from the sibling templates
that own those shapes — [L9-Node-Template](https://github.com/Quantum-L9/L9-Node-Template)
for nodes, [Constellation.PackageTemplate](https://github.com/Quantum-L9/Constellation.PackageTemplate)
for deps.

The executable exception is the exact immutable `constellation-node-sdk`
(Gate_SDK) pin in `.l9/sdk-compatibility.yaml` with
`usage: outbound-client-only`. IdeaOS may call Gate as an outbound client for
provider-backed external reads. It still must not register worker handlers or
expose a Gate worker ingress.

IdeaOS decides whether an idea may advance and emits an authorized `IdeaExecutionPacket`. Execution topology remains owned downstream by `skills/l9-idea-execute`; new unowned product repositories are born through `skills/l9-idea-foundry`. Website-Bot and Program Execution remain downstream owners.

See `pipeline/IDEA_LIFECYCLE.yaml` for the machine-readable topology and `src/ideaos/resources/schemas/execution_assurance.schema.json` for the new promotion contract.
