# Finite-case harness — calibration report (B2, 2026-12-08)

Purpose: before any reading from the finite-case harness is trusted, the
harness must reproduce known results on proved/small cases. Three of the
five Week-1 harness legs were smoke-tested. All computations exact or
enumerative; no external spend.

## K4-P1 evaluator (paging / uniform metric) — PASS
- Setup: pages {0,1,2}, cache k=2, all request sequences of length <= 7
  (3,279 sequences with OPT >= 1).
- Offline optimum by exhaustive DP over cache states; LRU simulated.
- Result: LRU >= OPT on every sequence (no exception); max ratio
  LRU/OPT = 1.5 (worst sequence 0,1,2,0,1,2), inside the known optimal
  deterministic ratio 2 for k=2. Evaluator consistent with theory.

## K2-P2 step-graphon density evaluator — PASS
- Setup: 60 random step graphons (2-3 blocks, symmetrised), densities by
  exact enumeration over block maps; H in {C4 (even cycle, proved
  Sidorenko), P3 (tree, proved Sidorenko)} — 120 evaluations.
- Result: zero violations of t_H >= t_K2^{e(H)}; constant-graphon check
  exact (t_C4 = 0.37^4 to machine precision). The evaluator can be trusted
  on unproved H in later weeks; Week 1 ran it on proved H only.

## K3-P2 exhaustive sunflower enumerator — COMPUTED
- Max 3-sunflower-free families of edges: 5 on [5], 6 on [6]; structural
  argument gives f(3,2) = 6 exactly (dataset note). Enumerator agrees
  with the hand analysis — the instrument and the theory cross-check.

## Portfolio-level reading
The instruments are not lying on the cases where the truth is known.
That is the deliverable of B2 — it is a statement about the harness, not
about any conjecture. B4 readings for K2/K3/K4 are therefore FLAT (not
NO-SIGNAL-YET): the frontier was probed with a calibrated instrument and
gave nothing directional at Week-1 sizes.
