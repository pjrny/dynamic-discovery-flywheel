# K5-P1 transcribe-or-park — decision package (W4-B4)

**Question (Week 4 queue item 3):** W3-B2 localised K5-P1's
obstruction: truncation seeding is the wrong shape; future seeds must
transcribe a published rank-23 ⟨3,3,3⟩ decomposition, or go genuinely
evolutionary. Transcribe, or park P1 at 0.441 and rotate effort?
**This memo is the package; the decision is the operator's.** No full
transcription was run.

## Partial feasibility check (executed, evidence for this memo)

Three independent machine-readable sources for rank-23 schemes
exist, all public:

1. **Perminov dataset** (arXiv:2611.31155, Nov 2026):
   `github.com/dronperminov/rank23_3x3_dataset` (MIT) — **62,029**
   pairwise-inequivalent rank-23 schemes in JSON / plain text /
   Maple, each as U, V, W ∈ F^{23×9}, plus `dataset.json` index and
   a stdlib-only `verify.py` (Brent-equation checker). Coefficient
   classes: ternary (21,585), integer (22,130), rational (18,314,
   stored as strings like `"-1/2"`).
2. **The 56-addition scheme** (arXiv:2604.27645, May 2026): one
   explicit ternary rank-23 scheme as a printed straight-line
   program, a compact ternary file format in its appendix, and a
   GitHub repository with implementation + verification code.
3. **AFTD formalisation** of `matrix3_tensor_rank_le_23_of_comm_ring`:
   Laderman's original 23 triads printed in Lean syntax,
   kernel-checked in Lean (verified 2026-10-06; axioms
   Classical.choice, Quot.sound, propext).

**Parse executed here:** the AFTD triad list was parsed into this
repo's harness convention (row-major factors, rec = Σ_r A·B·C over
the ⟨3,3,3⟩ tensor). Result: **23 terms, coefficients ⊆ {−1, 0, 1},
153 nonzeros total, exact integer reconstruction error 0**,
bilinear evaluation matches matmul at 2.2e-16. Script + output:
`artifacts/datasets/k5p1_transcription_feasibility_w4.py` /
`k5p1-transcription-feasibility-w4.json`. The one format subtlety —
the dataset's JSON uses the transposed-W encoding standard in the
scheme catalogues — is a reshape, demonstrated harmless by the parse.

## What each option concretely takes

**TRANSCRIBE.** One S-class batch: pull one scheme (a ternary one —
sparsest if the seeded search wants room to move), convert format
(parse above), verify exactly in-harness (tensor reconstruction in
integer arithmetic, seconds; or the 729 Brent equations), then use
it as the seed P1's search has been missing: ALS polish from an
*exact* rank-23 point (ALS from a zero-residual point behaves
nothing like ALS from random starts), flip-graph neighbourhood
exploration, and rank-22 probes over ℚ/ℝ launched from a real
23-point. Cost: one agent session, $0 external, local compute in
seconds-to-minutes. Deliverable: a verified in-harness rank-23
seed + the seeded-search surface for P1 (and P2 reuses the seed).

**GO EVOLUTIONARY (from scratch).** The alternative W3-B2 named.
Evidence against, from this programme's own runs: plain ALS best
residual 1.5e-02 (W2-B4), three structured seed classes best
2.4e-02 (W3-B2) — no demonstrated route from a cold start to an
exact 23 in this landscape. Realistic cost M–L across repeated
batches with low per-batch success probability; the search would
most likely re-derive, slowly and approximately, what the
literature already gives exactly and free.

**PARK.** Zero cost now; P1 holds 0.441. But the path's own G1
prescription stays unfilled, K5's fertility (0.371, joint-highest)
loses its most advanced leg, and the transcription cost does not
decrease by waiting.

**Context that sharpens the choice:** since Week 3, the rank
question has narrowed — over F₂ the rank is now *proved* exactly
23, with Lean-checked certificates (Tomar, arXiv:2610.11823, Oct
2026), which also closes rank 22 for integer-coefficient schemes.
The characteristic-0 rank remains open in [19, 23]. So the seeded
search's live direction is ℚ/ℝ rank-22 probes and neighbourhood
structure — both of which *start* from a transcribed 23-point.
Transcription is not made obsolete by the F₂ result; it is made
better-aimed.

## Recommendation

**TRANSCRIBE — as a Week 5 option, one S batch.** Basis: the cost
is the smallest in the entire programme (one session, $0, sources
public, parse already demonstrated end-to-end in this memo), the
score basis is the strongest available (P1 at 0.441, top of the
non-promote queue; K5 fertility 0.371), and both alternatives are
dominated — evolutionary-from-scratch by the programme's own
residual evidence, parking by the fact that it saves almost nothing
and strands a filled prescription. Honest caveat: a transcribed
scheme is a *known* point, not a result. Its value is entirely as
seed infrastructure; if the seeded search then finds nothing, P1
will have spent one S batch to learn that cleanly.
