# From a reading to a decision

[Field guide](../index.md) · [Enacted governance](../governance-v2-enacted.md) · [Original design](../phase2-design.md) · [Rubric](../risk-reward-layer.md)

## Four questions before interpreting a number

1. **What was tested?** Pin the statement, domain, limits, assumptions, evaluator revision and controls. A smaller finite instance answers a smaller question.
2. **Did the instrument work?** A failed control prevents admission. An absent evaluator, a timeout, a successful but flat reading and a disproved statement have different meanings. Preserve the recorded historical label even when its execution evidence is incomplete.
3. **What did the search cover?** A negative with a certified bound or exhaustive sieve has a stronger scope than a sampled search. A desk review has no search coverage. Absent historical tags stay unknown.
4. **What can change?** A checked operational observation may affect how a job is partitioned within its approved bounds. Changing a premise, scoring rule, evaluator or method requires a new recorded context.

## The original belief update

The [pool updater](../../harness/pool_updater.py) maintains positive Beta parameters a and b. Its mean is a / (a + b). For an eligible grade q with evidence weight w, the update is

~~~text
a' = a + w q
b' = b + w (1 − q)
slice_a' = slice_a + 0.3 w q
slice_b' = slice_b + 0.3 w (1 − q)
decision score = 0.7 × entry mean + 0.3 × slice mean
~~~

**Worked example.** Start with entry (3, 7) and slice (2, 8). A G0 reading with w = 2 and q = 0.5 gives (4, 8) and (2.3, 8.3). The new decision score is approximately 0.2984. This illustrates the update only. The score estimates search interest under the framework. It cannot tell us the probability that a conjecture is true. The expansion queue separately combines expected leap, cheapness and a sector bonus.

The original ladder assigns weights 2, 5, 12 and 30 to G0–G3. The [recorded G1 weights](../../results/README.md) in the snapshot differ from the design. A weight does not authorize entry into a gate. The [incumbent updater](../../harness/belief_updater.py) and the pool updater operate on different records. Never hand-edit their generated belief views.

| EC1 grade | Recorded interpretation |
|---|---|
| null | No scored event. Do not feed this into the update |
| 0 | No usable reading or artifact at a scored gate |
| 0.25 | Re-documentation or a scoping deliverable |
| 0.5 | Expected deliverable or a clean reading in either direction |
| 0.8 | Artifact plus a signal |
| 1 | Artifact plus a confirmed anomaly |

The 0.25 grade took effect with EC1. Retain earlier scores as recorded. A historical zero can accompany a non-run. Use the [evidence index](../../reports/evidence-fw-2026-12-09-r2/references.tsv) before inferring execution.

## Methods and the check that matters

These summaries describe the [historical method slots](../../methods/README.md). Availability of a method card does not establish that a particular run used it.

| Slot | Mechanism and appropriate check | Limit |
|---|---|---|
| M1 | Search program variants. Check candidate outputs with a fixed independent evaluator. | A better training score can fail on controls. Integration of a named search engine is a separate question. |
| M2 | Compare the formal statement and premises with the intended claim before considering a proof record. | [Lookup and fidelity review](../lean-watch.md) only. No compilation or proof certification here. |
| M3 | Use a learned guide to prioritize symbolic candidates. Compare against equal-budget search on untouched cases. | Pattern only in the baseline. Training is deferred. |
| M4 | Generate candidate constructions, then check them against independent constraints. | The proposing model cannot grade its own output. |
| M5 | Mine tables for candidate regularities. Test the proposed rule on data excluded from selection. | A fit on the source table is exploratory. |
| M6 | Self-modifying proposal systems need an independently preserved verifier and prior authorization. | Locked by enacted rules. |
| M7 | [Equality saturation](../../methods/M7.md) proposes rewrites on the evaluator side. Check each candidate against the original relation. | A matching sample cannot establish general equivalence. |

## Governance and learning

The [enacted rules](../governance-v2-enacted.md) take precedence over design sketches. Keep the weekly ceiling, zero external spend, hard stops, confirmed-peak freeze, spot-check confidence floor and promotion threshold. Section 4 lists the exact six constraints. No new command here advances G3, runs Lean or M6, interacts with external problem sites or replaces operator-only fidelity review.

A family assumption predicts evaluator behavior. It is separate from a premise of a mathematical statement. Section 1 requires all ten qualifying checks to agree before promotion, with continuing spot checks and revocation rules. Changing the premise in a problem instead creates a distinct proposition or scope. Never pool those outcomes automatically.

Use the [metric definitions](../meta-metric-spec.md) to investigate calibration, false signals and reuse. Record failed, negative and inconclusive observations. Freeze comparisons before reading outcomes, retain all attempted variants and reserve fresh data for confirmation. A useful retrospective observation can motivate an experiment. Promotion needs the applicable prospective evidence.
