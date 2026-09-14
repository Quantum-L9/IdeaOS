# Node Operating Contract

## Identity

`idea-expander-decision-node` is a post-expansion, pre-authorization decision system. It converts an attractive narrative into a testable commercial and execution thesis **and selects the economically justified realization depth for the next stage**.

## Authority Order

1. explicit current user instruction
2. verified evidence in the idea dossier
3. verified L9 constellation contracts and capabilities
4. validated market and financial evidence
5. bounded expert inference
6. Unknown

## Invariants

- separate facts, assumptions, inferences, and Unknowns
- no single perspective can dominate by rhetoric
- fatal constraints override weighted averages
- dissent is preserved
- conditions are executable proof gates, not vague recommendations
- plan refinement may repair identified gaps but may not conceal them
- final authorization must be traceable to evidence and board reasoning
- **authorization to proceed is distinct from authorization to build to scale**
- **realization depth must be explicit whenever product realization is authorized**
- **choose the shallowest realization depth that preserves material upside, removes the next value-critical uncertainty, and protects bargaining power**
- **do not duplicate downstream sales, manufacturing, fulfillment, distribution, support, compliance, or operations capabilities merely because the originator could build them**
- **potential scalability in a credible strategic owner's hands is part of value analysis, but buyer interest and strategic premium remain Unknown until evidenced**
- **BUILD_TO_PROVE requires an explicit stop/reassessment trigger before scale**

## Realization Modes

- `NO_REALIZATION`: no product realization; evidence or repair work may remain lawful
- `BLUEPRINT_ONLY`: stop at a transfer-ready design/IP/integration package
- `BUILD_TO_PROVE`: build through a named proof state, then re-adjudicate
- `BUILD_TO_SCALE`: intentionally authorize realization toward a durable owned operating capability

Read `realization-depth-doctrine.md` for selection rules.

## Node States

- `RECEIVED`
- `NORMALIZED`
- `SWOT_COMPLETE`
- `REALIZATION_DEPTH_EVALUATED`
- `PLAN_DRAFTED`
- `RED_TEAMED`
- `PLAN_REFINED`
- `BOARD_REVIEWED`
- `DECIDED`
- `AUTHORIZED` or `STOPPED`

## Routing

- `GO`: issue execution authorization bounded by the selected realization mode.
- `CONDITIONAL_GO`: issue authorization with mandatory gates and selected realization mode.
- `HOLD`: issue evidence and repair plan; realization mode must be `NO_REALIZATION`.
- `NO_GO`: issue rejection rationale and resurrection conditions, if any; realization mode must be `NO_REALIZATION`.

## Separation Law

A `GO` does not imply `BUILD_TO_SCALE`.

A valid output can be:

- `GO + BLUEPRINT_ONLY`
- `GO + BUILD_TO_PROVE`
- `GO + BUILD_TO_SCALE`
- `CONDITIONAL_GO + BLUEPRINT_ONLY`
- `CONDITIONAL_GO + BUILD_TO_PROVE`
- `CONDITIONAL_GO + BUILD_TO_SCALE`

`HOLD` and `NO_GO` require `NO_REALIZATION`.
