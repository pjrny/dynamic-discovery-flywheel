# Quick Sweep — ENUM cluster, second half (QS-ENUM-B)

Date: 2026-12-09. Batch = lines of `pool/clusters.jsonl` with `family=="ENUM"` after the first 60, in file order (60 entries, ids 365–594), joined with `pool/pool.jsonl`. No incumbents (K1–K5/R1–R5) and no `pool/results.jsonl` entries occur in this half, so there are no INCUMBENT-SKIP or PRIOR verdicts. $0 spend, S-class only, no G3, no Lean, no M6, no Left to Solve, K3 fidelity untouched. No git commit.

## Protocol (pre-registered)

1. **Evaluator:** one shared finite-enumeration script, `artifacts/datasets/qs_enum_b.py` (pure Python stdlib; reuses the exact-enumeration style of `artifacts/datasets/k3_compute.py`). Every number below comes from one full run of that script (115 s wall clock); raw output in `artifacts/datasets/qs-enum-b.json`.
2. **Controls first:** 6 known-result controls (below) must agree exactly before any entry is scored. They all passed; had any failed, the cluster would be BLOCKED with nothing scored.
3. **G0 budget (same for every entry):** the finite check exactly as the entry's `sweep_mode` describes, at the smallest meaningful parameters (structures up to ~8–10 elements / smallest open instance), per-entry time cap ~10 s in design (slowest actual: 579 at 31 s for an exact branch-and-bound that was allowed to finish since it certifies an exact table value; all others ≤ 21 s). Witness-first: cheap disqualifying-witness / pruning searches run before exhaustive enumeration where applicable.
4. **Scoring (EC1 format, `pool/qs-results/qs-enum-b.jsonl`):** q = 0.5 full G0 ran clean; q = 0.25 partial/scoped (capped, or inconclusive by construction); q = 0 stated sweep not honestly executable at S cost. `prior_mean` from `harness/pool_updater.py` PRIORS (tier, difficulty) — `pool/beliefs.toml` has no sections for these expansion ids.
5. **EBBI second looks:** cap = 20% of 45 newly scored = 9. Chosen by max prior Beta variance (Beta-quantile prune γ = 2.5% applied; no candidate pruned — all priors diffuse), plus ≥ 2 uniform-random picks (seed 20261209). 570 was selected by uncertainty but its second look is not honestly runnable (n = 5 is 2^32 functions) and is logged as not-run; the next candidate (424) took the slot.
6. **Verdicts (`pool/qs-results/qs-enum-b-verdicts.jsonl`):** CONTINUE = q = 0.5 with a concrete cheap next step named; PARK = FLAT / scoped; KILL = q = 0 with reason.

## Controls (all exact, run before scoring)

| Control | Got | Expected | Pass |
|---|---|---|---|
| Labeled graphs on n ≤ 5 vertices | 1, 2, 8, 64, 1024 | 1, 2, 8, 64, 1024 | ✓ |
| Sunflower f(3,2) (max edges, Δ ≤ 2, ν ≤ 2, brute force) | 6 | 6 | ✓ |
| Cap set in F₃² (backtracking) | 4 | 4 | ✓ |
| Cap set in F₃³ (backtracking) | 9 | 9 | ✓ |
| Graceful labellings of P₃ (count) | 4 | 4 | ✓ |
| Graceful labelling exists for paths P_n, n ≤ 8 | True | True | ✓ |

## Summary counts

- Processed: **60** — newly scored 60 (45 with an executed check, 15 at q = 0).
- q distribution: **0.5 × 17, 0.25 × 28, 0 × 15**.
- Verdicts: **CONTINUE 17, PARK 28, KILL 15**. PRIOR 0, INCUMBENT-SKIP 0.
- Readings: **all FLAT.** No non-FLAT readings; no PEAKING signal (nothing came within 1e-3 of a counterexample with controls passing — every computed value agreed with the known value or the conjecture's prediction at the sizes run).
- Second looks: **9 run** (365, 366, 367, 368, 413, 424, 533 by max uncertainty; 446, 500 uniform-random), 1 selected-but-not-run (570, logged).

## Headline numbers per entry

| Entry | q | Verdict | What ran / headline |
|---|---|---|---|
| 365 | 0.25 | PARK | Redelmeier fixed polyominoes n ≤ 10: 1,2,6,19,63,216,760,2725,9910,36446 = A001168 ✓ (frontier far beyond S) |
| 366 | 0.25 | PARK | Cubic SAW counts to length 9 = A001349 ✓ (frontier unreachable) |
| 367 | 0.5 | CONTINUE | Coverings C(7,3,2)=7 and C(8,3,2)=11 attained, coverage verified exactly |
| 368 | 0.5 | CONTINUE | Exact lotto number L(6,3,2,3) = 2 by exhaustive block-set search |
| 371 | 0.5 | CONTINUE | 1/3–2/3: all 4823 posets on 6 points; worst best-balanced-pair fraction = exactly 1/3, no violation |
| 372 | 0.25 | PARK | Posets n ≤ 5: dim ≤ 2 realizer test + removable-pair deletion shadow, all consistent (dim ≥ 3 not certified) |
| 373 | 0.25 | PARK | Products of all 3-point poset pairs (49): boundary shadow of dim(P×Q) ≥ dimP+dimQ−2, no violation |
| 374 | 0.5 | CONTINUE | L(m,n) rank matchings saturate for (2,3),(3,2),(3,3) — constructive SCD route verified |
| 375 | 0.5 | CONTINUE | Grid antichains brute force = binomial count at (2,2),(2,3),(3,3),(2,4) |
| 380 | 0.25 | PARK | 1324-avoiding counts n ≤ 8: 1,2,6,23,103,513,2762,15793 = A061552 ✓ (frontier n≈50 not S) |
| 384 | 0 | KILL | Squared-square dissection search not honestly executable in stdlib at S cost |
| 387 | 0 | KILL | Needs an external cubical-polytope census; none in repo, none stdlib-constructible |
| 392 | 0.25 | PARK | 2-stack-sortable counts n ≤ 7 via West's theorem: 1,2,6,22,91,408,1938 = A005965 ✓ |
| 395 | 0.5 | CONTINUE | Boundary q-EKR: largest intersecting family of 2-subspaces of F₂⁴ = 7 = star size (exact MIS B&B) |
| 402 | 0.25 | PARK | Borodin–Kostochka shadow: exact χ/ω on 6 9-regular graphs (12–16 v), max χ = 6 ≤ max(ω,8), no violation |
| 404 | 0 | KILL | No crossing-number evaluator exists or is honestly buildable in stdlib at S cost |
| 406 | 0.5 | CONTINUE | Linear arboricity: ALL 1023 graphs on 5 vertices satisfy la ≤ ⌈(Δ+1)/2⌉, exact partition search |
| 411 | 0.5 | CONTINUE | Toughness census n = 6 (27,449 connected graphs): max toughness of a non-Hamiltonian graph = 2/3; Petersen t = 4/3, non-Hamiltonian ✓ |
| 412 | 0.25 | PARK | Hamiltonian path found in all named vertex-transitive instances (Petersen, Q3, circulants, Kneser KG(6,2)) |
| 413 | 0.25 | PARK | Sheehan: exact Hamiltonian-cycle counts in 4-regular instances (156, 352, 66, …) — never exactly 1 |
| 414 | 0.5 | CONTINUE | Bondy: ALL 7588 dense (≥ n²/4) Hamiltonian graphs on 6 vertices are pancyclic or bipartite, 0 exceptions |
| 415 | 0.5 | CONTINUE | Moon–Moser: 207,027 (graph, k-subset) checks at n = 6, k ≤ κ — every k-subset on a common cycle, 0 violations |
| 416 | 0.25 | PARK | Min-leaf spanning tree, k = 2 shadow: 136 sampled 2-connected graphs, all have a Hamiltonian path |
| 417 | 0.25 | PARK | Bermond–Thomassen k = 3 shadow: circulant digraphs (outdegree 5) on 11 and 13 vertices contain 3 disjoint directed cycles |
| 424 | 0.25 | PARK | Kotzig: perfect 1-factorizations of K_{2n} found by exact backtracking for n ≤ 6 (open orders far beyond) |
| 427 | 0.25 | PARK | 31 series-parallel graphs by ≤ 5 compositions: exact s–t path packing (Menger shadow; coarse parameters not pinned by the entry) |
| 431 | 0 | KILL | Universal-graph record-beating construction search is research-scale optimisation, not an S-cost enumeration |
| 432 | 0.25 | PARK | Perfect-divisibility shadow (implemented definition) on ALL graphs on 5 vertices: 0 violations |
| 435 | 0.25 | PARK | Girão locality hunt: 3000 random graphs n = 9, 195 locally-alike pairs, max domination gap 1 |
| 443 | 0.5 | CONTINUE | Erdős matching s = 1: exact max ν ≤ 1 families (6,3) → 10, (7,3) → 15, both = star size |
| 445 | 0.25 | PARK | Antimagic: labellings found for all 728 connected graphs on 5 vertices (backtracking, node-capped) |
| 446 | 0.5 | CONTINUE | Prime labelling: ALL 235 trees on 11 vertices admit one (count = A000055 ✓) |
| 447 | 0.5 | CONTINUE | Harmonious labelling: ALL 106 trees on 10 vertices admit one (count = A000055 ✓) |
| 450 | 0.5 | CONTINUE | Cereceda shadow: exact recolouring diameters at k = d+2 — P8, C8, T8 all diameter 12, connectivity confirmed |
| 451 | 0 | KILL | Requires Regina normal-surface enumeration (unavailable, stdlib-only) |
| 455 | 0 | KILL | Requires knot tables + Kauffman polynomial (unavailable) |
| 456 | 0 | KILL | Requires HOMFLY / MFW bounds (unavailable) |
| 458 | 0 | KILL | Requires SnapPy triangulation search (unavailable) |
| 459 | 0 | KILL | Requires knot diagram data for the named knots (not in repo) |
| 460 | 0 | KILL | Requires Legendrian atlas / ruling-polynomial data (unavailable) |
| 462 | 0 | KILL | Requires knot diagram data for the named pairs (not in repo) |
| 464 | 0 | KILL | Requires SnapPy invariant suites (unavailable) |
| 465 | 0 | KILL | Requires ribbon/band search on named slice knots with knot data (not in repo) |
| 469 | 0 | KILL | Requires Regina benchmark harness (unavailable) |
| 479 | 0.25 | PARK | Heilbronn heuristic optima: n=5: 0.1896, n=6: 0.0962, n=7: 0.0697, n=8: 0.0364 (lower bounds only) |
| 481 | 0.25 | PARK | Big-line/big-clique grid shadow: observed (max collinear, max unit clique) pairs only (3,2), (4,2) |
| 483 | 0.25 | PARK | Gilbert–Pollak shadow: min numeric Steiner ratio over 200 4-point sets = 0.9095 > √3/2 = 0.8660 |
| 484 | 0.5 | CONTINUE | Sierksma: exact Tverberg counts (d=1,r=3) = 2 and (d=2,r=2) = 1 — both exactly the predicted minima |
| 488 | 0.25 | PARK | Rectilinear crossing: heuristic attains known values K5–K8 = 1, 3, 9, 19 (general-position drawings) |
| 489 | 0 | KILL | Order types at n = 12 are a frontier computation (2.3 × 10⁹ types at n = 11); no S-cost instance decides it |
| 490 | 0.5 | CONTINUE | Dürer: ALL 384 spanning-tree unfoldings of the cube are non-overlapping (exact lattice test) |
| 500 | 0.25 | PARK | Kalai 3^d shadow: cube and cross-polytope total face counts = 3^d exactly, d ≤ 5 |
| 528 | 0.25 | PARK | NIEP shadow (symmetric, n = 5): stochastic construction, residual SSE 0.170 (realizable-by-construction target) / 0.323 (probe) — inconclusive by construction |
| 529 | 0.25 | PARK | Max determinants: search attains recorded maxima 16, 48, 160, 576 at orders 4–7 (exact Bareiss determinants) |
| 531 | 0.25 | PARK | Matrix-semigroup shadow: 11 distinct products to length 6; zero product AAA found for the nilpotent pair (mortality instance, not the frontier) |
| 533 | 0.5 | CONTINUE | Ryser: no circulant Hadamard at orders 8–28 — non-square orders by the exact identity (Σa)² = n, n = 16 by complete pruned DFS |
| 555 | 0.25 | PARK | Square SAW counts to length 13 = A001412 ✓ (frontier precision not S) |
| 570 | 0.25 | PARK | FEI: exhaustive over all Boolean functions n ≤ 4 (65,804 with Inf > 0); max H/Inf = 3.402476 at the point-mass/AND-type function |
| 579 | 0.25 | PARK | Exact A(6,3) = 8, A(7,3) = 16 by MIS B&B — known table values, both above the GV bound (2.909, 4.414) |
| 594 | 0.25 | PARK | Monotone functions n = 4: all 168 Dedekind antichains; max Fourier weight above level 1 = 0.4219 |

## EBBI second looks (9 run, all FLAT)

| Entry | Kind | Second look | Result |
|---|---|---|---|
| 365 | max-uncertainty | polyominoes n ≤ 11 | 135268 at n = 11, A001168 ✓ |
| 366 | max-uncertainty | cubic SAW to length 10 | 8809878, A001349 ✓ |
| 367 | max-uncertainty | C(9,3,2) target 13 | 13 attained = recorded optimum |
| 368 | max-uncertainty | L(7,3,2,3) exact | min blocks = 4 |
| 413 | max-uncertainty | 12–14-vertex 4-regular instances | cycle counts 335, 769, 136, 112, 136 — never exactly 1 |
| 533 | max-uncertainty | orders to 32 | n = 32 also excluded (counting identity) |
| 424 | max-uncertainty | K₁₄ 1-factorization | found |
| 446 | uniform-random | trees n = 12 | all 551 trees (A000055 ✓) admit a prime labelling |
| 500 | uniform-random | d = 6 | cube and cross-polytope totals = 729 = 3⁶ ✓ |
| 570 | max-uncertainty | — | NOT RUN: n = 5 is 2^32 functions; logged, slot passed to 424 |

## Non-FLAT readings

None. Every reading in `pool/qs-results/qs-enum-b.jsonl` is FLAT.

## Corrections made during the run (evaluator development)

These were caught by the controls / known-value checks before the final run; the artefact numbers are all from the corrected final run.

- Hard-coded expected sequences corrected against independent recomputation: A001168 (fixed polyominoes, from n = 7: 760, 2725, 9910, 36446 — verified by an independent BFS set-expansion), A001349 (cubic SAW), A001412 (square SAW from n = 12: 324932, 881500 — verified by an independent iterative-stack enumeration), A061552 (1324-avoiders: 2762, 15793), A005965 (2-stack-sortable, not the large Schröder numbers), maximal determinant at order 4 (= 16, Hadamard bound attained).
- Tree canonicalisation: single-centroid AHU encoding is label-dependent for bicentral trees (even n); fixed with the sorted-pair-of-halves encoding. This changed entry 447's census from a duplicated 142 forms to the correct 106 trees (all still harmonious) and entry 446's n = 12 second look to the correct 551.
- Entry 414: first-pass cycle-spectrum code only saw cycles through vertex 0 and reported 590 spurious Bondy exceptions; fixed to subset-based spectra — final census is clean (Bondy's statement is a theorem at these sizes, so the exceptions were a certain bug signal).
- Entry 445: the first pass lacked a connectivity filter and "failed" 40 disconnected graphs (a K₂ component is trivially non-antimagic); with the filter, all 728 connected graphs on 5 vertices admit a labelling.
- Entry 488: the optimiser exploited collinear triples on the integer grid (degenerate drawings, undercounted crossings); general-position enforcement restored the known values 1, 3, 9, 19.
- Entry 490: cube-unfolding frame matrices for the ±x faces and the neighbour-direction transform (folded-frame vs placement rotation) corrected; final result 384/384 non-overlapping.
- Entry 533: naive DFS at order 24 was infeasible; replaced by the exact counting identity (Σa)² = n for non-square orders plus bound-pruned DFS at n = 16 — same verdicts, honestly derived.

## Outputs

- `artifacts/datasets/qs_enum_b.py` — the shared evaluator; `artifacts/datasets/qs-enum-b.json` — its full output.
- `pool/qs-results/qs-enum-b.jsonl` — 60 EC1 result lines.
- `pool/qs-results/qs-enum-b-verdicts.jsonl` — 60 verdict lines.
- `pool/qs-results/qs-enum-b-cost.csv` — 1 cost row (class S, $0).
- This artefact. No git commit (per instructions).
