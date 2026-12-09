# Portfolio signal map — Week 1 (B4 compilation, 2026-12-08)

Compiled from B1–B3 logs only. Detectors run: DAMPENING (score fall >=
0.10, yield fall, search saturation), PEAKING FLAG/CONFIRMED (path
rubric thresholds), ORTHOGONAL (>= 20% of top-decile artefacts sharing an
unselected property, min 5 artefacts; cross-problem transfer).

## Per-problem readings

- **K1 (log-rank): NO-SIGNAL-YET** — seed frontier dataset exists (exact
  ranks, n<=3, all matching closed forms); no spike analysis run; the
  M2 leg was found to have zero formalisation infrastructure (B3 gap
  probe), which is a cost fact, not a direction signal.
- **K2 (Sidorenko): FLAT** — density evaluator calibrated on proved H
  (120 evaluations, zero violations); nothing has yet been measured on
  an unproved H.
- **K3 (sunflower): FLAT** — smallest threshold now exact (f(3,2) = 6 vs
  Erdos-Rado 8), the trivial end of the quantitative question. Separate
  *process* flag, not a signal: the K3-P1 statement draft sits in the
  human fidelity queue, unreviewed; all K3 movement waits on it.
- **K4 (k-server): FLAT** — DP evaluator calibrated (max LRU/OPT 1.5 <=
  known 2 over 3,279 sequences); no adversarial search run yet.
- **K5 (tensor rank): NO-SIGNAL-YET** — anomaly shortlist re-documents
  known gaps ([19,23] for <3,3,3>; CW_q; F2-vs-C); no new anomaly; the
  search leg is uncalibrated until B5.

## Detector outcomes (portfolio level)

- **DAMPENING: none.** No path score fell >= 0.10 (all scored paths moved
  slightly up on q=0.5 deliverables; see regenerated beliefs.toml).
- **PEAKING FLAG / CONFIRMED: none.** No rubric threshold was crossed.
  Consequence: B5 runs its default branch (K5-P1 calibration), and no
  peak-reserve spend is triggered.
- **ORTHOGONAL: not evaluable yet.** Week-1 artefact counts per path are
  1-2, below the 5-artefact minimum for trigger (a); no cross-problem
  transfer event occurred. Stated plainly rather than forced.

## Belief movement (regenerated beliefs.toml, lambda = 0.3)

Ten paths have one G0 result each (all q = 0.5, w = 2). Two scores sit in
the promote band (>= 0.45): **K2-P3 (0.476)** and **K3-P1 (0.452)** —
both on prior strength plus a landed G0 deliverable. This does NOT
authorise Week-1 G1 spend (addendum §4.3 defers all G1); it orders the
Week-2 queue: K3-P1 first but hard-blocked on the human fidelity review;
K2-P3 next, its cost already mapped to the Mathlib graphon gap.

## What Week 1 actually established

Calibrated instruments on three of five problems, an exact small-case
threshold, a priced map of the formalisation cliff, a fidelity queue
with one item in it, and a belief state that is now evidence-touched
rather than pure prior. No peaks. That is a normal Week 1 for a
signal-first portfolio — the detectors are live and the readings are
honest, including the two NO-SIGNAL-YETs.
