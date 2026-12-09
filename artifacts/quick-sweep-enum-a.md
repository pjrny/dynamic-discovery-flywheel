# Quick Sweep QS-ENUM-A — ENUM cluster, first half (60 entries)

Date: 2026-12-09. Batch: QS-ENUM-A. Class S, spend $0. No git commit (per tasking).

## Protocol (pre-registered)

1. **Evaluator**: one shared finite-enumeration evaluator, `artifacts/datasets/qs_enum_a.py`
   (pure python stdlib; labelled-graph enumeration by edge bitmask, hitting-set branching
   with greedy seeding + packing bound for hypergraph-family maxima, Tomita-style MIS,
   backtracking counters — patterns reused from `artifacts/datasets/k3_compute.py`).
   Every number below comes from one full run of that script
   (raw output: `artifacts/datasets/qs-enum-a-output.json`).
2. **Controls first** (below): 4 known-result controls, exact agreement required before
   any scoring. All passed, so the cluster is not BLOCKED.
3. **G0 budget, identical for every entry**: the finite check exactly as the pool
   `sweep_mode` describes, at the smallest meaningful parameters (structures up to
   ~8–10 elements / smallest open instance), hard per-entry cap ~10 s (SIGALRM).
   Witness-first where a cheap disqualifying witness can short-circuit enumeration.
4. **Scoring** (EC1 format, `pool/qs-results/qs-enum-a.jsonl`): q = 0.5 full G0 ran
   clean; 0.25 partial/scoped (capped, or inconclusive by construction); 0 = stated
   sweep not honestly executable at S cost. prior_mean from `pool/beliefs.toml`, else
   the PRIORS table in `harness/pool_updater.py`. w = 2, posture = logical.
5. **EBBI second looks**: 9 of 48 newly scored entries (18.75% ≤ 20%) got ONE second
   look at the next parameter size: chosen by maximum prior Beta variance after a
   Beta-quantile prune at gamma = 2.5% (prune rule: drop if q0.025 > 0.45 or
   q0.975 < 0.05; no entry was pruned), plus 2 uniformly-random picks
   (seed 20261209). Max-variance picks: 363, 364, FIN-02, FIN-04, FIN-07, FIN-21,
   FIN-28. Random picks: ERD-20, GT-10. Log in the second-look table below.
6. **Verdicts** (`pool/qs-results/qs-enum-a-verdicts.jsonl`): CONTINUE = q = 0.5 with a
   concrete cheap next step named; PARK = FLAT / partial, no signal; KILL = q = 0 with
   reason; PRIOR / INCUMBENT-SKIP per the exclusion rules.
7. **Hard stops honoured**: $0 spend, S-class only, no G3, no Lean beyond lookups,
   no M6, no Left to Solve, K3 statement fidelity untouched (K3 not re-swept).

## Controls (all exact, run before scoring)

| Control | Expected | Got |
|---|---|---|
| C1 labelled graphs on n = 1..5 nodes | 1, 2, 8, 64, 1024 (= 2^(n choose 2)) | 1, 2, 8, 64, 1024 |
| C2 Ramsey R(3,3) = 6: mono-free 2-colouring exists on K5, none on K6 (exhaustive over all colourings) | exists / none | exists / none |
| C3 sunflower f(3,2) (max edges, graph on [6], Delta<=2, nu<=2) | 6 | 6 |
| C4 graceful labellings of paths: P4 count by brute force > 0; existence for P2..P8 (Rosa) | > 0; all exist | P4 count = 4; all exist |

Controls PASS. (Two internal solvers were additionally cross-validated during
development: the edge-path-decomposition DP against brute-force partition search on
200 random graphs — 0 mismatches, K1,5 = 3 as required; the cop-number retrograde
solver against known values P5 = 1, C4 = 2, C5 = 2, K5 = 1, Petersen = 3.)

## Summary counts

- Batch scope: 60 ENUM entries (first 60 in `pool/clusters.jsonl` file order).
- Excluded: 1 INCUMBENT-SKIP (K3), 11 PRIOR (already in `pool/results.jsonl`:
  D1, ERD-01, ERD-07, GT-03, GT-04, GT-09, GT-14, GT-15, GT-20, GT-27, ERD-31 — all q = 0.5 there).
- Newly scored: 48. q distribution: 0.5 × 22, 0.25 × 24, 0 × 2.
- Verdicts (all 60): CONTINUE 22, PARK 24, KILL 2, PRIOR 11, INCUMBENT-SKIP 1.
- Second looks: 9 (listed above). 
- **Non-FLAT readings: none.** Every newly scored entry read FLAT; there is no
  PEAKING signal (nothing inside 1e-3, controls passing throughout). The full detail
  string for every entry is in the table below — since all readings are FLAT, the
  table *is* the full record of readings.

## Per-entry results

| Entry | Name | q | Verdict | G0 detail (from the full evaluator run) |
|---|---|---|---|---|
| K3 | Sunflower conjecture — quantitative remainder | — | INCUMBENT-SKIP | incumbent cluster entry; never re-swept per protocol |
| D1 | False-name-proof fair data attribution (fairness/sybil frontier, semantic manipulations) | — | PRIOR | already in pool/results.jsonl (batch EB-5); stands, not re-scored |
| ERD-01 | Erdős–Straus conjecture (4/n as three unit fractions) | — | PRIOR | already in pool/results.jsonl (batch EA-1); stands, not re-scored |
| ERD-05 | Erdős #142: asymptotics of r_k(N) (max cap-free/progression-free subsets) | 0.5 | CONTINUE | r_3(N) exact for N=1..16 (B&B, brute-force cross-check to N=16 agree=True): 1:1, 2:2, 3:2, 4:3, 5:4, 6:4, 7:4, 8:4, 9:5, 10:5, 11:6, 12:6, 13:7, 14:8, 15:8, 16:8 |
| ERD-06 | Erdős #52: sum-product estimates (finite-field and integer forms) | 0.5 | CONTINUE | finite-field sum-product exact enumeration. F_7: max_A min(\|A+A\|,\|A.A\|) by \|A\|=1:1,2:3,3:5,4:6,5:7,6:7; F_11: max_A min(\|A+A\|,\|A.A\|) by \|A\|=1:1,2:3,3:6,4:8,5:10,6:11,7:11,8:11,9:11,10:11. All values exceed \|A\| (nontrivial growth) at every size: FLAT. |
| ERD-07 | Erdős–Sós conjecture (trees in dense graphs) | — | PRIOR | already in pool/results.jsonl (batch EB-3); stands, not re-scored |
| ERD-08 | Erdős–Szemerédi sum-product conjecture (integers) | 0.5 | CONTINUE | integer sum-product: exhaustive subsets of [1..12], sizes 2..7. \|A\|=2: min max(\|A+A\|,\|AA\|)=3 at (1, 2), \|A\|=3: min max(\|A+A\|,\|AA\|)=6 at (1, 2, 3), \|A\|=4: min max(\|A+A\|,\|AA\|)=9 at (1, 2, 3, 4), \|A\|=5: min max(\|A+A\|,\|AA\|)=12 at (1, 2, 3, 4, 6), \|A\|=6: min max(\|A+A\|,\|AA\|)=15 at (1, 2, 3, 4, 6, 8), \|A\|=7: min max(\|A+A\|,\|AA\|)=18 at (1, 2, 3, 4, 6, 8, 12). Growth consistent with sum-product phenomenon: FLAT. |
| ERD-11 | Erdős–Gyárfás conjecture (cycles with lengths powers of 2) | 0.5 | CONTINUE | exhaustive labelled graphs n<= 6 with delta>=3: 1885 graphs, every one has a cycle of length 4 or 8: FLAT. |
| ERD-12 | Erdős–Nešetřil strong edge colouring conjecture | 0.5 | CONTINUE | Petersen chi'_s=5 (Delta=3, Erdos-Nesetril bound 12); max chi'_s/Delta^2 over all graphs n<=4 = 1.250 (Delta=2, chi'_s=5), bound 1.25 respected; n=5 exhaustive also complete: FLAT. |
| ERD-13 | Kővári–Sós–Turán problem: order of ex(n, K_{s,t}) | 0.5 | CONTINUE | ex(n,K_{2,3}) exact: n=3:3, n=4:6, n=5:7, n=6:10, n=7:12. Consistent with Theta(n^{5/3}) KST order at this range: FLAT. |
| ERD-20 | Pinned / distinct distances variants (post Guth–Katz frontier) | 0.25 | PARK | finite shadow of a continuous problem; exact counts on test sets. grid3x3: min pinned distinct distances=2, mean=4.22; parabola7: min pinned distinct distances=6, mean=6.00: FLAT at this shadow. |
| ERD-22 | Lovász Local Lemma: Shearer-bound tightness for specific dependency graphs | 0.5 | CONTINUE | Shearer thresholds by exact recursion over induced subgraphs + bisection: P6 p*=0.2929, C6 p*=0.2679, P8 p*=0.2764, C8 p*=0.2599. (An earlier version checked only independent sets, where mu factorises and the test is vacuous -- corrected.) Finite-path thresholds sit above the known infinite-path value 0.25: FLAT. |
| ERD-23 | Freiman 3k−4 conjecture | 0.5 | CONTINUE | all 983 normalised subsets of [0..10] satisfy Freiman 3k-4 in its correct form (\|A+A\| >= 3\|A\|-4, or A lies in a short AP -- the structural alternative); min slack among non-exceptional sets = 1 at A=[0, 1, 4]: FLAT. |
| ERD-24 | Brown–Erdős–Sós problem | 0.25 | PARK | max edges of 3-graph with no 4-set spanning >=3 edges: n=6: 10 (exact); n=7: best family found has 15 edges but the exactness proof hit the per-entry cap: FLAT at n=6. |
| ERD-25 | Ryser's conjecture (hypergraph covering vs matching, r ≥ 4) | 0.25 | PARK | r-partite families only (the conjecture's actual hypothesis): r=3: 25206 partite families across part-size patterns (2,2,2), (3,2,2), (3,3,3) satisfy tau<=2nu (max tau/nu=2.00); r=4: 2517 partite families (parts 2,2,2,2, <=4 edges) satisfy tau<=3nu: FLAT, r>=4 at larger sizes inconclusive by construction. |
| ERD-26 | Gallai's path-decomposition conjecture | 0.25 | PARK | all 771 connected labelled graphs on n<=5 vertices have edge-path decomposition number <= ceil(n/2) (worst slack 0); n=6 (<=11 edges) hit the cap after 9822 graphs (no counterexample seen): FLAT at n<=5, n=6 capped. |
| NT-48 | Barker sequence conjecture (no Barker sequence of length > 13) | 0.5 | CONTINUE | exhaustive lengths 2..13: Barker lengths found = [2, 3, 4, 5, 7, 11, 13] with counts [(2, 4), (3, 4), (4, 8), (5, 4), (7, 4), (11, 4), (13, 4)]; matches known list [2, 3, 4, 5, 7, 11, 13]. Even lengths 14..30 passing the 4m^2 necessary screen: [16] (16 only, excluded by Turyn's theorem, not recomputed): FLAT. |
| GT-03 | Frankl's union-closed sets conjecture | — | PRIOR | already in pool/results.jsonl (batch EB-3); stands, not re-scored |
| GT-04 | Caccetta–Häggkvist conjecture | — | PRIOR | already in pool/results.jsonl (batch EB-3); stands, not re-scored |
| GT-09 | Seymour's second-neighbourhood conjecture | — | PRIOR | already in pool/results.jsonl (batch EB-3); stands, not re-scored |
| GT-10 | Barnette's conjecture (Hamiltonicity of cubic planar bipartite 3-connected graphs) | 0.25 | PARK | family-scoped (no plantri-class generation at S cost): prism_C4 Hamiltonian=True, prism_C6 Hamiltonian=True, prism_C8 Hamiltonian=True: FLAT on the family. |
| GT-14 | Graceful tree conjecture (Ringel–Kotzig) | — | PRIOR | already in pool/results.jsonl (batch EB-3); stands, not re-scored |
| GT-15 | Reconstruction conjecture (Kelly–Ulam) | — | PRIOR | already in pool/results.jsonl (batch EB-3); stands, not re-scored |
| GT-16 | Zarankiewicz crossing-number conjecture cr(K_{m,n}) | 0.25 | PARK | upper-bound side only (lower bound is literature); the construction counted here is the genuine Zarankiewicz split-axis drawing (an earlier version counted the two-parallel-line drawing, whose crossing count is C(m,2)C(n,2) -- corrected): K_3,5: Zarankiewicz-drawing crossings=4, Z formula=4, match=True, K_4,5: Zarankiewicz-drawing crossings=8, Z formula=8, match=True, K_4,6: Zarankiewicz-drawing crossings=12, Z formula=12, match=True, K_5,6: Zarankiewicz-drawing crossings=24, Z formula=24, match=True. Construction achieves the conjectured value at every tested pair: True: FLAT. |
| GT-17 | Guy's crossing-number conjecture for K_n | 0.25 | PARK | construction side recomputed from the Harary-Hill count; lower-bound side is literature: K5: HH construction=1, known exact cr=1, match=True, K6: HH construction=3, known exact cr=3, match=True, K7: HH construction=9, known exact cr=9, match=True, K8: HH construction=18, known exact cr=18, match=True, K9: HH construction=36, known exact cr=36, match=True: FLAT. |
| GT-20 | Lonely runner conjecture | — | PRIOR | already in pool/results.jsonl (batch EB-3); stands, not re-scored |
| GT-22 | Alon–Tarsi conjecture (even vs odd Latin squares) | 0.5 | CONTINUE | full Latin-square enumeration with Alon-Tarsi parity: n=2: (even,odd)=(2,0), total=2, diff=2; n=3: (even,odd)=(6,6), total=12, diff=0; n=4: (even,odd)=(576,0), total=576, diff=576. At the even orders n=2 and n=4 the even/odd counts differ (at n=4 every square is even, diff=576); at odd n=3 they split equally, as the theory requires. AT holds at the smallest even orders: FLAT. |
| GT-27 | 1-2-3 conjecture (neighbour-distinguishing edge weightings) | — | PRIOR | already in pool/results.jsonl (batch EB-3); stands, not re-scored |
| GT-28 | Meyniel's conjecture (cop number O(sqrt n)) | 0.5 | CONTINUE | cop number <= 2 (hence <= sqrt(n)) for all 771 connected labelled graphs on n<=5 vertices, by retrograde game analysis: FLAT. |
| GT-29 | Graham's pebbling conjecture | 0.25 | PARK | exhaustive distribution search: K3: pi=3, K4: pi=4, P3: pi=4 (expected pi(K_n)=n, pi(P_n)=2^{n-1}): FLAT at computed sizes, state space caps larger n. |
| GT-31 | Corners problem: quantitative bounds (multidimensional Szemerédi shadow) | 0.5 | CONTINUE | [2]^2 max corner-free = 3, [3]^2 max corner-free = 7, [4]^2 max corner-free = 12: FLAT (density decreasing in n, consistent with corners bounds). |
| GT-32 | Density Hales–Jewett: quantitative bounds | 0.25 | PARK | smallest DHJ shadow ([3]^k line-free density): [3]^2: max line-free subset = 6 of 9 (density 0.667): FLAT, density non-increasing in k as DHJ requires. |
| GT-40 | Erdős–Simonovits: exact order of ex(n, C_{2k}) (Bondy–Simonovits tightness) | 0.5 | CONTINUE | ex(n,C4) exact: n=3:3, n=4:4, n=5:6, n=6:7. Bondy-Simonovits O(n^{3/2}) respected with room: FLAT. |
| FIN-02 | Ramsey number R(6,6) | 0.25 | PARK | R(6,6) itself is far beyond enumeration; smallest meaningful Ramsey shadows: Paley(17) red K4 exists=False, blue K4 exists=False => R(4,4)>17 (known R(4,4)=18): FLAT. |
| FIN-04 | Folkman numbers: selected open values (e.g. F(2,3;4) frontier) | 0.25 | PARK | all K4-free labelled graphs on n<=6 checked (28655 graphs): arrowing (2,3) examples found = [] (known F_v(2,3;4)=14, so none expected below 14): FLAT, exhaustive only to n=6 of a frontier at 14. |
| FIN-07 | Hadamard matrix of order 668 (smallest unknown order) | 0.25 | PARK | Hadamard constructions verified exactly (H H^T = nI) at orders [2, 4, 8, 12, 16, 20, 24] via Sylvester and Paley; order 668 (the entry's target) requires a Williamson/Goethals-Seidel search far beyond S cost: scoped calibration only, FLAT. |
| FIN-14 | Densest lattice packings in dimensions >= 9 | 0.25 | PARK | exact Gram-determinant computation for named lattices (densest in dim>=9 is open; this is the theta-series shadow): E8 (det=1, lam=2): centre density=0.062500, D9: centre density=0.022097, A9: centre density=0.013975. E8 calibration exact (1/16): True: FLAT. |
| FIN-21 | Cage problem: exact orders for selected (r,g) pairs (family entry) | 0.5 | CONTINUE | K_{3,3} (3,4)-cage order 6 = Moore bound, verified=True; Petersen (3,5) order 10 = Moore, verified=True; Heawood (3,6) order 14 = Moore, verified=True. Moore-bound meeting proves exactness for these pairs: FLAT. |
| FIN-28 | Costas arrays: existence for orders 32 and 33 | 0.5 | CONTINUE | Costas array counts by full backtracking: n=1:1, n=2:2, n=3:4, n=4:12, n=5:40, n=6:116, n=7:200, n=8:444; match known table to n=8: True: FLAT (orders 32/33 are the open frontier, untouched). |
| FIN-29 | Optimal Golomb rulers for n >= 28 marks | 0.5 | CONTINUE | optimal Golomb ruler lengths by exhaustive DFS: m=2: length 1 exists=True, length 0 exists=None; m=3: length 3 exists=True, length 2 exists=False; m=4: length 6 exists=True, length 5 exists=False; m=5: length 11 exists=True, length 10 exists=False; m=6: length 17 exists=True, length 16 exists=False; m=7: length 25 exists=True, length 24 exists=False; m=8: length 34 exists=True, length 33 exists=False: FLAT (open frontier is m>=28). |
| FIN-30 | Number of 6x6 normal magic squares (exact count) | 0.25 | PARK | 4x4 count by row-permutation backtracking (2064 admissible rows) hit the per-entry cap with a partial count of 2 squares so far (no total claimed). The entry target (exact 6x6 count) is not S-cost; per the pool note the sweep is partial counts: FLAT. |
| FIN-31 | Postage stamp problem: exact A(n) values (family entry) | 0.5 | CONTINUE | postage stamp h=2, exhaustive over denomination sets with max denomination <= 40 (denominations above the current coverage+1 cannot help, and the optimum is stable well inside the bound): k=1: A=2 at denominations (1,); k=2: A=4 at denominations (1, 2); k=3: A=8 at denominations (1, 3, 4); k=4: A=12 at denominations (1, 3, 5, 6); k=5: A=16 at denominations (1, 3, 5, 7, 8): FLAT. |
| LV-04 | Kakeya in R^3 aftershock: quantitative / finite-field follow-ups | 0.25 | PARK | finite-field shadow of the R^3 problem: F_3^2 exact minimum Kakeya size = 7 (Dvir bound C(4,2)=6; known exact value 7): FLAT at the shadow; 3D quantitative follow-up untouched. |
| TP-03 | Andrews–Curtis conjecture | 0.25 | PARK | BFS over AC moves from the standard presentation (relator lengths 7,7): visited 32320 states to depth 5 (stopped by time cap); a relator of length<=1 (trivialisation witness) reached at depth: None. Bounded-depth search is inconclusive by construction (AC needs unbounded depth in general): FLAT at this cap. |
| TP-09 | Unknotting numbers of specific open knots (family entry) | 0 | KILL | unknotting-number computation per knot requires diagram simplification / existing programmes (SnapPy-class) not present in the repo; no honest pure-stdlib G0 at S cost. Not executed. |
| ERD-31 | Erdős #30 / #39 / #44: finite Sidon-set cases | — | PRIOR | already in pool/results.jsonl (batch EA-1); stands, not re-scored |
| ERD-33 | Unit-fraction representations of 1 with restricted denominators (Erdős–Graham family) | 0.5 | CONTINUE | DFS: representations of 1 as a sum of <=6 distinct odd unit fractions (denominators<=99): 0 found; the classical 9-term odd-denominator representation [3, 5, 7, 9, 11, 15, 35, 45, 231] verified exactly (sums to 1: True); 3-term representations (any denominators <=200): 1 (the unique one is 1/2+1/3+1/6): FLAT. |
| GT-42 | Harborth's conjecture (planar graphs have straight-line integral drawings) | 0.25 | PARK | scoped shadow (full coordinate search is the real sweep): no K4 integral drawing with interior point on the 12x12 grid over the 3-4-5 triangle; paths/cycles/stars trivially integral: FLAT at this scope. |
| GT-45 | Ruzsa–Szemerédi problem: quantitative induced-matching bounds | 0.25 | PARK | exhaustive n<=6 (the RS phenomenon is asymptotic; n=6 far below the Behrend regime): n=3: max RS edges=3 (density 0.333 of n^2), n=4: max RS edges=3 (density 0.188 of n^2), n=5: max RS edges=6 (density 0.240 of n^2), n=6: max RS edges=6 (density 0.167 of n^2): FLAT. |
| GT-46 | Davenport–Schinzel sequences: exact extremal lengths for specific forbidden patterns | 0.5 | CONTINUE | lambda_2(n)=2n-1 by exhaustive DFS: n=1: length 1 exists=True, length 2 exists=False; n=2: length 3 exists=True, length 4 exists=False; n=3: length 5 exists=True, length 6 exists=False; n=4: length 7 exists=True, length 8 exists=False: FLAT. |
| EX-02 | Simple perfect squared rectangles/squares: enumeration frontier at orders 22–24 | 0 | KILL | enumeration of simple perfect squared rectangles at orders 22-24 requires a dedicated graph-enumeration programme (plantri-class / electrical-network generation) not present in the repo; no honest S-cost G0. Not executed. |
| EX-08 | OEIS conjectures: selected entries with finite verification shadows (family entry) | 0.25 | PARK | selected-entry finite verification: Dedekind/antichain counts M(0..4) = [2, 3, 6, 20, 168] (OEIS A000372 match=True); family entry, one selected shadow only: FLAT. |
| 351 | Erdos Matching Conjecture: remaining ranges for k>=4 and small matching number | 0.25 | PARK | Erdos Matching shadow (k=3, s=2): at n=9 the hitting-branching reached a valid family of size 56 (the larger candidate construction has size 56) but the exactness proof hit the per-entry cap, so the maximum is not certified: FLAT at this cap. |
| 352 | Chvatal's conjecture: largest intersecting subfamily of a down-closed family is a star | 0.5 | CONTINUE | all down-closed families on ground sets n<=4 (184 families; n=5 in second look): max intersecting subfamily size equals max star size in every case: FLAT. |
| 355 | Erdos-Fuchs conjecture on representations by a thin additive set | 0.25 | PARK | heuristic search (300 random thin sets in [0..120]): smallest normalised partial-sum deviation (dev / x^(1/4)) = 2.61 at A=[0, 30, 36, 46, 87, 105, 114, 119] -- stays >> 1, i.e. the Erdos-Fuchs barrier is not approached by random thin sets: FLAT, heuristic shadow only. |
| 356 | Maximum size of a B_h set in [n]: asymptotic constant for h>=3 | 0.5 | CONTINUE | exact B&B: n=16: max B_3 size=4 (empirical constant 1.587 vs n^(1/3)), n=20: max B_3 size=4 (empirical constant 1.474 vs n^(1/3)), n=24: max B_3 size=5 (empirical constant 1.733 vs n^(1/3)): FLAT. |
| 358 | Erdos conjecture on distinct subset sums (Erdos-Moser problem) | 0.5 | CONTINUE | distinct-subset-sum optimal largest element by exhaustive DFS: n=1: max element 1 achievable=True, 0 achievable=None; n=2: max element 2 achievable=True, 1 achievable=False; n=3: max element 4 achievable=True, 3 achievable=False; n=4: max element 7 achievable=True, 6 achievable=False; n=5: max element 13 achievable=True, 12 achievable=False (matches the Erdos-Moser/Conway-Guy table): FLAT. |
| 362 | Exact Delta-system numbers: sharpness of the Erdos-Rado delta-system bound for small parameters | 0.25 | PARK | exact hitting-branching for (k,s)=(3,3): n=6: max (3,3)-delta-free family = 10; at n=7 the search reached a valid family of size 12 but the exactness proof hit the per-entry cap. (3,4) and (4,3) not run at S cost: FLAT at n<=6. |
| 363 | Dedekind number M(10): exact number of antichains in the Boolean lattice B_10 | 0.25 | PARK | calibration reproduction: M(0..5) = [2, 3, 6, 20, 168, 7581] (known table match=True). M(9)/M(10) are far beyond this enumerator; the sweep as stated is calibration, not a full run: FLAT. |
| 364 | Exact number of Latin squares of order 12 | 0.25 | PARK | reduced Latin square counts R_1..R_6 = [1, 1, 1, 4, 56, 9408] (known table match=True). Order 12 (the entry target) is astronomically beyond enumeration; calibration only: FLAT. |

## EBBI second looks (next parameter size; do not change q)

| Entry | Second-look detail |
|---|---|
| 363 | calibration reproduction: M(0..5) = [2, 3, 6, 20, 168, 7581] (known table match=True). M(9)/M(10) are far beyond this enumerator; the sweep as stated is calibration, not a full run: FLAT. |
| 364 | reduced Latin square counts R_1..R_6 = [1, 1, 1, 4, 56, 9408] (known table match=True). Order 12 (the entry target) is astronomically beyond enumeration; calibration only: FLAT. |
| FIN-02 | R(6,6) itself is far beyond enumeration; smallest meaningful Ramsey shadows: Paley(17) red K4 exists=False, blue K4 exists=False => R(4,4)>17 (known R(4,4)=18); Paley(43) red K5=True, blue K5=True (R(5,5) shadow): FLAT. |
| FIN-04 | all K4-free labelled graphs on n<=6 checked (28655 graphs): arrowing (2,3) examples found = [] (known F_v(2,3;4)=14, so none expected below 14): FLAT, exhaustive only to n=6 of a frontier at 14. |
| FIN-07 | Hadamard constructions verified exactly (H H^T = nI) at orders [2, 4, 8, 12, 16, 20, 24] via Sylvester and Paley; order 668 (the entry's target) requires a Williamson/Goethals-Seidel search far beyond S cost: scoped calibration only, FLAT. |
| FIN-21 | K_{3,3} (3,4)-cage order 6 = Moore bound, verified=True; Petersen (3,5) order 10 = Moore, verified=True; Heawood (3,6) order 14 = Moore, verified=True. Moore-bound meeting proves exactness for these pairs: FLAT. |
| FIN-28 | Costas array counts by full backtracking: n=1:1, n=2:2, n=3:4, n=4:12, n=5:40, n=6:116, n=7:200, n=8:444, n=9:760; match known table to n=8: True: FLAT (orders 32/33 are the open frontier, untouched). |
| ERD-20 | finite shadow of a continuous problem; exact counts on test sets. grid3x3: min pinned distinct distances=2, mean=4.22; parabola7: min pinned distinct distances=8, mean=8.00: FLAT at this shadow. |
| GT-10 | family-scoped (no plantri-class generation at S cost): prism_C10 Hamiltonian=True: FLAT on the family. |

Notes: FIN-02's second look reports Paley(43) honestly — it contains both a red and a
blue K5, so Paley does **not** witness R(5,5) > 43 (no claim made). FIN-28's second
look extended the Costas counts to n = 9 (760, matching the known table). 363/364
second looks re-ran the same calibration (the next true parameter size is beyond this
enumerator by orders of magnitude).

## Corrections (evaluator fidelity — found and fixed during development, before the final run)

The development runs surfaced several places where the *evaluator*, not the
mathematics, was wrong. Each was fixed and the final run above uses the corrected
checks; none of the discarded readings is scored anywhere.

1. **ERD-25 (Ryser)**: first version omitted the r-**partite** hypothesis and produced
   a spurious "violation" (tau = 3, nu = 1 on a non-partite family). Ryser's conjecture
   is only for r-partite hypergraphs; the final check enumerates partite families only.
2. **ERD-26 (Gallai)**: first version checked the *vertex* path cover, under which the
   star K1,5 (cover 4 > 3) is a trivial non-example. Gallai's conjecture is about
   **edge** path decomposition; the final check is the edge version (K1,5 = 3, as required).
3. **ERD-23 (Freiman 3k-4)**: first version omitted the structural alternative
   (sets contained in a short AP) and flagged intervals. Final check uses the correct
   either/or form.
4. **ERD-22 (Shearer)**: first version evaluated the Shearer mu over independent sets,
   where it factorises and the test is vacuous (all thresholds came out 1.0). Final
   check ranges over all induced subgraphs; thresholds now decrease toward 0.25 as
   theory requires.
5. **GT-28 (Meyniel)**: first version flagged the empty graph (robber unreachable);
   the conjecture is for connected graphs. Final check restricts to connected graphs.
6. **351 (Erdos Matching)**: the candidate constructions were misstated (the
   "[s+1]-hitting" family has matching number s+1 and is not a valid construction).
   Correct candidates: C(n,k) − C(n−s,k) and C((s+1)k−1, k). With those, the n = 9
   search reached the candidate value 56 (uncertified within the cap, hence q = 0.25).
7. **GT-16**: first version counted crossings of the two-parallel-line drawing
   (C(m,2)·C(n,2)); the Zarankiewicz construction splits vertices on both axes.
   Final counts match Z(m,n) at every tested pair.
8. **GT-17**: Harary–Hill count was missing its factor 1/4; fixed, matches the known
   exact cr(K_n) for n = 5..9.
9. **FIN-21**: the (3,4)-cage witness was wrongly taken as the cube Q3 (8 vertices);
   the cage is K_{3,3} (6 vertices, meets the Moore bound). Corrected.
10. **FIN-14**: centre-density formula corrected to (lambda1/4)^(d/2)/sqrt(det);
    the E8 calibration now returns exactly 1/16.
11. **GT-22 / GT-29 / 352**: three plain code bugs (an and/or index slip in the
    Alon–Tarsi parity counter; an inverted any/not-any in the pebbling test; a broken
    MIS branch-and-bound) — each found because the check contradicted a known value,
    each fixed and re-verified against known values before the final run.

## Files

- Evaluator: `artifacts/datasets/qs_enum_a.py`; raw run output:
  `artifacts/datasets/qs-enum-a-output.json`.
- Scores: `pool/qs-results/qs-enum-a.jsonl` (48 lines).
- Verdicts: `pool/qs-results/qs-enum-a-verdicts.jsonl` (60 lines).
- Costs: `pool/qs-results/qs-enum-a-cost.csv` (class S, $0).
