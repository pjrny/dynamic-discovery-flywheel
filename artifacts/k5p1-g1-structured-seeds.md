# K5-P1 — G1: structured-seed decomposition attempt on ⟨3,3,3⟩ (W3-B2)

**Method:** M1 leg at G1, executing P2's W2 prescription ("any future
attempt needs structured initialisation"). Code:
`artifacts/datasets/k5_p1_g1.py`. All numbers below from that run;
$0 external spend, ~85 s wall-clock.

## Gate discipline

Self-test first, as in B5/W2-B4: W rank 3 → 2.1e-16, ⟨2,2,2⟩ rank 7 →
1.8e-15. **Passed.** Both exact seeds were then verified *exactly*
before use: the Strassen ⟨2,2,2⟩ block by integer arithmetic, and the
assembled block decomposition at rel err 0.0. No number was read from
an unverified instrument.

## What landed

**An exactly verified rank-26 decomposition of ⟨3,3,3⟩** (construction
artefact): the 2+1 block split — Strassen's 7 on the ⟨2,2,2⟩ block,
naive on the seven rectangular blocks (4+4+4+2+2+2+1) — assembled and
machine-verified at rel err 0.0. This is classical, **not** a record
(best known is 23, Laderman-type constructions) and is not claimed as
one; its value is as exact seed infrastructure and as a third
independent calibration of the evaluator at a new rank.

## The rank-23 attempt (the G1 question)

Three structured seed classes, 16 seeds each, ALS polish (800 sweeps),
against P2's plain-ALS baseline of **1.5e-02** at rank 23:

| Seed class | Best rank-23 rel err | Verdict |
|---|---|---|
| A: drop weakest term of regenerated rank-24 near-miss + polish | 1.9e-01 | fails — the regenerated near-miss was itself weak (7.1e-03 vs P2's 1.4e-03 at rank 24), and dropping a term from a mediocre factorisation inherits the mediocrity |
| B: basis-transformed naive rank-27, top-23 terms + polish | 2.4e-02 | same basin as plain ALS; orthogonal mixing does not create the missing structure |
| C: block-Strassen rank-26, drop 3 weakest + polish | 3.3e-01 | fails worst — truncating an *exact* decomposition tears a hole ALS cannot repair at this budget |

**No rank-23 decomposition was found** (best overall 2.4e-02, no
PEAKING — checked explicitly against the decomposition threshold).

## Localised obstruction (the G1 result)

Truncation-based seeding is the wrong shape: every class that starts
from a coarser exact or near decomposition and *removes* terms lands in
a worse basin than random restarts. The known rank-23 decompositions
are not truncations of rank-26/27 constructions — they are built at
rank 23 directly (Laderman-type term sharing). The actionable
conclusion for any future K5-P1 funding: **the seed must be a
transcription of a published rank-23 decomposition** (then ALS polish
is a verification/refinement step), or the search must be genuinely
evolutionary over term structure (M1 proper), not ALS-with-seeds.
P2's "structured seeds" prescription survives only in the first of
those two forms.

**Scoring:** the path's named first deliverable — a verified
decomposition (construction: the exact rank-26) *and* a certified
failure to match known rank 23 across three seed classes, with the
obstruction localised → q = 0.5, w = 5 (G1). Reading: **FLAT** (no
anomaly; the method verdict is the product).
