from pathlib import Path
import json, yaml, sys
ROOT = Path(__file__).resolve().parents[1]
errs=[]
required=[
"README.md","00_core/CANONICAL_LOCK.yaml","04_phase2_build/BUILD_ASK.md",
"05_deal_structure/FOUNDING_BUILD_PARTNER_STRUCTURE.md","06_ip_and_corporate/IP_BOUNDARY.md",
"08_salesforce_endgame/SALESFORCE_1B_THESIS.md","09_downstream_skill/SKILL_PRODUCT_SPEC.md",
"11_machine/DEAL_TERMS.json"
]
for rel in required:
    if not (ROOT/rel).exists(): errs.append("missing "+rel)
for p in ROOT.rglob("*.json"):
    try: json.loads(p.read_text())
    except Exception as e: errs.append(f"bad json {p}: {e}")
for p in list(ROOT.rglob("*.yaml"))+list(ROOT.rglob("*.yml")):
    try: yaml.safe_load(p.read_text())
    except Exception as e: errs.append(f"bad yaml {p}: {e}")
d=json.loads((ROOT/"11_machine/DEAL_TERMS.json").read_text())
if d["build"]["planned_total_usd"]!=3600000: errs.append("wrong build total")
if d["revenueco"]["igor_target"]!=0.5 or d["revenueco"]["grant_target"]!=0.5: errs.append("not 50/50")
if d["operating_company_performance_economics"]["commission"]: errs.append("commission must be false")
if d["qap"]["factory_ip_transferred"]: errs.append("factory transfer must be false")
seed=(ROOT/"02_grant_campaign/FIRST_CONTACT_SEED.md").read_text()
for x in ["$300K/month","$3.6M","50/50 RevenueCo","Salesforce $1B"]:
    if x in seed: errs.append("seed disclosure leak: "+x)
if errs:
    print("FAIL")
    print("\n".join("- "+e for e in errs))
    raise SystemExit(1)
print("PASS")
print("structure, syntax, deal invariants and seed-disclosure guard valid")
