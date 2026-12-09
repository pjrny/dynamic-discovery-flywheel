# K3 — exact thresholds, Week 2 extension (W2-B2)

Extends `k3-sunflower-small-thresholds.md` (W1-B2). All values computed
in-repo (MILP, HiGHS via scipy) and **independently re-verified** by a
separate brute-force checker after the solver runs (families confirmed
sunflower-free; the [9] family confirmed maximal on its universe; the
(4,2) construction confirmed Δ = 3, ν = 3). Code:
`artifacts/datasets/k3_compute.py`.

| r | k | universe | f(r, k) | status | Erdős–Rado bound |
|---|---|---|---|---|---|
| 3 | 2 | [6] | 6 | exact (W1) | 8 |
| 4 | 2 | ≤ 12 vertices | **10** | exact (W2): MILP over K11 and K12 agree; attained on 10 vertices by K1,3 ⊎ (K5 minus 3 edges); consistent with the Chvátal–Hanson value for the both-odd case (Δ = ν = 3) | 18 |
| 3 | 3 | [8] | 12 | exact on universe (W2) | 48 |
| 3 | 3 | [9] | 14 | exact on universe (W2); family maximal on [9] | 48 |
| 3 | 3 | [10] | — | **not resolved**: MILP did not finish within a 25-minute cap; recorded as an open computation, NOT a result | 48 |

Notes:
- For k = 2 the sunflower conditions are exactly Δ ≤ r−1 and ν ≤ r−1
  (a k=2 sunflower is a star or a matching), so f(r, 2) is the
  Chvátal–Hanson extremal number. f(4, 2) = 10 sits well under the
  Erdős–Rado 18 and gives the (4,2) constant floor C ≥ 10^{1/2}/4 ≈ 0.791
  for K3-P1's Claim Q.
- f(3, 3) ≥ 14 (unrestricted), from the [9]-optimal family. The growth
  from [8] → [9] (12 → 14) has not flattened, so the true f(3, 3) may
  exceed 14; the dataset records universe-bounded exact values, not the
  unrestricted number.
- Process note: the first monolithic run of this batch died at the [10]
  MILP (solver time cap) after producing the (4,2) and [8]/[9] results;
  the staged rerun reproduced (4,2) before being stopped. Solver output
  was not trusted until the independent checker passed — see header.
