# Offline stamina and stop decisions

Use Node 24 with the sibling core, session and variant modules. Run `node --test test-stamina.mjs` from this directory. Tests use synthetic tokens and temporary journals only.

```js
import {makeProfile, fixture as sampleBase} from './engine/stamina-profile.mjs'
import {decide, fixture as sampleEvent} from './engine/stopping-matrix.mjs'

const profile = makeProfile(sampleBase(), {loop_horizon: 6})
const event = {...sampleEvent(profile), interruption: 'timeout'}
const decision = decide(profile, profile.profile_sha256, event)
```

## Register before opening a cycle

The example uses synthetic pins. For an operational host, verify the ordered cohort, original eligibility and permissions, exact parent assumptions and frozen M6 contract independently. Pass those three SHA-256 pins as `cohort_sha256`, `assumption_profile_sha256` and `m6_contract_sha256`. Also supply a positive preregistered `variance_floor`, the authorized integer `max_budget_ms` from 1 to 300000 and one `contract` identifier.

| Contract | Positions |
|---|---:|
| PILOT-100-v1 | 100 |
| H2H-100-128-v1 | 128 |
| DFv1-native-191 | 191 |
| DFv1-original-600 | 600 |

The final identifier describes the original roster in this module. Each contract requires its own membership digest. Never use the number of positions to infer eligibility or interchangeable membership. Verify the mapping from selected slot to case before using the kernel.

`makeProfile(base, dials)` freezes a new record. Save `profile_sha256` separately before any work. Use that trusted anchor in `verifyProfile(profile, expectedDigest)` and `decide`. Both rederive the profile. The independent verification digest covers the original domain, framework, governance, rubric, M6 binding, variance floor and fixed safety rules. It stays stable across stamina edits.

| Dial | Default and accepted values |
|---|---|
| cohort_subset | null for full scope, otherwise increasing unique zero-based positions |
| loop_horizon | 4 completed cycles, positive integer |
| stagnation_window_sec72 | 4 consecutive uninformative cycles under section 7.2, positive integer |
| compute_budget | budgetMs defaults to the authorized maximum and cannot exceed it. budget_usd must be zero |
| ebbi_epsilon_floor | 0.12 through 0.35, default 0.12 |
| conditional_paper_premises | Empty by default, up to two distinct ordered premise digests |

A non-default dial tags the fork CROSS-VERSION. Conditional premises derive a child assumption pin and also tag ASSUMPTION-DIVERGENCE. The floor records pre-run policy only. It never retunes the canary or alters a running cycle.

## Decide on a verified snapshot

Use the exact event shape from `fixture(profile)`. Supply the actual run and reserved job hashes, cumulative abort count, checked controls, unrounded signal measurements, verified exposure and monitor inputs, aggregate spending and outstanding reservations. Supply completed loops in order, excluding any active cycle. A structural error throws and must block work. The first applicable priority wins.

| Priority | Decision |
|---|---|
| P0 | Contract mismatch, third abort, one dual disagreement, prohibited action or unexpected witness holds immediately. Earlier control failures require repair. Unverified or mismatched receipts cannot advance. |
| P1 | Verified nontrivial relative error at most 0.001 and variance at or above the pinned floor freezes the portfolio. A held value of 1 is advisory. q remains null. |
| P2 | Reuse the exact boosted SPRT monitor for verified independent development events. At capital 20 or one deterministic violation, revoke. Otherwise escalate NB-2 disagreement or flag nontrivial error at most 0.01 for one small probe review. |
| P3 | On timeout or out-of-memory interruption, preserve checked prefix coordinates, split the remaining half-open range and pause at a budget boundary. Depth four goes to desk. One remaining unit requires explicit refinement. Interrupted controls with unknown outcome pause without recording a failure. |
| P4 | Two consecutive G2 dampening cycles, the stagnation window or the horizon requests closure. An active cycle waits for its boundary. |

For SPRT use the sibling canary's context and ordered events, with scope.run matching the run and scope.context matching the profile digest. The host retains probe usage, portfolio freezes and hard stops across snapshots. Prefix output pins must be independently checked against the reserved job and replay. The replay digest covers the canonical object containing job, lo and outputs. A matching digest alone cannot prove execution. The cursor equals lo plus the checked prefix length. Keep the original event and approved prefix in the host journal before acting on that cursor. A sampled or interrupted range never establishes a negative result.

These pure decisions cannot stop a process, mutate queues or reserve resources. The host enforces budget and stop conditions even when a higher-priority decision masks a lower one.

## Compare closed journals

1. Create a shared exposure history with `startExposure(studyDigest, {proof, status})`. Each proof is a distinct evidence digest. An exposed or unknown event permanently taints that history. Serialize updates with `appendExposure(history, trustedHead, event)`. Keep the latest head independently for both arms. Replaying an old snapshot with its own old head defeats rollback detection.
2. Build a binding with exactly `profile, profile_sha256, history, exposure_head, isolation_tier, slot`. Use single-model-stateless, multi-model-heterogeneous or separate-operator. Before kernel initialization set config.pins.exposure to `exposurePin(binding)`, config.pins.assumptions to the profile's assumption pin, and config.windowMs to the profile budget. The journal commits to the study origin and slot. Refresh history and exposure_head together after later exposure.
3. Call `compareV2(leftKernel, leftManifest, rightKernel, rightManifest)`. Each manifest has exactly `config, head, binding`. Use the latest trusted heads and distinct fixed and adaptive journals. Exposure, isolation, profile or premise differences prevent operational agreement. Matching inputs delegate to the public variant kernel's verified journal comparison.

This package provides operational consistency only. It has no native independent exchange evidence or separate-operator verifier. The independent rate stays null for all tiers, including native 191. No activation, scientific scoring, ledger admission or deployment is provided.
