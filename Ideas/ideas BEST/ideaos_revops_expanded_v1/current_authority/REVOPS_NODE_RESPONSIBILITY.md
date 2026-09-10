# `l9-revops` Responsibility Boundary

## Owns

- play selection and execution state
- trigger normalization and event semantics
- domain policy composition
- action eligibility
- suppression and quiet periods
- approval orchestration
- autonomy level evaluation
- side-effect action plans
- idempotent replay semantics at the business action level
- decision trace assembly
- outcome capture and feedback submission
- operator run/replay/inspect surfaces

## Calls EIE for

- company/contact/account research
- enrichment
- data-quality analysis
- inferred RevOps traits and risks
- confidence/provenance
- missing/low-confidence field targeting
- schema discovery proposals

## Calls CEG for

- entity graph sync
- opportunity/account/rep ranking
- candidate gates
- score contribution/explanation
- relationship/community features
- entity resolution
- learned outcome weights
- causal/counterfactual analysis

## Does not own

- graph persistence
- generic scoring framework
- generic research/inference
- generic vector/embedding infrastructure
- peer service discovery/routing
- shared transport model
- source-of-record CRM/ERP semantics
