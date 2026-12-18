# Development canary

[The module](v2-loo-eb-canary.mjs) contains pure Node 24 advisory functions. It
does not schedule, score, persist, read files or execute a skeleton. Run
`node --test test-canary.mjs` from this directory. [Tests](test-canary.mjs)
and `demo()` use generated fixtures only.

Use plain data with a common `scope` containing SHA-256 pins `run` and
`context`, a `stage` of G0 or G1, and `lane` set to development. The host
must freeze the comparison context, including governance, registry, premises,
method, controls and measurement definition. It attests origin, isolation,
unique evidence roots, family and twin assignments, commitments and elapsed
time. Never send independent-arm observations across runs. An advisory result
cannot relax a hard stop or authorize work.

## Four-tier shrinkage

`shrink({target, rows})` uses the target's fixed base estimate and three disjoint
pools in order. They contain families outside the group, other families in the
group and the target family. This ordering and the conservative sparse-data
fallback are implementation choices. Each observation must be verified,
unconfounded, sealed during collection and control-passing. The estimate uses
values in [0, 1]. Remove the entire target cluster first. A declared twin pair
contributes one unit, half from each member. Missing twins, duplicate sources,
unrecognized cluster reuse and empty support hold the advisory.

Each family of n units contributes its mean with weight n/(n + 1.5). At each
tier, combine these weighted means with the preceding estimate at weight 3.
The final move from the base is 0.30 times the total proposed change times
the transfer guard. The guard is 0.12² divided by the nonnegative between-family
variance estimate, clipped to [0.25, 1]. The estimate uses one-way random
effects ANOVA with unequal family sizes. Zero variance gives 1. Insufficient
residual or between-family degrees of freedom give 0.25 and a null variance.
This profile keeps the positive floor. Alternative floors require a new profile.

## Scheduling and guards

- `epsilon({floor, active, parked})` returns the active-count deficit divided by
  max(1, parked), clipped to [0.12, 0.35]. It never creates work.
- `barrier({scope, nodes, cache, waitedMs})` allows only intake → family guard
  (FAM) → optional meta guard (MC) → work. Every edge goes to an earlier stage.
  Each guard needs passed controls and matching in-memory UTF-8 skeleton bytes
  against its frozen SHA-256. FAM uses tier 1 and MC uses tier 2. Reuse returns
  guard handles only. The host supplies a single monotonic elapsed duration
  per barrier. After 35 seconds a pending dependency holds its descendants.
  Unrelated ready branches can proceed to host checks. Structural defects,
  stale cache entries or premature passes hold the graph.

## Sequential guard

`sprt({context, events})` recomputes capital from 1 over the ordered verified
prefix across loops. The context binds the scope, predetermined order and
deterministic flag. The host must retain the complete prefix. A deterministic
violation stops immediately. The statistical stop is capital 20, with null
violation probability 0.02, alternative 0.15 and alpha 0.05. This is an
upper-bound monitor. No lower acceptance rule or beta guarantee is implemented.

`step(n,d)` takes positive BigInts for capital M = n/d below 20. Before
truncation, the next capitals for violation and clean are 7.5M and 85M/98.
When the violation branch would exceed 20, cap it at 20 and boost the clean
branch to (50M − 20)/49. Every step verifies the exact identity
(V + 49C)/50 = M before selecting an outcome. Thus the expected multiplier
is one at the null boundary and at most one for smaller conditional violation
probabilities. The calculation assumes an appropriate conditional null and
predictable event selection. It cannot establish those assumptions from labels.
