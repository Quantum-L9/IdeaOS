# Validation — IdeaOS 12

Run from repository root after applying the overlay:

```bash
python scripts/validate_ideaos_120_pack.py
python -m pytest -q
python modules/idea-expander/scripts/validate_expansion_package.py tests/expansion_packet.ready.json
python modules/idea-expander-decision-node/scripts/validate_decision_input.py modules/idea-expander-decision-node/tests/node-input.ready.json
python modules/idea-expander-decision-node/scripts/validate_decision_package.py modules/idea-expander-decision-node/tests/decision-package.valid.json
```

The legacy `scripts/validate_ideaos_114_pack.py` remains as a compatibility front door and delegates to the 12.0 validator.

## Negative proof
These must fail:

```bash
python modules/idea-expander-decision-node/scripts/validate_decision_input.py modules/idea-expander-decision-node/tests/node-input.tampered.json
python modules/idea-expander-decision-node/scripts/validate_decision_input.py modules/idea-expander-decision-node/tests/node-input.forged-receipt.json
```

Automated tests additionally prove:
- required harvest omission blocks;
- LOCKED invariant conflict/silent supersession blocks;
- authorizing decisions cover all LOCKED invariants;
- changed dependencies stale descendants but preserve unrelated siblings;
- stale or UNKNOWN executor admission cannot start execution;
- improvement claims without runtime delta cannot become supported improvement claims;
- recursive loops with MISSING or UNKNOWN controls are not READY.

## Tooling honesty
The PR pack creator ran Python schema checks and pytest in a reconstructed runtime surface. `ruff` and `mypy` were not available in that environment. The target checkout MUST run its normal pre-commit/CI/type/lint gates before merge.
