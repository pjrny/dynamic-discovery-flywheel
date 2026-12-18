# Offline variant adapters 1.0

Use the same original inputs to check two scheduling policies, examine a conditional fork or test a proposed change to a finite expression. This module verifies the [original manifest](../df-core/original.json) and reuses the [sealed session log](../df-session/README.md). It adds no dispatch, inference, scoring, promotion or network calls.

## Try it from the repository root

Use Node 24.19 or later in the 24 series. These examples use only generated controls. The paired demo uses a temporary directory and discards the two test journals.

```sh
node modules/df-variants/variants.mjs demo dfv1-fixed
node modules/df-variants/variants.mjs demo fdf-adaptive
node modules/df-variants/variants.mjs demo paper-axiom-conditional
node modules/df-variants/variants.mjs demo family-foundation-backprop
node modules/df-variants/variants.mjs demo v2-loo-eb-canary
node --test modules/df-variants/test-kernel.mjs modules/df-variants/adapters/test-forks.mjs modules/df-variants/adapters/test-canary.mjs
```

| Selection | What changes | What to inspect |
|---|---|---|
| dfv1-fixed | Fixed width 32 | [Controls and comparison](test-kernel.mjs) |
| fdf-adaptive | Health only. Double below 10 ms, halve above 50 ms, clamp to 16–256. | Both scheduling demos compare 128 identical synthetic tokens. Four versus three ranges is a fixture expectation. |
| paper-axiom-conditional | Conditional fork of a frozen parent | [Finite input format and counterexamples](adapters/FORKS.md) |
| family-foundation-backprop | One typed perturbation, solved controls and an ordered witness ladder | [Finite rewrite checks](adapters/FORKS.md) |
| v2-loo-eb-canary | Advisory shrinkage, cache barriers, exploration floor and upper stopping monitor | [Assumptions and limits](adapters/CANARY.md) |

The two finite adapters also accept `check <selection>` with one [canonical JSON](../df-session/ENCODING.md) input on stdin, up to 2 MiB without a trailing newline. A changed premise has its own identity. Never blend its measurements into the parent. `inspect` accepts metadata on stdin. A compatible declaration stays inactive. Helpers that reference undeclared evidence classes are refused. Supplied code is never loaded.

## Scheduling contract

[Kernel](engine/variant-adapter.mjs) is for trusted offline hosts. Use [sample, returned and finish](variants.mjs) as API examples. Replace synthetic pins with verified hashes before checking an archive. Verify source bytes, eligibility, original governance, control results, externally replayed outputs, resource limits, and exclusion lists upstream. A digest alone cannot verify their truth. This component accounts for supplied measurements. It provides no CPU limiter, adjudication or independent replay service.

1. Use a private, exclusive directory, separate `.session.sqlite` files, random keys and separately retained trusted heads. Call `Kernel.init` once per case and policy. Bind the same registered context, scope, exclusion list, positive and negative controls and domain manifest for both. Give each its own run identity. Pin the exact implementation bytes. The archive and control lanes stay separate.
2. Read `status()`, then call `planNext(head)` and `prepareTask(head, task)`. Save each new head outside the journal. After interruption use `Kernel.resume(file,key,head)`. A reserved task stays pending reconciliation. Duplicates and stale writes fail. Use `close()` in a finally block.
3. Provide a checked event through `onExecutionEvent`. The live interface uses half-open ranges and integer milliseconds. Only checked tokens extend the ordered digest. Stops cover policy and control failures, freezes, probe or review signals, resources, and loop limits. A failed control requires a recorded repair acknowledgment before another attempt. Three control failures stop the case. Missing controls on interruption cause a resource pause. Never authorize work through this API.
4. [Splitting](engine/rational-splitter.mjs) keeps the verified prefix. Children cover disjoint suffixes. The ratio uses half the observed completion fraction with rational snapping. The 2/3 snap is unreachable for completion fractions in [0,1]. A lone discrete unit requires a separate refinement decision. Depth four goes to desk review. Partial coverage supplies no negative finding.
5. Call `closeLoop` only on a complete range. `Kernel.compare(left,leftHead,right,rightHead)` reads both journals, rejects context changes and flags divergent roots. Even equal outputs establish only operational consistency. The original governance rules and any independent admission procedure still apply.

## Prior records

`replay <trusted-packet-sha256>` accepts canonical stdin. See [the replay test](test-kernel.mjs) for a small example. Pin each original source and verify journal order, equality of underlying contracts except scheduling mode, expected case membership, output digests and provenance before normalization. Supply ordered `fixed` and `adaptive` lists. Each case contains an opaque ID digest, inclusive bounds, the digest of the canonical list of ordered hit positions and original segments. Each segment records zero-based sequence, inclusive boundaries, width, next width, health and hits. Retain the decimal time as a string. The first range starts at 32 and policy state carries across the campaign. Output contains counts and matching status only. A recorded replay provides no fresh observation or speed comparison.
