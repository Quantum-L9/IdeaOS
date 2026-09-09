#!/usr/bin/env python3
"""Validate IdeaOS 12 decision output and, when supplied, its cross-artifact binding."""
from __future__ import annotations
import json, sys
from pathlib import Path
CHECKOUT=Path(__file__).resolve().parents[3]; SRC=CHECKOUT/'src'
def fail(msg): print('FAIL:',msg); raise SystemExit(1)
def main():
    if len(sys.argv) not in (2,3): fail('usage: validate_decision_package.py <decision-output.json> [decision-node-input.json]')
    if str(SRC) not in sys.path: sys.path.insert(0,str(SRC))
    from ideaos.contracts import validate
    from ideaos.decision import decision_output_blockers
    output=json.loads(Path(sys.argv[1]).read_text()); validate(output,'decision_node_output.schema.json')
    if len(sys.argv)==3:
        node_input=json.loads(Path(sys.argv[2]).read_text()); blockers=decision_output_blockers(node_input,output)
        if blockers: fail(', '.join(blockers))
    else:
        # Shape alone cannot prove cross-artifact invariant coverage.
        if output['decision'] in {'GO','CONDITIONAL_GO'} and not output['invariant_basis']:
            fail('authorizing decision requires invariant_basis; supply node input for full closure')
    print('PASS')
if __name__=='__main__': main()
