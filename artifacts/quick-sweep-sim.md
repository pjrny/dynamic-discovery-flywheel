# QS-SIM — Quick Sweep Phase 2: SIM cluster (60 entries)

Script: `artifacts/datasets/qs_sim.py` (ONE shared simulation/statistical
evaluator, python stdlib only) · Data: `artifacts/datasets/qs-sim.json` ·
Scores: `pool/qs-results/qs-sim.jsonl` · Verdicts:
`pool/qs-results/qs-sim-verdicts.jsonl` · Cost: `pool/qs-results/qs-sim-cost.csv`

**Pre-registered protocol (recorded at the top of `qs_sim.py` before runs):**
master seed **20261209**; per-check seed = 20261209·1000 + check index (in the
JSON). Every number below is from a full run of the script (final run 260.7 s).
Controls first — any control failure ⇒ BLOCKED, score nothing. G0 budget:
≤ ~2×10⁵ samples / smallest benchmark instance per entry, ~15 s cap (no entry
exceeded it at G0). Witness-first: exact computation before sampling wherever
one exists. Statistical discipline (W3 variance-floor lesson): readings report
estimate ± SE; FLAT requires |dev| ≤ 3 SE plus any stated finite-size
allowance; a raw Monte Carlo extremum is never a signal — extremum-seeking
checks are reported as one-sided probes. For purely statistical entries FLAT
means exactly "consistent with the predicted constant/heuristic at G0
resolution", nothing stronger. q rubric: 0.5 full / 0.25 partial / 0 not
honestly executable at S cost. prior_mean from `pool/beliefs.toml` where
present, else PRIORS in `harness/pool_updater.py`. $0, S-class, no G3, no
Lean, no M6, no LtS, K3 fidelity untouched. No git commit (per task).

## Controls (all PASS — cluster not BLOCKED)

| Control | Result | Tolerance |
|---|---|---|
| C1 MC estimate of π, N=2×10⁵ | 3.14026 ± 0.00367 (0.36σ) | ≤3 SE and ≤0.008 |
| C2 exact count π(200000) vs li | count **17984 = known exact**; li pred 18035.0, rel dev 0.28% | exact + ≤1% |
| C3 sequential detection, exact lattice SPRT (Bern 0.4/0.6, barriers ±4 steps) | mean delay 13.393 ± 0.129 vs exact ASN 13.402 (0.07σ); err 0.1718 vs exact 0.1649 | ≤3 SE both |
| C4 variance floor | sample var of N(0,1): 1.00114 ± 0.00316 (0.36σ); max of 200 replicate means = 3.12σ (extremum inflation visible, as expected) | ≤3 SE; max in [2,4]σ |

## Counts

60 SIM entries: **0 INCUMBENT-SKIP** (no K1–K5/R1–R5 sit in SIM),
**7 PRIOR** (D4, S3, E3, F3, GT-33, PH-05, PH-06 — already in
`pool/results.jsonl`, existing q stands), **53 newly scored**.
q distribution: **0.5 ×6, 0.25 ×28, 0 ×19**. Verdicts on the 53:
**CONTINUE ×6, PARK ×47, KILL ×0**. All 53 readings **FLAT** (non-FLAT list:
**none** — no peaking; nothing inside 1e-3 non-trivial with controls passing).

## Newly scored

**q = 0.5 (CONTINUE)** — NT-12 Bateman–Horn (twin primes ≤10⁶: exact count
8169 vs BH prediction 8246.3, ratio 0.9906). 320 non-Wieferich (exact powmod:
Wieferich primes ≤10⁶ = {1093, 3511} only; heuristic expectation log log 10⁶ ≈
2.63). AN-21 Sarnak shadow (exact μ(n) to 2×10⁵; |Σμ(n)e(nα)|/N = 0.0017,
non-growing). 551 random 3-SAT (exact DPLL, n=50, zero caps; sat fractions
0.967/0.933/0.700/0.367/0.133 at α = 3.8/4.0/4.26/4.5/4.8 — crossing at the
predicted 4.26). 552 Cardy crossing (bond percolation vs in-code Cardy:
48×48: 0.506±0.022 vs 0.5; 96×48: 0.818±0.017 vs 0.8244; 48×96: 0.158±0.016
vs 0.1756 — all within 3 SE + 0.03 allowance). 559 Karp benchmark (n=1024:
random greedy 9.17, degree greedy 12.25, vs log₂n = 10 and optimum scale
2 log₂n = 20 — heuristics at the known greedy scale).

**q = 0.25 (PARK, partial)** — NT-38 Cohen–Lenstra (exact class numbers,
validated on 30 known values; fraction with 3∤h(d) by range 0.7021/0.6812/
0.6674 at |d| ≤ 2000/4000/6000, CL prediction 0.5601 — see Corrections).
NT-49 Lang–Trotter shadow (mean a_p²/p = 0.932 ± 0.056 over 301 primes,
predicted 1). NT-50 Koblitz shadow (18 prime-order counts in 237 primes;
ratio to π(x)/log x = 0.555, scaling only). 346 genus-2 Sato–Tate shadow
(a₁ moments: mean t = −0.027 ± 0.067; mean t² = 0.410 ± 0.104 vs USp(4)
0.25 — within stated allowances, wide). AN-09 Falconer shadow (parabola
distance counts 190/780/3160, growth slope 2.03). 377 Komlós (heuristic
signing discrepancy 2.68 ± 0.05 at n=32 vs random-signing scale 5.66;
one-sided probe). 438 Bilu–Linial (Petersen 2-lifts: best signed λ = 0.371
over 120 random signings ≤ Ramanujan 2√2; one-sided probe). 439 colourability
(exact solver, n=44; colourable fraction already 0.114 at c=2.35 with 5/40
capped at that density — finite-size + cap-exclusion bias, see below). 530
Smale (max mean-value ratio found 0.7255 < 1 over 60 random quintics;
one-sided probe). 538 HRT (magnitude-Gram λ_min 0.59–0.71 on three Gaussian
Gabor sets). 545 Pólya (rectangle: min λ_k/(4πk/A) = 1.96 ≥ 1 over 500
eigenvalues — the proved tiling case, evaluator validation only). 554
Alexander–Orbach (return-probability slope −0.53 vs −2/3; single cluster,
crude). 556 FPP (χ̂=0.28, ξ̂=0.60, 2ξ̂−1=0.19 vs χ=1/3; tiny lattices).
557 KPZ 2+1 (α̂=0.055 — pre-saturation transient, shadow only). 560
Kesten–Stigum (BP accuracy 0.945/0.64/0.49 at ε=0.05/0.15/0.25, crossover
near 2θ²=1 as predicted). 561 LERW 3D (path-length slope 2.68 vs ~1.62 —
tiny boxes, off-target shadow). 562 Ising Glauber (τ_int 20.7 at L=12, 9.0
at L=20 — z fit meaningless at these sizes, reported as such). 563 SK
(annealed energy −0.675 ± 0.012 vs Parisi −0.7632, from above as required).
569 planted clique (detection rising with k: degree-argmax hit 0.2/0.3/…
at k=10/16/22, n=250). 572 parity games (Zielonka verified 30/30 on
forced-cycle games; runtime shadow only). 581 trace reconstruction
(majority-alignment reconstructor: bit accuracy 0.565→0.60 from 10→100
traces, exact recovery 0 — weak reconstructor, shadow only). 582 polar BEC
(density evolution exact; union bound > 1 at all N shown, so no scaling
exponent read — shadow only). 589 SDPI (random-pair search lower bound on
η_KL for BSC(0.1) reaches 0.640 = known (1−2p)²). 591 LPN (plain
GE-with-noise success 0/25 at n=32, η=0.2, 400 samples — the naive attack
fails at these parameters, as the hardness picture expects; no BKW). 592
agnostic ReLU (GD risk 0.0026 well-specified / 0.0484 misspecified vs
oracle 0.0026 / 0.0460 at d=10). 593 staircase/leap (steps to threshold:
parity-2 200, staircase 267, parity-4 933 of 1200 cap — ordering as the
leap picture predicts). 597 boson sampling (Ryser permanents, n=11:
mean |Perm|²/n! = 0.873 ± 0.154 vs exact 1; median 0.348; fraction below
0.05 = 0.20). 600 secret-key (wiretap source exact: I(X;Y)=0.531,
I(X;Y|Z)=0.4123, BSC-family intrinsic-information min 0.4123 at α=0).

**q = 0 (PARK — not honestly executable at S cost with a stdlib evaluator):**
FIN-32 (bbchallenge decider pipeline), NT-53 (rank computation), 334 (zeta
zeros not computable), 335 (Maass forms), 468 (coloured Jones, precision),
493 (packing MC cannot approach 0.8563), 494 (Surface Evolver), 544 / 546 /
547 / 548 (PDE / FEM / continuation machinery), 549 (high-precision rays),
553 (hyperbolic transitive graphs), 568 (real refuters needed), 575
(nauty-class labeller), 580 / 588 (channel-law / finite-state BA
constructions uncontrolled), 587 (Marton nonconvex optimisation), 590
(Kushilevitz–Mansour learner not built). Full reason per entry in the
verdicts file and in `qs_sim.py` (`NOT_EXECUTABLE`).

## EBBI second looks (10 = 18.9% of 53 newly scored, cap 20%)

Selection: posterior Beta(α+2q, β+2(1−q)) per entry from its prior;
max posterior std after the γ=2.5% Beta-quantile prune (drop q975 < 0.15 —
none dropped); last 2 picks random from the eligible remainder (seeded).
Picks: NT-12, 320, AN-21, 551, 552, 559, 563, 572, FIN-32, 530. All at 10×
samples or next instance size; **every reading stable (FLAT → FLAT)**.
Notable: NT-12 at X=3×10⁶ ratio 1.0022; 320 same two Wieferich primes;
552 at 128×64 dev 0.018; 559 at n=2048 greedy 10.9 / degree 13.05 vs
log₂n=11. Caveat: 551's second look at n=80 saturated the DPLL node cap
(34–68 of 80 instances capped per α) — it confirms the G0 scale choice
rather than sharpening the crossing; logged, reading unchanged. FIN-32's
second look was a re-examination of the not-executable reason (unchanged).

## Corrections (evaluator defects caught by controls / output inspection)

1. **C3 first attempt failed**: Wald-ASN SPRT (Bern 0.3/0.5, 10% tolerance)
   missed at rel dev 0.10009 — Wald's ASN ignores boundary overshoot
   (error rate was in bounds). Replaced by an exact lattice SPRT
   (gambler's-ruin ASN, no overshoot); passes at 0.07σ. Logged in-code.
2. **552 Cardy constant**: first draft hardcoded 0.6782 from memory — wrong
   for this geometry. Cardy was implemented from scratch (theta-series
   cross-ratio + ₂F₁): 2:1 orientations give 0.8244 / 0.1756, and the
   simulation agrees at three sizes. The evaluator was right; the
   "known constant" was wrong.
3. **572 Zielonka**: recursion unpacked (opponent, player) in the wrong
   order — caught by the forced-cycle known-winner games (25/30). Fixed;
   30/30.
4. **NT-38 downgraded 0.5 → 0.25**: exact class numbers give
   frac(3∤h) = 0.64 even at |d| ≤ 30000 (side computation), 9.7σ from the
   CL product 0.5601 — the 3-part CL convergence is logarithmically slow
   and finite-range bias dominates at any S-cost range. Reading rests on
   the monotone trend across sub-ranges only; no deviation is claimed
   against Cohen–Lenstra.
5. **530 first version vacuous**: ratio used |p(θ)| with θ a root (= 0),
   returning max ratio 0.0. Fixed to the mean-value form |p(ζ)|/(|θ−ζ||p′(θ)|);
   final run: 0.7255.
6. **600 first version degenerate**: minimised over channels on X (constant
   channel ⇒ bound 0). Rewritten as the correct minimisation over
   degradations of the eavesdropper variable Z on a specified wiretap
   source; final: 0.4123.
7. **Weak partials flagged, not hidden**: 439 (cap-exclusion bias at the
   threshold density), 561/562 (exponent shadows off-target at tiny
   sizes), 581 (reconstructor barely above chance on bits), 582 (union
   bound trivial at all N shown). All already q=0.25 with the caveat in
   their score notes; none of their numbers should be quoted as exponent
   or threshold evidence.
