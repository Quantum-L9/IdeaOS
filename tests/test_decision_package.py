import copy, json, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
VALIDATOR=ROOT/'modules/idea-expander-decision-node/scripts/validate_decision_package.py'
VALID=ROOT/'modules/idea-expander-decision-node/tests/decision-package.valid.json'
def run(package,tmp_path):
 p=tmp_path/'decision.json'; p.write_text(json.dumps(package)); return subprocess.run([sys.executable,str(VALIDATOR),str(p)],capture_output=True,text=True,cwd=ROOT)
def package(): return json.loads(VALID.read_text())
def test_valid_shape_passes(tmp_path): assert run(package(),tmp_path).returncode==0
def test_unknown_decision_rejected(tmp_path):
 p=package(); p['decision']='BANANA'; assert run(p,tmp_path).returncode==1
def test_condition_requires_id(tmp_path):
 p=package(); del p['conditions'][0]['id']; assert run(p,tmp_path).returncode==1
def test_authorizing_output_requires_invariant_basis(tmp_path):
 p=package(); p['invariant_basis']=[]; r=run(p,tmp_path); assert r.returncode==1 and 'invariant_basis' in r.stdout
def test_output_must_bind_input_digest(tmp_path):
 p=package(); del p['decision_node_input_digest']; assert run(p,tmp_path).returncode==1
