# Harvest v2.1 Validation Report

Status: **PASS**

## New consumer example

- Consumer domains added: 1
- Target: `cryptoxdog/IB-Odoo_19` default branch `Staging`
- Historical donor preserved verbatim: yes
- Live model rewrite: `sm.transaction` / `x_*` -> `plasticos.transaction` / current canonical fields
- First play: `transaction-profitability-review`
- Baseline autonomy: `OBSERVE_ONLY`
- Source writes in first pilot: forbidden

## Structural checks

- Parsed YAML artifacts (excluding untouched historical donor): 48
- YAML parse errors: 0
- New playbook static errors: 0
- Financial truth remains Odoo-owned: yes
- EIE owns enrichment/inference: yes
- CEG owns ranking/feedback: yes
- Gate-only constellation transport: yes
- Direct Neo4j/peer URL dependency in consumer example: no

## Errors

YAML: []

Playbooks: []
