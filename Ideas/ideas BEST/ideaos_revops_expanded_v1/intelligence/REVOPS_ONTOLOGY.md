# RevOps Ontology

## Core entities

- **Account**: company/customer/prospect commercial entity
- **Contact**: human stakeholder
- **Opportunity**: active or historical commercial opportunity
- **Rep**: seller/account owner/RevOps-assigned operator
- **Play**: executable RevOps policy/workflow
- **Signal**: observed event or state change
- **Outcome**: measured result of an action or commercial process
- **Stage**: pipeline/lifecycle taxonomy

## Important inferred attributes

### Account
- ICP/fit score
- lifecycle state
- intent strength
- expansion potential
- renewal risk
- strategic value
- account relationship density
- data confidence

### Contact
- decision role
- champion strength
- economic-buyer likelihood/confirmation
- technical influence
- procurement/legal influence
- engagement strength
- relationship strength

### Opportunity
- fit
- intent
- engagement
- readiness
- deal momentum
- stakeholder coverage
- competition pressure
- risk
- next-action quality
- timeline confidence
- budget confidence
- forecast confidence

### Rep
- territory eligibility
- capacity utilization
- skill/domain fit
- historical outcome rate
- existing account relationship
- SLA performance

## Ontology law

A property belongs in the ontology only when it is needed by at least one of:

- a deterministic gate;
- a scoring dimension;
- a traversal/relationship query;
- an outcome/feedback loop;
- an explanation or recommended action;
- a causal/counterfactual analysis;
- an entity-resolution decision.

Everything else remains context, not graph schema.
