#!/usr/bin/env python3
from __future__ import annotations
import json, sys
from pathlib import Path
CHECKOUT=Path(__file__).resolve().parents[3]; SRC=CHECKOUT/'src'
def fail(msg): print('FAIL:',msg); raise SystemExit(1)
def main():
    if len(sys.argv)!=2: fail('usage: validate_decision_input.py <node-input.json>')
    doc=json.loads(Path(sys.argv[1]).read_text())
    if doc.get('schema')!='ideaos.decision-node-input/v4': fail('bad schema')
    if str(SRC) not in sys.path: sys.path.insert(0,str(SRC))
    try:
        from ideaos.errors import IdeaOSError
        from ideaos.lifecycle import build_decision_node_input
    except ImportError as exc: fail(f'cannot import IdeaOS runtime: {exc}')
    try:
        rebuilt=build_decision_node_input(doc.get('expansion_packet',{}),doc.get('expansion_gate_receipt',{}),doc.get('decision_context',{}))
    except IdeaOSError as exc: fail(str(exc))
    if rebuilt!=doc: fail('node input differs from runtime-issued decision_handoff output')
    print('PASS')
if __name__=='__main__': main()
