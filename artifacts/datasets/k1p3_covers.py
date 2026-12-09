#!/usr/bin/env python3
"""K1-P3 G0: exact rectangle-cover numbers for the K1-P1 seed functions.
Cover = min number of all-1 subrectangles (arbitrary row/col subsets) covering
all 1-entries of the communication matrix. log2(cover) lower-bounds D(f).
Optimal covers are the path's constructions (they match hand bounds or they don't).
"""
import itertools, json
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix

def matrices(n):
    N = 1 << n
    full = N - 1
    def M(f):
        return np.array([[1 if f(x, y) else 0 for y in range(N)] for x in range(N)], dtype=int)
    return {
        "EQ":   M(lambda x, y: x == y),
        "IP":   M(lambda x, y: bin(x & y).count("1") % 2 == 1),
        "GT":   M(lambda x, y: x > y),
        "DISJ": M(lambda x, y: x & y == 0),
        "AND":  M(lambda x, y: (x & y) == full),
        "OR":   M(lambda x, y: (x | y) != 0),
    }

def maximal_rectangles(A):
    N = A.shape[0]
    rects = []
    # enumerate row subsets; cols = common 1-columns; keep if maximal
    for rmask in range(1, 1 << N):
        rows = [i for i in range(N) if rmask >> i & 1]
        common = np.all(A[rows, :] == 1, axis=0)
        cols = [j for j in range(N) if common[j]]
        if not cols: continue
        # maximality in rows: every row outside must break some column
        rects.append((rows, cols))
    # dedupe and drop non-maximal (a rect contained in another)
    uniq = list({(tuple(r), tuple(c)) for r, c in rects})
    keep = []
    for i, (r1, c1) in enumerate(uniq):
        s1 = set(r1) , set(c1)
        contained = False
        for j, (r2, c2) in enumerate(uniq):
            if i != j and set(r1) <= set(r2) and set(c1) <= set(c2):
                contained = True; break
        if not contained: keep.append((r1, c1))
    return keep

def cover_number(A):
    N = A.shape[0]
    ones = [(i, j) for i in range(N) for j in range(N) if A[i, j] == 1]
    oidx = {o: k for k, o in enumerate(ones)}
    rects = maximal_rectangles(A)
    R = len(rects)
    Mx = lil_matrix((len(ones), R), dtype=float)
    for j, (rows, cols) in enumerate(rects):
        for i in rows:
            for jj in cols:
                Mx[oidx[(i, jj)], j] = 1.0
    lc = LinearConstraint(Mx.tocsr(), np.ones(len(ones)), np.full(len(ones), np.inf))
    res = milp(np.ones(R), constraints=lc, bounds=Bounds(0, 1),
               integrality=np.ones(R), options={"time_limit": 120})
    assert res.status == 0, res.message
    x = np.rint(res.x).astype(int)
    chosen = [rects[j] for j in range(R) if x[j] == 1]
    # verify cover
    covered = set()
    for rows, cols in chosen:
        for i in rows:
            for jj in cols: covered.add((i, jj))
    assert all(o in covered for o in ones)
    return int(x.sum()), len(rects)

out = {}
for n in (2, 3):
    for name, A in matrices(n).items():
        rk = int(np.linalg.matrix_rank(A))
        cov, nrect = cover_number(A)
        out[f"{name}{n}"] = {"rank": rk, "cover": cov, "log2_cover": round(float(np.log2(cov)), 3),
                             "maximal_rectangles": nrect}
        print(name, "n=", n, "rank", rk, "cover", cov, "log2", round(float(np.log2(cov)), 3), "maxrects", nrect)
json.dump(out, open("/tmp/k1p3_results.json", "w"), indent=1)
# monotonicity check at n=3: is log2(cover) monotone in rank across functions?
rows = sorted((v["rank"], v["log2_cover"], k) for k, v in out.items() if k.endswith("3"))
mono = all(rows[i][1] <= rows[i + 1][1] + 1e-9 for i in range(len(rows) - 1))
print("n=3 rank->log2cover sequence:", rows, "monotone:", mono)
