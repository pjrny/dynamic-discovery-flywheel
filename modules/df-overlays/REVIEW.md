# Offline fork and escalation review

Run `node --test tests/review.test.mjs` from this module on Node 24. The public
example uses generated data. It has no worker, database, network, proof executor,
budget reservation or promotion operation.

~~~js
import { fixture, review } from './review.mjs'
const { input, pins } = fixture()
const report = review(input, pins)
~~~

The example checks a three-event prefix, five paired directions and six stages of
a generated case. The result is `review-only`. Every authority flag stays false.
A stop or hold must remain in force until the actual governing system resolves
it. In particular, this review cannot delay a native safety stop, impose a new
portfolio freeze, or clear an existing freeze.

## Who supplies the pins

Treat `fixture()` as a format example. In an authorized development review,
the custodian supplies ordinary duplicate-free JSON with `plan.paired.synthetic`
false and `release.sample.release` set to `approved-development`. The caller
checks identity, chronology, withdrawal, access and closed-cycle release first.
Never load sealed outcomes or pass this data to a blind worker. The paired
sample's exposure fields describe isolation at collection time.

The trusted caller supplies three separate anchors. Use the SHA-256 of canonical
JSON via `sha` from `../df-kernel/engine/jcs.mjs`. Never take expected hashes
from a contributor's submission.

- `pins.plan` freezes `input.plan` before collection. It includes the original
  release, paired plan, dispatch IDs in order, run, stage, monitor mode, fork
  family, sensitivity level, target, predicate, origin lineage, track and
  separate reserve cap. The target identifies one paired case.
- `pins.release` authenticates the complete released snapshot at review time.
  The snapshot binds `planHash` and the paired sample binds the inner paired
  plan. Each inner digest is derived only after verifying the outer commitments.
  A new arrival or correction needs a newly approved snapshot.
- `pins.proof` authenticates the full external-proof step and its preceding
  chain. Use `null` when absent. The external authority must have reviewed the
  actual challenge, proof, checker independence and certificates.

The complete input is limited to 4 MiB of canonical JSON. Use duplicate-safe
decoding before constructing the input. Malformed shapes, changed commitments,
conflicting retries and broken chains throw. Treat any error as a hold. The
result binds the release, omits raw stages and returns no scientific grade.

## What the reviewer checks

**Order.** Unique event IDs follow the preregistered order even if responses
arrive in reverse. The scope binds the run, plan digest, G0 or G1 and the
development lane. Only a contiguous, control-passing and independently verified
prefix reaches the existing canary SPRT. A repeated identical event consumes no
extra observation. One source cannot support two events. A gap or ineligible
event holds the suffix. A prior monitor stop takes precedence. Reopening a
snapshot recomputes the prefix without writing any state.

**Paired evidence.** The existing governance evaluator retains its four-of-five
threshold and all vetoes. The optional overlay also checks all five directions
for an improvement with no matched loss. It compares quality, certified
coverage or topology, signals or margin, directed bridges, and forecast loss.
Direction four requires a verified commuting bridge with at least 6,000 basis
points of similarity and a new edge in paired inventories bound to the same
case and evidence roots. Edge identifiers are `sha([from, to])`. Routine reuse
alone is insufficient. Direction five requires lower paired squared forecast
error without a worse pair. A retirement alone contributes nothing. No input
can override an upstream control or exposure failure.

**Multiplicity.** Freeze the whole fork list and `alphaBps` in 1–500. Supply
one externally checked nonnegative integer ratio with a positive denominator
and a distinct evidence digest per fork. Missing evidence withholds the entire
ranking. For descending values the sensitivity report takes the largest rank
`k` where `numerator × alphaBps × k ≥ denominator × 10000 × familySize`.
Comparisons use integer arithmetic. This calculation does not establish
e-value validity, effective independence, or any error guarantee. No grade or
vote is converted into an e-value. A complete ranking is required for a
complete report. Selection has no authority over the paired gate or escalation.

## Inspect a frozen case

The first step references `sha(['review-stages/1', pins.plan, sha(sample)])`.
Every later step references the preceding step's digest. The sum of reported
elapsed milliseconds must stay within the separate cap and external spend must
be zero. The reviewer checks receipts in sequence and reports the first missing
or failed stage. This profile requires a checked monitor and a passing native
paired threshold before inspecting stages.

| Stage | Required evidence |
| --- | --- |
| Intake | Frozen candidate root, evaluator, manifest, operator receipt and track qualifier. Supported tracks are finite witness, confirmed bound, cross-domain bridge and conditional premise. |
| Replay | Different implementation and lineage, separate checker, passed controls and a matching predicate and result. The evidence must agree with the external kernel check. |
| Fidelity | Assigned human reviewer, identical statement, prior art clearance and eight distinct audit references. |
| Reduction | Three witness references, invariant, connector and reduction receipts. |
| External proof | Separate authorization, unchanged challenge, distinct prover and verifier, zero local definitions, restricted axioms, at least three kernel receipts and two witness checks. |
| Return | Closed cycle, polishing and archive receipts. No write-back follows. |

This code verifies structure and bindings only. Actual operator actions, timing,
lineage, positive and negative controls, literature checks, independence and proof
validity require external evidence. The generated checks establish software
behavior only. G3 remains locked and any formula lookup stays read-only.
