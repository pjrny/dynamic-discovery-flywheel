# EC1 batch EB-1 — Tier B graphon family (evaluator-construction queue, first batch)

Script: `artifacts/datasets/ec_eb1.py` · Data: `artifacts/datasets/ec-eb1.json`
Postures declared in the script header before any run.

## ERD-29 — K_{5,5}∖C_{10} rescan (logical, declared 0.200) → q = 0.5, FLAT

Fresh detector-v2 rescan (new seed, 2,000 draws at k=3, C4 control
frontier recalibrated on the same run): **zero flag candidates at
FLAG (10⁻²) and zero at CONFIRMED (10⁻³)**. The H frontier sits above
the C4 control frontier in every populated spread bin (relstd ≥ 0.15:
1.0068/1.0010, 1.0083/1.0021, 1.0263/1.0041, 1.0436/1.0059,
1.1349/1.0174) — the W4 picture replicated on fresh draws. This is
K2-P1's target resourced independently through the pool, per the
entry's design; the reading agrees with the incumbent's.

## ERD-27 — Sid(5) threshold: SKIPPED, unscored

The pool note gates this entry on the K2 branch trigger + a user
decision. Neither has fired (the branch watch runs later this cycle;
the trigger is a confirmed Sid(r) picture change, not a scan result).
The queue rule ranked it #1 in Tier B; **the gate overrides the
queue.** Logged in `state/signals.jsonl`; no score, no gate row.

## LV-08 — Sidorenko for new classes (logical, declared 0.200) → q = 0.5, FLAT

Evaluator extended to a new, *proved* target: the path P4 (trees are
Sidorenko). Control discipline: a proved case must floor at R = 1.
500 random step graphons at k=4: **min R = 1.000154 ≥ 1** ✓ — the
evaluator generalises beyond its calibration target, which is the
entry's deliverable (class-side frontier work needs exactly this).

## LV-10 — entropy-method extensions (conservative, declared 0.100) → q = 0.25, FLAT

Method-side smoke: the Monte Carlo homomorphism-density estimator
(the sampling object the entropy method reasons about) against exact
einsum densities for t(C4) on 5 random step graphons, 200k samples
each: max relative deviation **0.0035** — the estimator agrees with
the exact evaluator inside Monte Carlo error. Method re-documentation
grade, as declared.

## Gate calibration note (first off-target gates of the cycle)

ERD-29 and LV-08 both realised 0.5 against logical declarations of
0.200 — **off target (underconfident)**. The pattern is systematic,
not noise: pool priors were set as discovery-flavoured probabilities,
but q grades deliverable landings, and a standard finite shadow with
controls lands at 0.5 almost by construction. The risk/reward layer
exists to surface exactly this. Response inside the rules: posture
*choice* per gate is the gate's own confidence call, so for the
remaining Tier B batches the posture will be chosen by true
deliverable expectation (machiavellian where a clean landing is
genuinely expected), and the recap will recommend the design fix —
separate the deliverable expectation from the discovery prior in the
pool prior table — for next cycle. Declarations stay anchored to the
published table; nothing is retro-fitted.
