#!/usr/bin/env python3
from __future__ import annotations
import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; errors=[]
required=[
 'modules/idea-expander/SKILL.md','modules/idea-expander/references/invariant-harvest.md',
 'modules/idea-expander-decision-node/SKILL.md','pipeline/IDEA_LIFECYCLE.yaml',
 'architecture/07_PROOF_CARRYING_IDEA_COMPILER.md','src/ideaos/invariants.py','src/ideaos/provenance.py',
 'src/ideaos/decision.py','src/ideaos/execution.py','src/ideaos/feedback.py','src/ideaos/runtime.py',
 'src/ideaos/resources/schemas/idea_invariant_set.schema.json','src/ideaos/resources/schemas/transformation_run.schema.json',
 'src/ideaos/resources/schemas/execution_admission_receipt.schema.json','tests/test_decision_binding_v12.py',
 'tests/test_revalidation_v12.py','tests/test_execution_admission_v12.py','tests/test_feedback_v12.py']
for rel in required:
 if not (ROOT/rel).exists(): errors.append(f'missing {rel}')
if (ROOT/'VERSION').read_text().strip()!='12.0.0': errors.append('VERSION is not 12.0.0')
# Runtime/module schema twins must be byte-identical.
for a,b in [
 ('src/ideaos/resources/schemas/expansion_packet.schema.json','modules/idea-expander/references/expansion-packet.schema.json'),
 ('src/ideaos/resources/schemas/decision_node_input.schema.json','modules/idea-expander-decision-node/schemas/node-input.schema.json'),
 ('src/ideaos/resources/schemas/decision_node_output.schema.json','modules/idea-expander-decision-node/schemas/decision-output.schema.json')]:
 if (ROOT/a).read_bytes()!=(ROOT/b).read_bytes(): errors.append(f'schema drift: {a} != {b}')
# Current architecture laws must be represented in executable code.
checks={
 'src/ideaos/invariants.py':['HARVEST_REQUIRED_NOT_RUN','LOCKED_INVARIANT_CONTRADICTION','UNAUTHORIZED_INVARIANT_SUPERSESSION'],
 'src/ideaos/provenance.py':['changed dependencies invalidate affected descendants'],
 'src/ideaos/decision.py':['AUTHORIZING_DECISION_LACKS_LOCKED_INVARIANT_COVERAGE'],
 'src/ideaos/engine.py':['execution_admission_required'],
 'src/ideaos/feedback.py':['BLOCKED_MISSING_RUNTIME_DELTA','canonical_write_authority'],
 'src/ideaos/lifecycle.py':['gate_expansion(expansion_packet)','invariant_set_digest'],
}
for rel,tokens in checks.items():
 text=(ROOT/rel).read_text()
 for tok in tokens:
  if tok not in text: errors.append(f'{rel} missing required law token {tok}')
# All JSON schemas must parse and validate as Draft 2020-12.
try:
 from jsonschema import Draft202012Validator
 for p in (ROOT/'src/ideaos/resources/schemas').glob('*.json'):
  Draft202012Validator.check_schema(json.loads(p.read_text()))
except Exception as exc: errors.append(f'schema validation failure: {exc}')
if errors:
 print('FAIL'); [print('-',e) for e in errors]; raise SystemExit(1)
print('PASS')
print('IdeaOS 12 proof-carrying invariant lifecycle surfaces are structurally present')
