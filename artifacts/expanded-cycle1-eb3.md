# EC1 batch EB-3 — Tier B small-graph toolkit (10 entries)

Script: `artifacts/datasets/ec_eb3.py` · Data: `artifacts/datasets/ec-eb3.json`
Postures declared in the script header before any run. This batch had
the cycle's densest crop of checker bugs — every one caught by a
control or by the absurdity of its own output, before scoring.

| entry | posture (declared) | result | q |
|---|---|---|---|
| GT-03 Frankl | machiavellian (0.350) | exhaustive over all 2¹⁶ families of subsets of [4]: 4,958 union-closed families; the minimum over families of the maximum element frequency is **exactly 0.5** — the conjecture's bound, attained, never violated. | 0.5 |
| GT-09 Seymour | machiavellian (0.350) | **Quantifier bug caught by absurdity:** the first checker required *every* vertex to satisfy \|N₂\| ≥ \|N₁\| and reported 76,007 "counterexamples" — Seymour's conjecture is *existential* (some vertex). Fixed: 79,808 orientations (exhaustive n ≤ 5 + 20k random n = 6..9), **0 counterexamples**. | 0.5 |
| GT-14 graceful trees | machiavellian (0.400) | AHU-canonised generation: tree counts 1,1,1,2,3,6,11,23,47,106 for n = 1..10 (match the known enumeration); **all 201 trees graceful** (backtracking labellings). | 0.5 |
| GT-26 acyclic edge colouring | logical (0.200) | a′(G) ≤ Δ+2 verified for all 1,094 graphs on ≤ 5 vertices and for Petersen, K5, K6, K3,3, Q3 (backtracking with bichromatic-cycle checks). | 0.5 |
| GT-27 1-2-3 conjecture | logical (0.200) | all 814 graphs on ≤ 5 vertices without isolated vertices tested: 770 admit a neighbour-distinguishing {1,2,3}-weighting; the 44 that do not are **exactly** the graphs with a K2 component — the conjecture's stated exclusion (a lone edge's endpoints can never be distinguished). In-scope: clean. K6 also weighted. | 0.5 |
| GT-04 Caccetta–Häggkvist | machiavellian (0.350) | exhaustive digraph census: the maximum min-outdegree of a digraph with no directed cycle of length ≤ 3 is 0, 0, 1, 1 for n = 2, 3, 4, 5 — strictly below the n/3 threshold at every n, as the conjecture requires. | 0.5 |
| ERD-07 Erdős–Sós | logical (0.200) | all graphs on 6 vertices × all trees on ≤ 5 vertices: 92,722 (graph, tree) checks on the avg-degree > k−2 side, **0 violations**. | 0.5 |
| GT-20 lonely runner | machiavellian (0.350) | exact verification (float scan + Fraction-exact check of the worst and near-threshold sets): for k = 2..5 the worst optimum over all coprime speed sets in range is **exactly 1/(k+1)**, attained at speeds (1,…,k) — the conjectured extremal family, reproduced precisely. | 0.5 |
| GT-02 Hadwiger–Nelson | conservative (0.100) | the Moser spindle verified **exactly** (coordinates in ℚ(√3, √11), 11 unit edges, far vertices exactly 1 apart, not 3-colourable by exhaustive check) → χ(plane) ≥ 4 re-derived in-harness. de Grey's 5-chromatic graph is SAT-scale — desk status only. Re-derivation grade. | 0.25 |
| GT-15 reconstruction | logical (0.200) | deck census for all 1,098 graphs on ≤ 5 vertices. **Two-stage catch:** the first canonical form (neighbourhood multiset) was an incomplete invariant and manufactured a spurious collision; with a true canonical form (lex-min adjacency bitstring) exactly one collision remains — the classical n=2 pair (empty graph vs K2, identical decks {K1, K1}). The conjecture is stated for n ≥ 3, where the census is **clean: 0 collisions at n = 3, 4, 5**. | 0.5 |

Gate ledger: 7/10 on target. The three misses are all the logical
posture under-declaring Tier B deliverables (GT-26, GT-27, ERD-07,
each realised 0.5 vs declared 0.200) — with EB-1, logical-at-prior is
0-for-5 on Tier B this cycle. The standings and the design fix
(separate deliverable expectation from discovery prior) go to the
recap.
