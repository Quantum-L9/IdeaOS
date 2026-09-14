# IB-Odoo_19 RevOps Consumer Domain Example

This directory is the first concrete consumer-domain example for `l9-revops`. It converts the historical `sm_revops` module concept into a current Constellation binding for the live `cryptoxdog/IB-Odoo_19` repository.

## Important rewrite

The historical donor describes `sm.transaction` with `x_*` fields. The live Staging branch uses `plasticos.transaction` and canonical fields such as `revenue_total`, `purchase_cost_total`, `freight_cost_total`, `gross_margin`, `commission_amount`, and `net_margin`. Commission logic is also richer than the donor: locked amount -> override fraction -> rule -> ICP default -> zero.

The consumer spec therefore treats the uploaded file as business-semantic lineage, not runtime authority.

## Files

- `spec.yaml` - node-consumable consumer-domain contract.
- `source_mapping.yaml` - verified Odoo-to-RevOps semantic mapping.
- `playbooks/transaction_profitability_review.yaml` - recommended first live test, observe-only.
- `playbooks/commission_payout_review.yaml` - second read-only test.
- `ACCEPTANCE.yaml` - deterministic pilot gates.
- `source/sm_revops_original.yaml` - untouched donor input.

## First test

Run `transaction-profitability-review` against at least ten open or recently closed `plasticos.transaction` records. The play reads Odoo truth, verifies margin parity, asks EIE only for decision-relevant missing context, sends the candidate set through CEG for ranking, and records an explanation/decision trace. No Odoo mutation is allowed in the baseline.

Once this passes, the same consumer-domain pattern can be copied for another company/CRM without changing EIE, CEG, or the orchestration chassis. That is the point of the example.
