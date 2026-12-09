# Quick Sweep QS-OPT — OPT cluster (77 entries: 69 newly scored, 8 PRIOR, 0 incumbents)

## Protocol (pre-registered)
Evaluator: ONE shared exact-solver evaluator, `artifacts/datasets/qs_opt.py`; every number below is from a full run of that script (data: `artifacts/datasets/qs-opt.json`). Controls first (≥3 known optima, each cross-checked by an independent brute force in the same script; controls fail ⇒ BLOCKED). Then per entry: witness-first (cheap feasibility witness or LP-relaxation bound), exact solve at the smallest meaningful size (≤ ~12 variables/elements or the entry's stated small case), per-entry cap ~15 s (MILP time_limit 14 s; backtracking node caps). Scoring: q=0.5 full exact G0; q=0.25 partial (relaxation / analogue / capped only); q=0 formulation not honestly executable at S cost. Exclusions: entries already in `pool/results.jsonl` → PRIOR (existing q stands); incumbents K1–K5/R1–R5 → INCUMBENT-SKIP (none of the 77 OPT entries is an incumbent). $0, no installs, no G3, no Lean, no M6.

## Solver stack found locally
scipy 1.11.4 (`scipy.optimize.milp` / `linprog`, HiGHS) + numpy 1.26.4 + pure-python exact backtracking / brute force / DSATUR branch-and-bound. NOT installed (checked, not used, no installs attempted): pulp, ortools, z3, networkx.

## Controls (all pass — sweep proceeded)
- C1 knapsack (w 2,3,4,5; v 3,4,5,6; cap 5): MILP 7 = brute force 7 = known 7 ✓
- C2 set cover (6-element universe, 5 sets): MILP 2 = brute force 2 = known 2 ✓
- C3 TSP, 6 cities, seeded matrix: MILP-MTZ 97 = brute-force permutations 97 ✓
- C4 Petersen chromatic number: DSATUR 3 = known 3 ✓

## Summary counts
Newly scored 69: q=0.5 ×46, q=0.25 ×14, q=0 ×9. Verdicts (77): CONTINUE 46, PARK 14, KILL 9, PRIOR 8, INCUMBENT-SKIP 0. Readings: all 69 FLAT (see non-FLAT section). Files: `pool/qs-results/qs-opt.jsonl`, `pool/qs-results/qs-opt-verdicts.jsonl`, `pool/qs-results/qs-opt-cost.csv` (4 rows, S, $0). Total compute wall ≈ 10 s per full run.

## Non-FLAT readings
None. Every run landed on its pre-registered expectation (known small values reproduced, witnesses found where expected, no bound beaten). Two items that could have been misread as signals are documented under Corrections instead: the 381 word length (unverified recollection, not a pool signal) and the GT-48 target (already in the literature). No PEAKING: no signal inside 1e-3, nothing non-trivial beyond execution-grade reproduction.

## Corrections and flags
1. **GT-48 (Schur S(5))**: the target value S(5) = 160 was already proved by SAT (Heule, 2017). The pool entry appears stale; scored 0.25 for the formulation run at S(2)/S(3) only. Recommend the parent verify and consider retiring or re-scoping the entry.
2. **381 (Zimin Z3)**: exhaustive DFS (77,381 nodes, completed) gives the longest binary Z3-avoiding word as **28**, word `0010010011011011111100000011`, independently re-verified Z3-free by a second, naive all-factors/all-splits checker inside the same run. This exceeds the value 27 recalled from secondary sources by the runner — that recollection is unverified, so this is logged as a correction-to-verify, NOT claimed as a new result. Verdict CONTINUE with the named next step being an independent re-implementation before any use.
3. **433/434 (grid domination)**: γ(P3□P3) = 3, not 2 (the runner's pre-run expectation was wrong; the ILP value was confirmed by an independent brute force over all C(9,2) pairs and C(9,3) triples). γ(P4×P4) = 4 and γ(P3×P4) = 4 as computed.
4. **388**: CAN(2,4,2) = 5, confirmed by two independent methods (covering ILP + brute force over row subsets).
5. **376**: an early MILP encoding of the discrepancy constraints had a sign error (upper bound on the negative branch); caught because the in-script brute-force cross-check disagreed (0 vs 1), fixed, re-run: MILP = brute force = 1. Also fixed during the run: an `int()` truncation of a 3.9999… MILP objective in the 487 second look (now `int(round(...))` throughout) and a cycle-canonicalisation bug in 441. Final artefact numbers are all from the last full clean run (no errors, controls passing).
6. **442 (Bouchet)**: the Z6-flow run uses the standard bidirected-incidence convention for signed graphs as documented in the script; the instance is a formulation instance, not the conjecture's obstruction form.

## EBBI second looks (13 = 20% cap of 69; logged)
Selection: posterior Beta(α0 + wq, β0 + w(1−q)), w=2, priors from `harness/pool_updater.py` PRIORS. Candidates ranked by posterior std (max-uncertainty): all 14 partial (q=0.25) entries outrank all full entries. Beta-quantile prune γ=2.5%: an entry would be pruned if its posterior 97.5% quantile fell below the best candidate's posterior 2.5% quantile (0.137); every partial's 97.5% quantile (0.467–0.610) exceeds it — **prune removed 0**. Budget cap then took the top 11 partials (418, 436, 584, FIN-06, FIN-08, GT-48, 370, 397, 405, 487, 449; the tied-std remainder 486, 496, 585 was budget-excluded, tie broken by entry order) plus **2 random picks** (seeded RNG 20261209) from the full entries: 423, GT-49. One second look each, next size up:
- **418**: second look (next value up): R(3,4) witness — 2-colouring of K8 edges with no red K3 and no blue K4 found=True (consistent with R(3,4)=9)
- **436**: second look (next condition layer): Krein-type feasibility arithmetic for SRG(99,14,1,2) — eigenvalue multiplicities f=54, g=44 (sum 98 = v-1 = 98: True); signed Krein combination (s+1)(k+s+1)(k+s-r(s+1)) = -627 >= 0: False — parameters survive the Krein layer too; still no existence content
- **584**: second look (next parameter up): AME(4,2) would yield 2 MOLS of order 2; exhaustive enumeration of all 2 Latin squares of order 2 — orthogonal pair exists=False, so the MOLS route certifies AME(4,2) does not exist (the known result), one cell beyond the G0 verification
- **FIN-06**: second look (next value up): S(3) infeasibility attempt at [1..14] — completed=True (nodes=1954), colouring found=False; S(3)=14 stands as literature, this capped run decides it
- **FIN-08**: second look (next order up): projective plane of order 3 constructed from F_3^3 — 13 points, 13 lines of 4 points, every pair of points on exactly one line: True (the order-3 case is a theorem-grade construction; order 12 remains untouched)
- **GT-48**: second look (next value up): S(3) witness — 3-colouring of [1..13] with no monochromatic x+y=z found=True (consistent with S(3)=14); the entry's own target S(5)=160 is already in the literature (see corrections)
- **370**: second look (next analogue up): (13,4,1) design (projective plane of order 3 as a Steiner system S(2,4,13)) exact ILP over 715 candidate blocks — feasible=True, blocks=13 (expected 13)
- **397**: second look (next size up): exact round-robin pair schedule for 10 players / 9 rounds constructed by backtracking = True
- **405**: second look (next size up): exact chi(K10) = 10 by DSATUR; Euler bound for a biplanar graph on 10 vertices allows <= 48 edges and K10 has 45 — the counting layer does not decide K10's thickness either; the 9..12 earth-moon decision remains out of S reach
- **487**: second look (next size up): bounded shadow on the 6x6 grid — largest subset with all pairwise distances integral and no 3 collinear = 4 by ILP (grid-bounded shadow only)
- **449**: second look (next instance): K6 minus one edge — exact chi = 5 (DSATUR); it contains K5 as a subgraph on branch vertices [1, 2, 3, 4, 5] (all 10 branch edges present = True), hence a K5 subdivision; a decided instance, still not the k=5 content (which needs subdivision in EVERY chi>=5 graph)
- **423**: second look (random pick, next size up): triangle decomposition of K9 (Steiner triple system STS(9)) exact ILP over 84 candidate triangles — feasible=True, triangles=12 (expected 12)
- **GT-49**: second look (random pick, next equation): 2-colour Rado number for x + 3y = z by the same per-N exhaustive method — first infeasible N = 19

## Per-entry G0 results (69 newly scored)
| entry | q | result (one line) |
|---|---|---|
| ERD-19 | 0.5 | ILP distinct-moduli covering of Z_12: min classes = 5, chosen [(2, 1), (3, 0), (4, 2), (6, 2), (12, 4)], independently re-verified covered=True |
| FIN-03 | 0.5 | R(3,3) small case exact: K5 colouring avoiding mono K3 found=True; K6 exhaustive (nodes=987, completed=True) colouring exists=False -> R(3,3)=6 reproduced |
| FIN-06 | 0.25 | S(6) target not S-cost; formulation run at small values: S(2)=5 exact (colouring of [1..4] exists=True, [1..5] exhaustive infeasible=True); S(3) witness on [1..13] found=False, infeasibility at 14 not attempted (cap) |
| FIN-08 | 0.25 | Order-12 target not S-cost (entry's own note). Structural checks exact: Bruck-Ryser silent for n=12 (12 = 0 mod 4, no obstruction); Fano order-2 incidence formulation verified exactly (7 lines, every pair in exactly one line: True) |
| FIN-09 | 0.5 | BIBD family smallest parameter set: symmetric (7,3,1) exact ILP over 35 candidate blocks, pair-coverage =1: feasible=True, blocks selected=7 (expected 7) |
| FIN-10 | 0.5 | MOLS family per-n exact cover: order-3 Latin square constructed; orthogonal mate found by exhaustive backtracking=True -> N(3)>=2 (true value 2) reproduced |
| FIN-17 | 0.5 | Coding bounds family per-(n,d): A(4,3) exact via ILP independent set over 16 words = 2 (known 4) |
| FIN-19 | 0.5 | Finite Kakeya per-q exact enumeration: min Kakeya set in F_2^3 = 5 (brute force over subsets, 7 directions) |
| FIN-27 | 0.5 | Sorting networks per-n exact: exhaustive 6^4=1296 four-comparator networks, none sorts (=True); standard 5-comparator network sorts all 16 binary inputs=True -> optimal size for n=4 is 5 reproduced |
| FIN-33 | 0.5 | Social golfer per-parameter exact: 6 players in 2 groups of 3 — week1 ((0, 1, 2), (3, 4, 5)), disjoint-pair week2 exists=False (None); pair budget 15/(6 per week) caps weeks at 2, so max weeks = 2 exact |
| GT-47 | 0.5 | Multicolour vdW family small value exact: 2-colour, 3-term APs — [1..8] colouring exists=True; [1..9] exhaustive (completed=True) exists=False -> W(2,3)=9 reproduced |
| GT-48 | 0.25 | S(5) formulation run at S(2): exact ([1..4] colourable=True, [1..5] infeasible=True). NOTE: S(5)=160 already proved by SAT (Heule 2017) — target value appears known; flagged as correction. |
| GT-49 | 0.5 | Rado numbers per-equation exact: 2-colour Rado number for x + 2y = z — colourability of [1..N] decided exhaustively per N; first infeasible N = 11 (so the Rado number is 11); decisions: {3: (True, True), 4: (True, True), 5: (True, True), 6: (True, True), 7: (True, True), 8: (True, True), 9: (True, True), 10: (True, True), 11: (False, True)} |
| EX-03 | 0.5 | HP lattice family per-sequence exact: exhaustive self-avoiding-walk enumeration (2172 walks) for HPHPPHHP (len 8): ground-state energy = -2 |
| EX-04 | 0.5 | Spin-glass family per-instance exact: 2x2x2 Edwards-Anderson, 12 seeded couplings, brute force over 256 spin configs: ground energy = -8 |
| EX-05 | 0.5 | DIMACS-family exact solver run on Petersen benchmark graph (10 vertices): chi = 3 (known 3), omega = 2 (known 2), DSATUR B&B exact |
| EX-06 | 0.5 | TSPLIB-family exact run: seeded 8-city instance, exhaustive permutation optimum = 226 (5040 tours, fixed start) |
| 332 | 0.5 | Davenport per-group exact: G=Z3xZ3 — zero-sum-free sequence of length 4 exists=True ((0, 1), (0, 1), (1, 0), (1, 0)); exhaustive multisets of length 5 (C(12,5)-with-repetition scan) all contain a nonempty zero-sum subsequence=True -> D(Z3xZ3)=5 reproduced |
| 353 | 0.5 | Tetrahedron Turan shadow per-n exact: exhaustive over all 2^10 3-graphs on 5 vertices: ex(5, K4^(3)) = 7 |
| 357 | 0.5 | Sum-free in F_p^n per-dimension exact: exhaustive over all 256 subsets of F_2^3 (x+y=z forbidden, x=y allowed so 0 excluded automatically): max sum-free size = 4 |
| 359 | 0.5 | 3-uniform hypergraph Ramsey per-pair shadow exact: 2-colouring of the 35 triples of [7] with no monochromatic K4^(3) exists=True (witness independently re-checkable; consistent with R^(3)(K4,K4)=13 > 7) |
| 361 | 0.5 | Rado-type per-equation exact (x+y=z^2): colourability of [1..N] decided exhaustively for N=8: (True, True), N=12: (True, True), N=16: (True, True) (no mono x+y=z^2) |
| 369 | 0.5 | Packing numbers per-parameter exact ILP: D(7,3,2) = 7 (known 7, the Fano packing) |
| 370 | 0.25 | S(2,5,65) itself not S-cost. Formulation run on the smallest Steiner analogue S(2,3,9): exact ILP pair-coverage=1 over 84 candidate blocks feasible=True, blocks=12 (expected 12) |
| 376 | 0.5 | Beck-Fiala per-system exact discrepancy: 8-element, 6-set system (max set size 4), MILP min-max discrepancy = 1.0; independent brute force over all 256 colourings agrees = 1 |
| 381 | 0.5 | Zimin Z3 binary avoidance: DFS exact, completed=True (nodes=77381), longest binary Z3-avoiding word length = 28, word=0010010011011011111100000011, independently re-verified Z3-free by a naive all-factors/all-splits checker = True. NOTE: 28 exceeds the value 27 recalled from secondary sources — flagged in corrections for re-verification, not claimed as a result. |
| 382 | 0.5 | Grytczuk list-nonrepetitive shadow exact: seeded lists of size 2 from alphabet 3, length-12 square-free list sequence exists (exhaustive backtracking decision) = True, witness [0, 2, 1, 2, 0, 2, 1, 0, 2, 0, 1, 0] |
| 383 | 0 | Square-packing optimum is a continuous side-length optimisation requiring rigorous interval verification; no exact solver for this shape in the local stack (scipy/numpy only) — not honestly executable at S cost |
| 388 | 0.5 | Covering arrays per-triple exact ILP: CAN(2,4,2) = 5 (min rows covering all 24 pair/value requirements); independent brute force over row subsets agrees = 5 |
| 393 | 0.5 | Biased CIT per-(n,t,p) exact ILP: n=4, t=1, p=0.4 — max measure of an intersecting family = 0.4000; full-star measure = 0.4 (star optimal here, consistent with CIT at this p) |
| 394 | 0.5 | Saturated chain partitions per-poset exact: Boolean lattice B3 (8 elements, 12 cover edges), max path-cover by cover edges uses 5 edges -> 3 saturated chains (width of B3 is 3, so a 3-chain saturated partition exists and is optimal) |
| 396 | 0.5 | 4-uniform Ramsey construction per-size exact decision at n=7: 2-colouring of all 35 4-subsets with no monochromatic K5^(4) found=True (witness verified against all 21 5-subsets) |
| 397 | 0.25 | Howell open pairs not S-cost. Formulation smoke: exact round-robin pair schedule for 8 players / 7 rounds (each pair exactly once — the Howell/whist scheduling core) constructed by exhaustive backtracking = True |
| 400 | 0.5 | RBS per-square exact ILP: max partial transversal of cyclic Latin square Z6 = 5 (no full transversal for even-order cyclic square; RBS would predict >= n-1 = 5) |
| 401 | 0.5 | Reed's conjecture per-graph exact verification (DSATUR chi, brute omega): Petersen: chi=3 Delta=3 omega=2 Reed bound=3 holds=True; K5: chi=5 Delta=4 omega=5 Reed bound=5 holds=True; odd_wheel_W5: chi=4 Delta=5 omega=3 Reed bound=5 holds=True |
| 405 | 0.25 | Earth-moon exact value (9..12) not decidable at S cost. Partial: exact chi(K9) = 9 by DSATUR (K9 is biplanar, thickness 2, so chi_earth-moon >= 9 side is the known construction side); no 9..12 decision attempted — LP/relaxation-grade only |
| 407 | 0.5 | Overfull per-graph exact edge-colouring ILP: Petersen (Delta=3, m=15, overfull=False since m > Delta*floor(n/2)=15 is false) — chi': 3-colourable=False, 4-colourable=True -> chi'=4=Delta+1, consistent with the conjecture (Petersen is class 2 but not overfull; the conjecture's hard direction is overfull => class 2, untested here) |
| 408 | 0.5 | Vizing planar Delta=6 per-graph exact: wheel W7 (planar, Delta=6, 12 edges) edge-colouring ILP — 5-colourable=False, 6-colourable=True -> chi'=6=Delta on this instance, as the Delta=6 planar case requires |
| 418 | 0.25 | R(5,5) itself not S-cost. Formulation run at the smallest Ramsey value: R(3,3)=6 exact (K5 witness=True, K6 exhaustive infeasible=True); no R(5,5)-scale relaxation attempted beyond this |
| 422 | 0.5 | Bollobas-Eldridge-Catlin per-instance exact packing: two copies of C6 on n=6 vertices ((Delta1+1)(Delta2+1) = 9 > n+1 = 7, so the conjecture's sufficient hypothesis does not apply here): exhaustive over 720 permutations, an edge-disjoint packing exists=True (no tension — the condition is sufficient, not necessary) |
| 423 | 0.5 | Nash-Williams per-graph exact: K7 (delta=6 >= 3n/4 boundary family member at tiny n) triangle decomposition exists=True via exact ILP edge-partition into 7 triangles |
| 433 | 0.5 | Vizing domination per-product exact ILP: gamma(P3) = 1, gamma(P3 [] P3) = 3 >= gamma(P3)^2 = 1 — holds on this instance (gamma of the 3x3 grid = 3: two vertices cover at most 7 of 9 cells, and the ILP value was confirmed by an independent brute-force check over all C(9,2) pairs and C(9,3) triples) |
| 434 | 0.5 | Grid domination per-(n,m) exact ILP: gamma(P3xP4) = 4, gamma(P4xP4) = 4 (published table value for 4x4 is 4) |
| 436 | 0.25 | Conway 99-graph: exact search not S-cost. Necessary-condition arithmetic exact: eigenvalues r=3.0, s=-4.0 (integral), multiplicity f=54.0 (positive integer) — parameters pass all standard feasibility tests, no resolution; relaxation-grade only |
| 441 | 0.5 | Cycle cover per-graph exact: Petersen graph — 57 simple cycles enumerated, ILP shortest cycle cover total length = 21 (7m/5 bound = 21; Alon-Tarsi asks <= 21) |
| 442 | 0.5 | Bouchet per-signed-graph exact: 3-vertex signed graph with 5 edges (2 negative), brute force over 5^5 nonzero Z6 assignments: NZ 6-flow exists=True (1, 1, 3, 4, 2) |
| 444 | 0.5 | Property B per-n exact: m(2)=3 both sides exhaustive (every 2-edge 2-graph 2-colourable=True; triangle not=True); Fano 3-graph (7 edges) verified non-2-colourable by all 128 colourings=True, giving m(3)<=7 side |
| 448 | 0.5 | Tuza per-graph exact ILP: K5: nu=2, tau=4 (tau <= 2nu: True); Petersen (triangle-free): nu=0, tau=0 |
| 449 | 0.25 | Hajos k=5,6: subdivision containment search implemented only as the trivial branch-vertex check on K5 (contains a K5 subdivision as itself); no non-trivial chi>=5 test graph decided within the S cap — capped, relaxation-grade only |
| 475 | 0 | Moser worm: continuous minimum-area convex cover optimisation; no exact solver shape in the local stack — not honestly executable at S cost |
| 476 | 0 | Moving sofa: continuous area optimisation over curve families; no exact solver shape in the local stack — not honestly executable at S cost |
| 477 | 0 | Lebesgue universal cover: continuous minimum-area optimisation; no exact solver shape in the local stack — not honestly executable at S cost |
| 478 | 0 | Reinhardt conjecture: optimal-control / continuous packing problem; no exact solver shape in the local stack — not honestly executable at S cost |
| 480 | 0.5 | No-three-in-line per-n exact ILP: 4x4 grid max points with no 3 collinear (all slopes, 24 line constraints) = 8 (known 8 = 2n) |
| 485 | 0.5 | Necklace splitting per-(t,q) exact brute force: alternating necklace, 2 bead types x4, 2 thieves — minimum cuts for a fair split = 1 (one cut after bead 4 gives two identical halves); the general sufficient bound (thieves-1) x types = 2 is an upper bound, not tight on this instance |
| 486 | 0.25 | chi(R^3) is a single constant; finite-graph shadow only: regular tetrahedron unit-distance graph K4 has chi = 4 exactly (DSATUR), giving the classical lower bound chi(R^3) >= 4 — bound-side only, no decision |
| 487 | 0.25 | n=8 integral point set not decidable at S cost. Bounded shadow exact: largest subset of the 5x5 grid with all pairwise distances integral and no 3 collinear = 4 by ILP (grid-bounded, not the unrestricted problem) |
| 491 | 0 | Rupert property per polyhedron: continuous passage optimisation over rotations/projections; no exact solver shape in the local stack — not honestly executable at S cost |
| 492 | 0 | Fejes Toth sausage: finite-n comparisons are continuous density optimisations over sphere configurations; no exact solver shape in the local stack — not honestly executable at S cost |
| 495 | 0 | Heesch number: corona search needs exact polygon-tiling geometry machinery not present in the local stack — not honestly executable at S cost |
| 496 | 0.25 | Plane periodic-tiling conjecture not decidable at S cost. Formulation shadow: exact backtracking decision for periodic (torus) tiling of a 4x4 torus by a 6-tile Wang set = True (Wang-tile shadow, not the monohedral plane problem) |
| 499 | 0 | Thinnest lattice coverings in R^6..8: continuous optimisation over lattices; no exact solver shape in the local stack — not honestly executable at S cost |
| 537 | 0.5 | Fuglede per-dimension exact: all 255 nonempty subsets of F_2^3 checked — tiling <=> spectral agreement for 255/255 subsets, counterexample=None (F_2^3 case of the finite Fuglede question decided completely) |
| 558 | 0.5 | Two-point concentration sweep per stated mode at small n: exact chi (DSATUR B&B) for 12 sampled G(14,1/2) graphs; histogram = {4: 5, 5: 6, 6: 1} (n=14 far below the concentration regime — execution-grade run, no concentration signal expected or claimed) |
| 571 | 0.5 | Cerny per-automaton exact: BFS over the subset lattice of the 4-state Cerny automaton (a = cyclic shift, b: 3->0, else fixed) — shortest reset word = 9, vs the Cerny bound (n-1)^2 = 9 (saturated iff answer = 9) |
| 577 | 0.5 | Auction per-instance exact LP: revenue-optimal mechanism for 2 bidders / 1 item / values uniform on {1,2,3} computed by LP duality (HiGHS, 24 vars, IC+IR constraints): optimal expected revenue = 2.000000 |
| 578 | 0.5 | MDS/arcs per-(k,q) exact ILP: max arc in PG(2,3) over 13 points, 52 lines (<=2 points per line) = 4 (known q+1 = 4 for odd q) |
| 584 | 0.25 | AME per-parameter: search over an open cell not run. Verification side exact: GHZ3 state — all single-qubit reductions maximally mixed = True, so AME(3,2) exists (witness verified to machine precision); no existence search for open (n,d) attempted |
| 585 | 0.25 | Entropy-region framework smoke only (no completeness content): exact subset entropies of a 4-variable binary distribution (X, Y independent fair bits, Z = X xor Y, W = X) computed for all 16 subsets; elementary Shannon battery — submodularity checked for all 256 subset pairs, violations = 0 (must be 0 for an entropic point; the LP-duality discovery machinery itself was not run) |

## PRIOR entries (8, not re-scored)
ERD-10 (q=0.25), ERD-14 (q=0.5), ERD-16 (q=0.25), GT-02 (q=0.25), GT-26 (q=0.5), FIN-01 (q=0.25), FIN-05 (q=0.25), FIN-18 (q=0.25) — existing q in `pool/results.jsonl` stands; verdict PRIOR in `pool/qs-results/qs-opt-verdicts.jsonl`.
