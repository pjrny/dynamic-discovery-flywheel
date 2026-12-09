# K1-P3 — Exact rectangle-cover numbers for the seed functions (G0, W2-B3)

**Method:** M3 leg, G0-lite form: exact rectangle-cover computation (the
constructions K1-P3 hunts are optimal rectangle partitions; the cover
number χ(f) satisfies D(f) ≥ log₂ χ(f)). Covers computed by enumerating all
maximal all-1 rectangles and solving the set-cover ILP exactly
(`artifacts/datasets/k1p3_covers.py`, data in `k1-rectangle-covers.json`).

| f | n | rank | cover χ | log₂ χ |
|---|---|---|---|---|
| AND | 2 | 1 | 1 | 0.000 |
| OR  | 2 | 2 | 2 | 1.000 |
| IP  | 2 | 3 | 3 | 1.585 |
| GT  | 2 | 3 | 3 | 1.585 |
| EQ  | 2 | 4 | 4 | 2.000 |
| DISJ| 2 | 4 | 4 | 2.000 |
| AND | 3 | 1 | 1 | 0.000 |
| OR  | 3 | 2 | 2 | 1.000 |
| GT  | 3 | 7 | 7 | 2.807 |
| IP  | 3 | 7 | 7 | 2.807 |
| DISJ| 3 | 8 | 8 | 3.000 |
| EQ  | 3 | 8 | 8 | 3.000 |

**Reading: FLAT.** At n ≤ 3 the cover number equals the rank for every
seed function, log₂ χ is monotone in rank, and the path's PEAKING detector
(rectangle-cover spike non-monotone in rank) does not fire — no separation
between rank and rectangle cover exists at this size, as expected: the
log-rank frontier lives at larger n where exact covers are no longer
computable by enumeration. The deliverable (exact cover table + the
optimal covers themselves as constructions matching the rank bound)
landed. q = 0.5, w = 2 (G0).
