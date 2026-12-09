# Quick Sweep QS-ALG — ALG cluster artefact

Batch QS-ALG, gate G0, date 2026-12-09. Cluster: all 55 lines of
`pool/clusters.jsonl` with family == "ALG", joined with `pool/pool.jsonl`.

## Protocol (pre-registered)

1. **Evaluator:** ONE shared exact-algebraic evaluator at
   `artifacts/datasets/qs_alg.py` — python stdlib only, exact rational
   arithmetic (`fractions.Fraction`), exact Gaussian rationals, exact
   Q(√d) pairs, exact GF(p)/integer matrix algebra wherever a certificate
   is checked. Patterns reused from `ec_k5_transcription.py` (exact tensor
   verification), `bench_r1_r3_spots.py` (exact Shapley certificate),
   `k1p3_covers.py` (exact enumeration). Every number below is from a full
   run of the script (final run: 49 entries in ~1 s, plus the second-look
   script `artifacts/datasets/qs_alg_second.py`).
2. **Controls first** (≥3 known-result controls). Controls fail ⇒ BLOCKED.
3. **G0 budget:** each entry at its smallest meaningful size, ~15 s cap,
   witness-first (cheap necessary condition before full verification).
4. **Scoring** to `pool/qs-results/qs-alg.jsonl` (EC1 format, w=2,
   posture "logical", prior_mean from `pool/beliefs.toml` else PRIORS in
   `harness/pool_updater.py`). q: 0.5 full exact G0; 0.25 partial/scoped;
   0 = not honestly executable at S cost.
5. **EBBI second looks:** ≤20% of newly scored, one next-size-up look,
   max-uncertainty (prior Beta variance), Beta-quantile prune γ=2.5%,
   ≥2 random picks. Logged below.
6. **Verdicts** to `pool/qs-results/qs-alg-verdicts.jsonl`. Exclusions:
   incumbents K1, K5, R3 → INCUMBENT-SKIP; FIN-22, FIN-23, QI-04 already
   in `pool/results.jsonl` → PRIOR (existing q stands: 0.5, 0.5, 0.25).
7. **Cost** rows to `pool/qs-results/qs-alg-cost.csv` ($0, S class).
   Hard stops honoured: $0, S-class, no G3, no Lean, no M6, no Left to
   Solve, K3 fidelity untouched, no git commit.

## Controls (all passed — scoring proceeded)

- **C1 Strassen rank-7:** the 7-product Strassen decomposition of
  ⟨2,2,2⟩ (assembled as 11 exact rank-1 terms after output-split)
  verifies with **exact integer reconstruction error 0**.
- **C2 Class numbers:** reduced binary quadratic forms give
  h(Q(√−1)) = 1, h(Q(√−3)) = 1, h(Q(√−5)) = 2 — the known values.
- **C3 Shapley certificate:** coverage-utility game (weights 1, 2, 3),
  exact Fraction Shapley values = (1, 2, 3), efficiency axiom exact.
- **C4 Small group:** S₃ built from generators has 6 elements with order
  multiset [1, 2, 2, 2, 3, 3].

## Summary counts

- Cluster size 55 = 3 INCUMBENT-SKIP + 3 PRIOR + **49 newly scored**.
- q distribution (49): **0.5 × 20, 0.25 × 23, 0 × 6**.
- Readings: **all FLAT** (every executed check agrees with the known /
  published value at the size run). No PEAKING signal.
- Verdicts (55): **CONTINUE 20** (q=0.5 + named cheap next step),
  **PARK 23** (FLAT scoped), **KILL 6** (q=0, reasons in verdicts file),
  PRIOR 3, INCUMBENT-SKIP 3.
- KILLs (q=0, evaluator-honesty): 340 (Stark — needs transcendental
  L-value numerics), 452, 453, 454, 457, 461 (knot Floer / Khovanov /
  τ/s invariants — software and knot tables not in-repo, not
  stdlib-exact at S cost).

## Non-FLAT entries in full

**None.** Every executed G0 check matched its known value. Two
second-look outcomes are notable without being non-FLAT:

- **508 second look (A6):** exhaustive search over all 3600
  (involution, order-3) pairs in A6 — generated-subgroup orders
  {60 ×1440, 24 ×720, 12 ×720, 6 ×720}, never 360. The evaluator
  independently reproduced the classical fact that A6 ≅ PSL(2,9) is the
  exception to (2,3)-generation (every pair lands in the exceptional
  A5 or smaller). Consistent with the published exception list.
- **509 second look (S4 shadow):** |Hom(trefoil, S₄)| = 96 =
  |Hom(Z×C₆, S₄)| — the pair distinguished at S₃ (12 vs 18) is *not*
  distinguished by raw S₄ counts. Recorded as computed.

## EBBI second looks (log)

Selection: candidates = 43 newly scored with q>0. Max-uncertainty by
prior Beta variance: **339, 349, 507, 508** (A/D2, var 0.0207), then
**463, 498, 521** (var 0.0191). Random picks (seed 20261209): **509,
515**. Total 9 = 18% of 49 (≤20% cap). Posteriors (EC1 update
α += w·q, β += w·(1−q), w=2); 2.5%/97.5% quantiles: 349/507/508
(0.137, 0.652); 339/463 (0.109, 0.610); 498/521 (0.083, 0.565);
509/515 (0.040, 0.467). **Prune (γ=2.5%):** floor = max lower quantile
= 0.137; every candidate's 97.5% quantile ≥ floor → **0 pruned**.
All 9 second looks ran at the next size up and came back consistent:
339 (h(Q(√13)) = h(Q(√17)) = 1), 349 (AAC at p=37, 41: u ≢ 0 mod p,
h=1), 507 (A6 spectrum [1,2,3,4,5]), 508 (A6 exception, above),
463 (length-6 words: 2688 knot closures, 0 tricolourable V=1),
498 (n=4 grid packing exact), 521 (S₃ principal block weights = 1 =
l(B)), 509 (S₄ coincidence, above), 515 (F₃[C₃] Frobenius, socle
dim 1). Second looks do not change q.

## Corrections (evaluator bugs caught by controls/witnesses during the run)

- Strassen assembly: first w-vector assignment dropped the −M5/+M3
  output corrections; the exact verifier (control C1) caught it.
- NT-36: irregular-prime test must scan all Bernoulli numerators
  B_k, k ≤ p−3 (irregular pair (37,32)), not only B_{p−1}.
- FIN-15: icosahedron vertex used −1/φ where −φ was required; the
  exact Gram check caught it.
- 345: hand-stated expectations for 2P/3P on y²=x³+1 were swapped;
  recomputed exactly (2P=(0,1), 3P=(−1,0), 6P=O).
- 482: first configuration put a pairwise direction on the +z pole of
  the spinor chart (factor |v|−v₃ = 0, determinant 0 artifact);
  a coordinate permutation of the same Pythagorean triple fixed it
  (det = 3870720 + 1290240i ≠ 0).
- 463: bracket A/B weights must attach to the smoothing type, not the
  pairing (mirror trefoil failed the exponent-divisibility assertion
  until fixed); the σ₁σ₁⁻¹ closure is the 2-unlink, not the unknot —
  the search criterion now requires a Fox 3-colouring witness (>3
  colourings) for nontriviality.
- NT-61: hand-recalled points for n=6, 7 were wrong; replaced by an
  exact bounded search (points found and verified in Fractions for
  n=5, 6, 7).
- GT-34: shear-generated form family was degenerate (forms vanishing
  on axes); replaced by random full-entry unimodular pairs, minimum
  positive |L₁L₂| = 1 in all 60 cases.
- 349: fundamental-unit search returned φ² for p=5 before candidate
  minimisation; fixed — (1+√5)/2 now returned.
- 508 second look: first A6 generating set generated only 12 elements;
  replaced by a 5-cycle + double transposition (closure = 360,
  spectrum verified).

## Files

- Evaluator: `artifacts/datasets/qs_alg.py`; second looks:
  `artifacts/datasets/qs_alg_second.py`
- Scores: `pool/qs-results/qs-alg.jsonl` (49 rows)
- Verdicts: `pool/qs-results/qs-alg-verdicts.jsonl` (55 rows)
- Cost: `pool/qs-results/qs-alg-cost.csv` (3 rows, S, $0)
