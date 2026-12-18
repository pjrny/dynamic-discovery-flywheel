# Review a problem shard or simulator card

The [inspector](cards.mjs) checks a proposed addition against an independently frozen context. The original pool, governance, method registry and domain stay untouched. Use the inspector at a closed cycle boundary on a trusted coordinator. All receipts keep admission, dispatch and activation disabled. A receipt grants no authority to run code or score a result.

## Try the generated controls

From this directory with Node 24.19 in the 24 series, run

~~~sh
node --test tests/cards.test.mjs
node --input-type=module -e "import {example} from './cards.mjs'; console.log(example())"
~~~

Use `fixture('shard')`, `fixture('method')` or `fixture('simulator')` to inspect the complete input shapes. `fixture('shard',100)` generates 100 opaque handles for a format check. No research statements are added. `storageControl()` simulates an integer store with capacity six and five inflow or outflow steps. The good trace passes. A planted overflow trips the negative control despite its correct final state.

## Bind the drop

~~~js
import {fixture, inspect} from './cards.mjs'
const {bundle, context} = fixture('simulator')
const receipt = inspect(bundle, context)
// state is review-only, synthetic is true and jobs is zero
~~~

`inspect(bundle, context)` accepts separate objects or JSON strings. Send raw JSON when duplicate wire keys matter. Each input is limited to 1 MiB in JSON text. Invalid input throws. Keep failed checks in the operator log and leave the pool unchanged. No path, shell command, script or URL is accepted as a wrapper. The inspector neither downloads nor executes submitted code.

1. Freeze the original release, domain, registry, assumptions, profile, family, metric class and cycle. The context carries the current roster and a separate approval record. A trusted coordinator must authenticate the producer and distinct reviewer, check all evidence and supply the current context over an independent channel. Never trust approval fields supplied by the drop.
2. Take the exact `manifest`, `payload` and `controls` shapes from the [fixtures](cards.mjs). The manifest binds the source commit, cycle, synthetic marker and SHA-256 commitments to the parent, roster and payload. The controls bind the manifest. The approval pins the manifest and controls separately, along with clearance, attribution, safety and evidence. Use the `sha` function from the kernel JCS module for JSON commitments. Use SHA-256 over the original bytes for file and statement hashes.
3. Inspect the drop again at the point of use. Retain `overlay_sha256` and `context_sha256` together. The same drop in a different review context is a different review. Never pool it into a native comparison on a matching method name alone.

The host verifies release signatures, provenance, rights, current cycle state, the contents of evidence and actual resource limits. This code checks structure, pins and consistency. It cannot authenticate its own caller. A self-authored bundle and context prove nothing about a real review. Keep both off blind workers.

## Problem shards

For one domain family per drop, use the ordered array of `id` and `statementHash` pairs as the payload. Reject extra keys, including notes, before review. Use fresh `H_` handles followed by 32 random lowercase hex digits. The context roster carries the original 600 title hashes as `native` and all additional statement hashes as `extra`. Only generated examples use a short native roster. To reconstruct the original commitment, hash the exact UTF-8 `name` values from the frozen pool, sort the lowercase hex digests, and hash that canonical JSON array. The code checks the resulting commitment and rejects duplicates within either roster or the proposed rows. Exact hash equality cannot detect a paraphrase. A title alone cannot establish statement fidelity.

Pin a separate check to each row in order. Supply source and evidence digests, OEIS membership, a signed fidelity review, translation round trip, novelty review and a completed G0 probe in 1–2,000 ms. A timeout, counterexample or incomplete check stops the drop. The inspector reads these receipts without launching the probe. The OEIS share must be strictly below 15%. The [tests](tests/cards.test.mjs) exercise both sides of that boundary. A successful preflight has no implication for the truth of any conjecture.

## Methods and simulators

| Parent | Constraint |
| --- | --- |
| M1 or M7 | Exact evaluator only. No proof integration. |
| M2 or M3 | Lookup or deferred descriptor only. No wrapper, host, observation or simulator. |
| M4 | Independent filtering evidence required. |
| M5 | Held-out evidence required. |
| M6 or unknown | Rejected. |

Bind the wrapper, environment lock and smoke suite by digest. For a non-generated control, the host must supply matching pins and attest to an isolated runtime, network off and one thread. Check the positive pass and the planted `CONTROL_FAIL` independently. Generated control pairs are refused as external evidence.

Exact readings have no margin fields. A bound or sieve claim needs a certificate pin. Statistic-bearing controls are sampled and carry a finite statistic and threshold together. Hybrid families declare exact or statistic mode. Positive pairs report absolute log-base-10 distance in orders of magnitude. Signed or zero inputs retain their values and return a null log distance. Margin never changes a score. A certificate digest alone cannot prove coverage.
