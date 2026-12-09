# Signal map — Week 2 (W2-B6 compilation, 2026-12-08)

Compiled over W2-B1…W2-B5 logs. Beliefs regenerated from the append-only
logs by `harness/belief_updater.py` (replay; beliefs.toml is generated,
never hand-edited). 8 more paths evidence-touched this week; 19 paths now
have at least one scored run. Untouched: K3-P4 (gated on the K3-P1 human
sign-off), K3-P5, and the four M6 paths (rule-locked; M6 not authorised).

## Readings

- **K1: FLAT** — K1-P3 exact covers landed: cover number = rank for all
  six seed functions at n ≤ 3, log₂(cover) monotone in rank, spike
  detector silent. K1-P3's score (0.231) sits in the widened park band —
  parked by score, not killed (kill requires a post-G1 score < 0.05);
  its revival condition is a larger-n cover method, not more n ≤ 3 data.
- **K2: ORTHOGONAL (external event)** — No artefact of ours caused this:
  openai/math family 161 (Oct 2026) claims a Sidorenko counterexample
  (35 vertices / 66 edges), its Lean proof Comparator-rechecked by two
  third-party groups, community review pending. If it stands, K2's
  question is the Sid(r) threshold (true r ≤ 4, refuted r = 22, open
  5 ≤ r ≤ 21). Logged as an external ORTHOGONAL-direction event: it
  triggered NO belief update (unscored, not our cycle) and NO freeze
  (the freeze rule covers CONFIRMED PEAKING from our own gates). A human
  direction review (≤ 2 h) is OWED and is the top Week 3 item. Our own
  K2 work this week all read FLAT: P3 G1 step map (obstruction at the
  analytic layer), P1 obstruction map for K_{5,5}\C_{10} (min R = 1.031,
  no flag), P4 failure atlas.
- **K3: FLAT** — G1 (K3-P1) completed under the standing UNREVIEWED flag:
  draft v2 proves fidelity question 2 load-bearing (k = 1 in scope ⇒
  C ≥ 1). Thresholds extended exactly: f(4,2) = 10, f(3,3) = 12/14 on
  [8]/[9]; [10] unresolved at the solver cap (open computation, not a
  result). Process flag persists: no human has reviewed any K3
  statement; K3-P4 remains gated.
- **K4: FLAT** — Evaluator calibrated a second time, at algorithm level:
  LIFO dies (2.333 > k), LRU/FIFO/FWF survive; worst cases are the full
  (k+1)-page cycles (LRU 1.5 → 1.6 toward k = 2). No anomaly: every
  verdict matches classical theory.
- **K5: FLAT** — K5-P2 verdict: plain ALS cannot reproduce the known
  rank-23 decomposition of ⟨3,3,3⟩ (best 1.5e-02; rank 22 best 3.9e-02 —
  no PEAKING, checked explicitly). K5-P4 certified the flattening
  dataset (bounds 4 / 2 / 9 against ranks 7 / 3 / [19,23]).

## Portfolio-level detectors

- **DAMPENING: none.** No path score fell this week (all 25 moved up or
  held; largest rises: K1-P3 +0.045, K3-P3 +0.043, K4-P3 +0.041 — all
  fertility-coupled G0 landings).
- **PEAKING FLAG / CONFIRMED: none.** Closest approaches: K2-P1's min R
  = 1.031 (FLAG band is ≤ 1.01 — not crossed); K5 rank-22 ALS residual
  3.9e-02 (not a decomposition). No micro-probe was owed; no peak-reserve
  spend.
- **ORTHOGONAL (artefact trigger): not evaluable** — per-path artefact
  counts are 2–3, below the 5-artefact minimum (addendum §3.1). The K2
  external event above is logged under the direction-review heading, not
  under this trigger.
- **Promote band (≥ 0.45):** K2-P3 (0.477) and K3-P1 (0.460) — both
  hold their Week 1 positions after their G1s. Neither can spend its
  promotion without a further operator decision (K2-P3's next step is the
  re-scope decision in its artefact; K3-P1's next step is a human).
- **Park band (0.05–0.25):** K1-P3 (0.231) by score; the four M6 paths
  (0.155–0.177) sit in the band numerically but are rule-locked, not
  parked. **Kills: none** (no post-G1 score < 0.05; no fidelity failure
  by any path — the K3 flag is a process flag, not a fidelity failure).
- **Bench:** spot checks done (W2-B5); R1/K4 and R3/K3 correlations
  flagged STRONG for the operator; no promotion trigger fired; bench
  remains dormant.
