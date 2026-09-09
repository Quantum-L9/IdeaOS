#!/usr/bin/env python3
"""Validate a final IdeaOS 12 expansion package with the runtime's real gate law."""
from __future__ import annotations
import json, sys
from pathlib import Path
CHECKOUT=Path(__file__).resolve().parents[3]; SRC=CHECKOUT/'src'
def fail(msg): print('FAIL:',msg); raise SystemExit(1)
def main():
    if len(sys.argv)!=2: fail('usage: validate_expansion_package.py <expansion_packet.json>')
    if str(SRC) not in sys.path: sys.path.insert(0,str(SRC))
    try:
        from ideaos.contracts import validate
        from ideaos.expansion import gate_expansion
        from ideaos.errors import IdeaOSError
    except ImportError as exc: fail(f'cannot import IdeaOS runtime: {exc}')
    doc=json.loads(Path(sys.argv[1]).read_text())
    try: validate(doc,'expansion_packet.schema.json')
    except IdeaOSError as exc: fail(str(exc))
    receipt=gate_expansion(doc)
    if receipt['status']!='READY': fail('expansion gate blockers: '+', '.join(receipt['blockers']))
    print('PASS')
if __name__=='__main__': main()
