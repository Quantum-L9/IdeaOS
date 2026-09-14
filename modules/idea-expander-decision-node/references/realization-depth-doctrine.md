# Realization Depth Doctrine

## Purpose

Separate the decision to proceed with an idea from the decision about how far to build it before the next value-harvest or reassessment point.

IdeaOS must not assume that every authorizing decision should culminate in a fully scaled operating company. Some ideas create their best risk-adjusted value as a transferable blueprint. Others require a proof-of-concept to unlock strategic value. Others should be built and operated through scale.

The correct question is therefore two-dimensional:

1. **Should the idea proceed?** `GO`, `CONDITIONAL_GO`, `HOLD`, or `NO_GO`.
2. **What realization depth is economically and strategically justified now?** `NO_REALIZATION`, `BLUEPRINT_ONLY`, `BUILD_TO_PROVE`, or `BUILD_TO_SCALE`.

These decisions are related but not interchangeable.

## Core invariant

> Authorizing an idea does not authorize unlimited realization depth.

The decision node must choose the shallowest realization depth that preserves the idea's material upside, proves the next value-critical uncertainty, and protects bargaining power.

Do not build organizational, operational, manufacturing, sales, distribution, or support surface merely because the idea could eventually need it. Build that surface only when it is required to prove the thesis, capture materially more value, preserve strategic optionality, or because no credible downstream owner can supply it better.

## Realization modes

### `NO_REALIZATION`

Use with `HOLD` or `NO_GO`. No product realization is authorized. Evidence acquisition, research, or repair work may still occur when separately authorized.

### `BLUEPRINT_ONLY`

Stop at a transfer-ready design package when implementation proof is not required to create sufficient value or when the buyer/partner is structurally better positioned to implement.

A blueprint may include:

- locked product or system invariants
- architecture
- industrial or technical design requirements
- integration contracts
- data/security/privacy model
- BOM or component requirements
- manufacturing/RFQ package where relevant
- validation plan
- IP/patentability work where relevant
- buyer integration map
- evidence and Unknown register

`BLUEPRINT_ONLY` is not permission to ship vapor. The blueprint must be detailed enough that a qualified downstream builder can estimate, validate, and implement it without reconstructing the idea from prose.

### `BUILD_TO_PROVE`

Build only through a named proof state, then stop and re-adjudicate before scale.

Use when a bounded prototype, pilot, integration, or technical demonstration materially increases strategic value or removes the dominant discount applied by a buyer, licensee, partner, or future operating company.

The proof state must be explicit and measurable. Examples:

- working prototype demonstrates the core invariant
- pilot proves buyer demand
- integration proves compatibility with an incumbent platform
- hardware demonstrates unattended setup and target reliability
- regulated workflow clears a named safety/compliance gate

`BUILD_TO_PROVE` must include a reassessment trigger. Reaching the proof state is not implicit authorization to continue scaling.

### `BUILD_TO_SCALE`

Authorize the idea to be realized toward a durable operating business or scaled owned capability, subject to the normal gates and conditions.

Use when owning the downstream operating surface is itself strategically valuable, when no superior downstream owner exists, when proof without scale would leave most value uncaptured, or when control of distribution/operations is part of the moat.

`BUILD_TO_SCALE` is an affirmative choice. It must not be the default produced merely because an idea received `GO`.

## Strategic value logic

### Potential scalability can matter even when IdeaOS does not recommend self-scaling

A concept can have high strategic value because a buyer or partner can scale it through an installed customer base, manufacturing system, distribution network, data plane, fulfillment stack, regulatory position, or existing workflow.

Therefore evaluate:

- reachable scale in the hands of a credible downstream owner
- time-to-scale advantage for that owner
- incremental revenue or cost displacement the capability unlocks
- capability-gap closure
- integration advantage
- competitive-denial value
- switching/retention effects
- reuse across the buyer's installed base

Do not confuse **seller revenue today** with **strategic value to a scaled acquirer**.

### Strategic multiple is a consequence of scalable leverage, not a reason to invent value

The larger the credible downstream deployment surface, the more valuable a proven capability may be to an owner who already possesses the rest of the stack. But projected scale, strategic premium, acquisition interest, or buyer willingness remain hypotheses until evidenced.

Never turn a theoretical buyer into a valuation fact.

## Existing-owner test

Before recommending that the originating team build a new downstream capability, ask:

1. Does a credible company/platform already own the downstream workflow?
2. Is the idea primarily a missing capability layer inside that workflow?
3. Could that owner deploy the capability materially faster or more broadly than the originator?
4. Would building the surrounding business duplicate sales, fulfillment, manufacturing, distribution, support, or compliance infrastructure that already exists elsewhere?
5. Is owning that duplicated surface necessary to prove the idea or preserve negotiating leverage?

When answers 1-4 are yes and 5 is no, bias toward `BLUEPRINT_ONLY` or `BUILD_TO_PROVE`, not reflexive vertical integration.

## Effort-adjusted value test

Compare each viable realization mode on:

- expected value created
- time to evidence
- capital required
- organizational surface area created
- execution risk
- reversibility
- strategic optionality
- dependence on new people or field operations
- proof discount remaining at the stop point
- likely downstream scaling leverage

The highest absolute enterprise value is not automatically the best next action. A smaller exit with dramatically less work, capital, and elapsed time can dominate on expected return on effort and capital.

Use bounded scenarios rather than fake precision.

## Proof discount

Ask what discount a sophisticated counterparty would apply at each stop point:

`idea -> blueprint -> prototype -> live proof -> repeatable proof -> scale`

Build deeper only when the expected reduction in proof discount or increase in bargaining power justifies the additional cost, time, and risk.

This prevents both failure modes:

- **overbuild**: constructing a company when a proof package would have captured most of the available value
- **underbuild**: attempting to sell a concept so early that uncertainty destroys bargaining power

## Reassessment law

Every realization strategy other than `BUILD_TO_SCALE` should define the next reassessment point.

For `BUILD_TO_PROVE`, the reassessment trigger is mandatory. When the target proof state is reached, IdeaOS must re-evaluate whether to:

- sell
- license
- partner
- continue proving
- build to scale
- stop

The prior authorization does not silently roll forward.

## Red-team questions

Attack the realization strategy itself:

- Are we building a downstream business that a strategic owner already possesses?
- Are we mistaking sunk work for required work?
- Would one bounded proof remove most of the buyer's uncertainty?
- Are we selling too early and accepting an avoidable proof discount?
- Is the strategic buyer thesis real or imagined?
- Does the proposed buyer have a distribution/manufacturing/integration advantage that actually matters?
- Would staying independent create materially more value after accounting for capital, time, staffing, and operating complexity?
- Is scale itself part of the moat, or only the downstream monetization path?

## Board rule

Each board member must state two independent judgments:

1. decision vote: `GO`, `CONDITIONAL_GO`, `HOLD`, or `NO_GO`
2. preferred realization mode: `NO_REALIZATION`, `BLUEPRINT_ONLY`, `BUILD_TO_PROVE`, or `BUILD_TO_SCALE`

A member may rationally vote `GO` while recommending `BUILD_TO_PROVE`.

The chair must not interpret `GO` as a vote for full-scale ownership.

## Example pattern

A self-service physical capability may fill the only missing layer in an incumbent digital platform. If the incumbent already owns customer relationships, fulfillment, billing, support, and distribution, the originator may rationally:

1. build the minimum prototype needed to prove the missing physical capability;
2. produce a manufacturable/integratable blueprint;
3. demonstrate the capability through a bounded live proof;
4. stop before constructing nationwide field operations;
5. approach strategic partners or buyers who can scale through their existing stack.

The important invariant is not "sell early." It is:

> **Do not confuse maximum build depth with maximum value capture.**
