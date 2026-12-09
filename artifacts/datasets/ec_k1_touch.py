#!/usr/bin/env python3
"""EC1 batch EC-K1 - K1 incumbent touches.

(1) K1-P1 seed extension: extend artifacts/datasets/
k1-rank-vs-bounds-seed.csv from n<=3 to n=4 for EQ, IP, GT (exact
sympy rank, distinct rows, greedy fooling-set lower bound - the
seed's own stated method for n>=3). Scored per the tasking: K1-P1 G0
q=0.5 w=2 if the extension lands clean and matches the classical
closed forms (rank(EQ_4) = 16, rank(IP_4) = rank(GT_4) = 15).
(2) K1-P3 cover touch (UNSCORED meta-evidence; P3 stays parked at
0.231): exact rectangle-cover number of GT at n=4 via the path's own
k1p3_covers machinery, reported against rank(GT_4) = 15.
"""
import csv, json, sys, os
import numpy as np
import sympy as sp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k1p3_covers import matrices, cover_number

rows = []
for fname in ["EQ", "IP", "GT"]:
    A = matrices(4)[fname]
    N = A.shape[0]
    rank = sp.Matrix(A.tolist()).rank()
    distinct = len({tuple(r) for r in A.tolist()})
    # greedy fooling set (lower bound, the seed's n>=3 method)
    ones = [(i, j) for i in range(N) for j in range(N) if A[i, j] == 1]
    chosen = []
    for (x, y) in ones:
        if all(A[x, y2] == 0 or A[x2, y] == 0 for (x2, y2) in chosen):
            chosen.append((x, y))
    rows.append({"function": fname, "n": 4, "size": N, "rank": int(rank),
                 "log2_rank": float(np.log2(rank)), "distinct_rows": distinct,
                 "lb_distinct_rows": float(np.log2(distinct)),
                 "fooling_set_size": len(chosen), "fooling_exact": False})
    print(f"K1-P1 n=4 {fname}: rank {rank} (closed form {'16' if fname=='EQ' else '15'}), "
          f"distinct rows {distinct}, greedy fooling set {len(chosen)}", flush=True)
assert rows[0]["rank"] == 16 and rows[1]["rank"] == 15 and rows[2]["rank"] == 15

path = "artifacts/datasets/k1-rank-vs-bounds-seed.csv"
existing = open(path).read()
assert "EQ,4," not in existing, "n=4 rows already present - do not duplicate"
with open(path, "a", newline="") as f:
    wcsv = csv.writer(f)
    for r in rows:
        wcsv.writerow([r["function"], r["n"], r["size"], r["rank"], r["log2_rank"],
                       r["distinct_rows"], r["lb_distinct_rows"], r["fooling_set_size"], r["fooling_exact"]])
print("seed CSV extended with n=4 rows for EQ/IP/GT", flush=True)

cov = cover_number(matrices(4)["GT"])
print(f"K1-P3 touch (unscored): exact rectangle-cover number of GT_4 = {cov} vs rank 15", flush=True)
json.dump({"batch": "EC-K1", "p1_extension": rows,
           "p3_touch_unscored": {"function": "GT", "n": 4, "cover_number": int(cov[0]), "rank": 15}},
          open("artifacts/datasets/ec-k1.json", "w"), indent=1)
print("EC-K1 DONE")
