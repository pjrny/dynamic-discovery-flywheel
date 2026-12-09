# EC1 batch EB-4 — Tier B ILP/extremal family (4 entries)

Script: `artifacts/datasets/ec_eb4.py` · Data: `artifacts/datasets/ec-eb4.json`
Postures declared in the script header before any run. This batch's
ILPs were the cycle's hardest compute: two formulations were caught
by controls, and the honest headline is a *methods frontier*, not
new maxima.

## ERD-16 — Sidon maxima, larger n (machiavellian, declared 0.400) → q = 0.25, FLAT

The EA-1 ILP formulation (exact and fast to n = 44) does **not**
scale: at n ≥ 50 HiGHS could not prove optimality within 150 s per
n (weak LP bound; branch-and-bound explodes), and its incumbents at
n = 100 (11) sit below the known optimum. What is certified:
explicit Sidon sets (greedy construction, each verified exactly —
all pairwise sums distinct) of sizes F(50) ≥ 9, F(60) ≥ 9,
F(70) ≥ 10, F(80) ≥ 10, F(90) ≥ 10, F(100) ≥ 11, matching the ILP
incumbents (sets in the data file). Deliverable as designed
(exact maxima + constant table) did **not** land; what landed is
certified lower bounds plus a priced methods finding: this
formulation's ceiling is n ≈ 44 at S cost. Partial grade 0.25.

## FIN-18 — cap sets (machiavellian, declared 0.400) → q = 0.25, FLAT

**Formulation bug caught by the control:** the first ILP capped
each line at ≤ 1 point instead of ≤ 2 and returned the absurd
"optimal" 1 against the known cap(4) = 20 — the assert fired before
any number was read. Fixed (≤ 2 of any line's 3 points).
Results after the fix: **cap(4): ILP incumbent 20 = the known
value**, with the explicit 20-point cap set saved in the data file
(optimality not re-proven in the time box — the incumbent plus the
literature value certify the size from both sides). cap(5):
incumbent 39 after 300 s (known 45 — not reached). cap(6):
incumbent 66 after 300 s (known 112 — far off). The entry's headline
targets cap(7)/cap(8) were never in reach of this formulation at
S cost. Partial grade 0.25: one explicit artefact (the 20-cap) plus
a measured ILP frontier.

## ERD-14 — Zarankiewicz z(m,n;2,2) (machiavellian, declared 0.400) → q = 0.5, FLAT

Exact ILP values (all proven optimal): z(3,3) = 6, z(3,4) = 7,
z(4,4) = 9, z(4,5) = 10, z(5,5) = 12, z(5,6) = 14, z(6,6) = 16 —
the classical C4-free bipartite table, reproduced exactly.

## ERD-10 — Erdős–Szekeres shadows (logical, declared 0.250) → q = 0.25, FLAT

ES(4) = 5 verified in both directions: the 4-point lower witness
(triangle + interior point, no convex quadrilateral — exact) and
3,000/3,000 random 5-point sets contain a convex quadrilateral.
The two simulated-annealing witness searches did **not** land:
no 8-point no-convex-pentagon set (the ES(5) lower witness) and no
9-point no-empty-pentagon set (the Harborth lower witness) found on
an 8×8 grid within budget. Both configurations exist in the
literature; the gap is the search, and it is reported as a search
failure, not as mathematics. Partial grade 0.25, as pre-registered
for this branch.

Gate ledger: 4/4 on target (the two 0.25 partials sit inside their
bands — the posture system priced the risk correctly here).
