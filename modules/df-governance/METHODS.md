# Method registry and prediction checks

The [registry](registry/method-skeletons.json) is a data-only catalog. The [reader](engine/skeletons.mjs) verifies its exact bytes against SHA-256 `5c6e9b99441b095d6cdee638492d9bb1ef3df403eda08447cad7bc530dca972d`. A revision needs a versioned registry and a new pin. Existing plans retain their original identity.

Use Node 24 with the sibling modules. From this folder run `node --test test-skeletons.mjs`. The tests use synthetic declarations and in-memory guard records. They never call a solver or launch a worker.

```js
import {fixture, register, inspect} from './engine/skeletons.mjs'
const {plan, receipt} = fixture()
const registration = register(plan)
const check = inspect(plan, registration.plan_sha256, receipt)
// The synthetic observation lands exactly on the upper boundary.
```

## Reading a registration

`registry()` returns frozen metadata. `fixture()` supplies the exact plan and receipt shapes. `demo()` runs the synthetic inspection above. A structural error throws. A policy mismatch returns a hold. A valid `register(plan)` returns a canonical plan digest, a required check and inert guard descriptors. Save the digest independently before the actor starts.

The [public method definitions](../../methods/README.md) and [method key](../../docs/phase1-report.md) distinguish the following roles.

| Slot | Role and scope here |
|---|---|
| M1 | Evolutionary proposals require a separate exact evaluator. |
| M2 | Statement lookup only. Formal proof mode remains off. |
| M3 | Neural symbolic pattern reference, deferred. |
| M4 | Model proposals require independent filtering. No model calls occur. |
| M5 | Table-derived conjectures require a held-out check. |
| M6 | Self-modification is locked. Unknown aliases are refused. |
| M7 | Equality saturation is evaluator-side only, with exact checking and no proof integration. See the [M7 scope](../../methods/M7.md). |

The [component design](../../docs/nb-batch-design.md) separates EBBI allocation and safeguarded pruning, dual-evaluator disagreement, witness-first cost ordering, GE-DSL parameter transcription and evaluator-side equality saturation. EBBI uses the 0.025 tail setting and random injection after consecutive prunes. Witness ordering preserves the existing gate. Transcription grants no evolution capability. This registry records the distinctions without pruning anything. The predictor and actor must have different pins. A disagreement check requires a distinct evaluator peer and escalates a reported disagreement.

## Solver boundaries

Under [governance sections 2 and 6](../../docs/governance-v2-enacted.md), predictions are limited to a declared information set. Clarabel 0.11.1 is the direct SDP record solver. Bootstrap-shaped work is shadow-only at G0. SCS 3.3.2 is limited to non-PSD disagreement checks after the [public PSD control failure](../../artifacts/cd-sdp1-first-clarabel-pass.md). HiGHS is limited to LP or MILP, as in the [optimization inventory](../../artifacts/quick-sweep-opt.md). It may be the record solver for OPT or a cross-check on LP or MILP subproblems. Its version must be supplied alongside a revision digest. No historical HiGHS version is inferred. An SDP plan with no matching solver stays on hold. This interface does not issue certificates or scores.

## Descriptors and bands

The eight Tier-1 groupings and three Tier-2 guards are new local metadata for the [development canary](../df-variants/adapters/CANARY.md). They preserve the public family and meta-guard roles. No prior template bytes, solver libraries or generated code are included. FAM uses tier 1. MC uses tier 2 after FAM. The host supplies its own matching run and context scope. Pin each guard digest and pass the unchanged text to the cache. DESK and OTHER have no evaluator route here. Only G0 and G1 metadata are supported.

`inspect(plan, trustedPlanDigest, receipt)` evaluates a **measurement prediction band**. Use integer measurements in predeclared units and monotonic integer times from one trusted clock. Registration and observation must both remain sealed. The declaration must strictly precede execution. Missing independence, changed units, changed information, a stale binding, a control failure or disagreement disqualifies the band. No estimate or tolerance is fitted from observed values. The check uses exact integer arithmetic and includes both endpoints. A miss returns `band_eligible: true` and `inside: false`. Disqualification leaves `inside` null.

The host must verify the commitments, clock, separation, blind exposure history, original control evidence and actual solver bytes independently. The [blindness rule](../../docs/ledger-exchange.md) still applies. Distinct labels alone cannot establish independence. Band eligibility grants no scientific admission, grade, proof, promotion, execution or activation.
