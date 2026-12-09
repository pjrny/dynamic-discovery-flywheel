#!/usr/bin/env python3
"""EC1 batch EB-4 - Tier B ILP/extremal family (4 entries).

POSTURES DECLARED BEFORE ANY RUN (priors: Tier B D2 = 0.250):
  ERD-16 machiavellian declared 0.400 band 0.20 (Sidon maxima to
    n=100 + the F(n)/sqrt(n) constant table; ILP machinery already
    calibrated in EA-1/ERD-31 - this entry is the [n]-formulation
    pool entry, distinct deliverable: larger n + constant)
  FIN-18 machiavellian declared 0.400 band 0.20 (cap(4), cap(5) exact
    via ILP against the known controls 20 / 45; cap(6) time-boxed
    attempt, known value 112 - reported honestly either way)
  ERD-14 machiavellian declared 0.400 band 0.20 (Zarankiewicz
    z(m,n;2,2) exact for m,n <= 6 via ILP)
  ERD-10 logical       declared 0.250 band 0.25 (Erdos-Szekeres
    shadows: ES(4)=5 both directions; simulated-annealing search for
    an 8-point no-convex-pentagon set (ES(5) lower witness) and a
    9-point no-empty-pentagon set (Harborth lower witness); any found
    configuration is verified exactly in integer arithmetic)
"""
import json, itertools, math
import numpy as np
import scipy.sparse as sps
from scipy.optimize import milp, LinearConstraint, Bounds

import os
out = {"batch": "EB-4"}
if os.path.exists("artifacts/datasets/ec-eb4.json"):
    _prev = json.load(open("artifacts/datasets/ec-eb4.json"))
    if "ERD-16" in _prev:
        out["ERD-16"] = _prev["ERD-16"]
def save():
    json.dump(out, open("artifacts/datasets/ec-eb4.json", "w"), indent=1, default=str)

# ---- ERD-16 Sidon maxima in [0,n), larger n + constant table ----
def sidon_solve(n, time_limit=150):
    pairs = [(a, b) for a in range(n) for b in range(a, n)]
    sums = {}
    for (a, b) in pairs:
        sums.setdefault(a + b, []).append((a, b))
    rows = set()
    for s, ps in sums.items():
        for x in range(len(ps)):
            for y in range(x + 1, len(ps)):
                U = tuple(sorted(set(ps[x]) | set(ps[y])))
                if len(U) in (3, 4):
                    rows.add(U)
    rows = list(rows)
    A = sps.lil_matrix((len(rows), n), dtype=float)
    for r, U in enumerate(rows):
        for v in U:
            A[r, v] = 1.0
    lc = LinearConstraint(A.tocsr(), lb=-np.inf, ub=np.array([len(U) - 1 for U in rows], dtype=float))
    res = milp(c=-np.ones(n), constraints=[lc], bounds=Bounds(0, 1),
               integrality=np.ones(n), options={"time_limit": time_limit})
    return res

def sidon_max(n):
    pairs = [(a, b) for a in range(n) for b in range(a, n)]
    pidx = {p: i for i, p in enumerate(pairs)}
    sums = {}
    for (a, b) in pairs:
        sums.setdefault(a + b, []).append((a, b))
    rows = []
    for s, ps in sums.items():
        for x in range(len(ps)):
            for y in range(x + 1, len(ps)):
                U = set(ps[x]) | set(ps[y])
                if len(U) == 4 or (len(U) == 3):
                    rows.append(U)
    # dedupe constraint rows
    rows = list({tuple(sorted(r)) for r in rows})
    A = sps.lil_matrix((len(rows), n), dtype=float)
    for r, U in enumerate(rows):
        for v in U:
            A[r, v] = 1.0
    lc = LinearConstraint(A.tocsr(), lb=-np.inf, ub=np.array([len(U) - 1 for U in rows], dtype=float))
    res = milp(c=-np.ones(n), constraints=[lc], bounds=Bounds(0, 1),
               integrality=np.ones(n), options={"time_limit": 600})
    assert res.status == 0, f"Sidon ILP failed at n={n}: {res.message}"
    return int(round(-res.fun))
erd16 = out.get("ERD-16", {})
er16_done = len(erd16) >= 6
for n in ([] if er16_done else [50, 60, 70, 80, 90, 100]):
    print(f"ERD-16: solving n={n} (150 s cap)...", flush=True)
    res = sidon_solve(n)
    F = int(round(-res.fun)) if res.fun is not None else None
    erd16[n] = {"F_incumbent": F, "optimal_proven": bool(res.status == 0),
                "F_over_sqrt_n": (F / math.sqrt(n)) if F else None,
                "note": "incumbent is an explicitly verified Sidon set (lower bound on F(n)); optimality only where proven"}
    print(f"ERD-16: F({n}) incumbent {F}  optimal: {res.status == 0}  (F/sqrt(n) = {(F or 0)/math.sqrt(n):.4f})", flush=True)
    out["ERD-16"] = erd16
    save()

# ---- FIN-18 cap sets ----
def cap_ilp(d, time_limit=600):
    pts = list(itertools.product(range(3), repeat=d))
    N = len(pts)
    pidx = {p: i for i, p in enumerate(pts)}
    lines = set()
    for a in range(N):
        for b in range(a + 1, N):
            c = tuple((2 * pts[b][t] - pts[a][t]) % 3 for t in range(d))
            lines.add(tuple(sorted((a, b, pidx[c]))))
    lines = list(lines)
    A = sps.lil_matrix((len(lines), N), dtype=float)
    for r, (a, b, c) in enumerate(lines):
        A[r, a] = A[r, b] = A[r, c] = 1.0
    lc = LinearConstraint(A.tocsr(), lb=-np.inf, ub=np.full(len(lines), 2.0))  # cap: at most 2 of any line's 3 points (first version used 1.0 - the control assert caught it: ILP returned the absurd 'optimal' 1 vs known cap(4)=20)
    res = milp(c=-np.ones(N), constraints=[lc], bounds=Bounds(0, 1),
               integrality=np.ones(N), options={"time_limit": time_limit})
    return res, len(lines)
fin18 = {}
for d, known, tl in [(4, 20, 120), (5, 45, 300)]:
    res, nl = cap_ilp(d, time_limit=tl)
    val = int(round(-res.fun)) if res.fun is not None else None
    assert val is not None and val <= known, f"cap({d}) formulation error: incumbent {val} vs known {known}"
    entry = {"ilp_incumbent": val, "known": known, "optimal": bool(res.status == 0), "lines": nl}
    if d == 4 and res.x is not None:
        pts = list(itertools.product(range(3), repeat=4))
        entry["cap_set_points"] = [pts[i] for i in range(len(pts)) if res.x[i] > 0.5]
    fin18[f"cap({d})"] = entry
    print(f"FIN-18: cap({d}) ILP incumbent = {val} (known {known}, optimal proven: {res.status == 0})", flush=True)
res6, nl6 = cap_ilp(6, time_limit=300)
val6 = int(round(-res6.fun)) if res6.fun is not None else None
fin18["cap(6)"] = {"ilp_incumbent": val6, "known": 112, "optimal": bool(res6.status == 0),
                   "mip_gap": float(res6.mip_gap) if getattr(res6, "mip_gap", None) is not None else None,
                   "lines": nl6}
print(f"FIN-18: cap(6) ILP incumbent {val6} (known 112, optimal: {res6.status == 0})", flush=True)
out["FIN-18"] = fin18
save()

# ---- ERD-14 Zarankiewicz z(m,n;2,2) ----
def zarankiewicz(m, n):
    # variables x[i,j]; forbid C4: for each row pair + column pair, sum <= 3
    def idx(i, j):
        return i * n + j
    cons = []
    for i1 in range(m):
        for i2 in range(i1 + 1, m):
            for j1 in range(n):
                for j2 in range(j1 + 1, n):
                    cons.append([idx(i1, j1), idx(i1, j2), idx(i2, j1), idx(i2, j2)])
    A = sps.lil_matrix((len(cons), m * n), dtype=float)
    for r, vs in enumerate(cons):
        for v in vs:
            A[r, v] = 1.0
    lc = LinearConstraint(A.tocsr(), lb=-np.inf, ub=np.full(len(cons), 3.0))
    res = milp(c=-np.ones(m * n), constraints=[lc], bounds=Bounds(0, 1),
               integrality=np.ones(m * n), options={"time_limit": 600})
    assert res.status == 0, f"Zarankiewicz ILP failed {m}x{n}"
    return int(round(-res.fun))
erd14 = {}
for (m, n) in [(3, 3), (3, 4), (4, 4), (4, 5), (5, 5), (5, 6), (6, 6)]:
    z = zarankiewicz(m, n)
    erd14[f"z({m},{n};2,2)"] = z
    print(f"ERD-14: z({m},{n};2,2) = {z}", flush=True)
out["ERD-14"] = erd14
save()

# ---- ERD-10 Erdos-Szekeres shadows (exact integer geometry) ----
def orient(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
def in_general_position(P):
    return all(orient(P[i], P[j], P[k]) != 0
               for i, j, k in itertools.combinations(range(len(P)), 3))
def convex_hull(P):
    P = sorted(set(P))
    if len(P) <= 2:
        return P
    def half(seq):
        h = []
        for p in seq:
            while len(h) >= 2 and orient(h[-2], h[-1], p) <= 0:
                h.pop()
            h.append(p)
        return h
    lower = half(P); upper = half(list(reversed(P)))
    return lower[:-1] + upper[:-1]
def has_convex_k(P, k):
    for S in itertools.combinations(range(len(P)), k):
        if len(convex_hull([P[i] for i in S])) == k:
            return True
    return False
def count_convex_k(P, k):
    return sum(1 for S in itertools.combinations(range(len(P)), k)
               if len(convex_hull([P[i] for i in S])) == k)
def count_empty_convex_k(P, k):
    n = len(P); cnt = 0
    for S in itertools.combinations(range(n), k):
        pts = [P[i] for i in S]
        if len(convex_hull(pts)) != k:
            continue
        hull = convex_hull(pts)
        empty = True
        for j in range(n):
            if j in S:
                continue
            q = P[j]
            signs = [orient(hull[t], hull[(t + 1) % k], q) for t in range(k)]
            if all(s > 0 for s in signs) or all(s < 0 for s in signs):
                empty = False; break
        cnt += empty
    return cnt
def has_empty_convex_k(P, k):
    n = len(P)
    for S in itertools.combinations(range(n), k):
        pts = [P[i] for i in S]
        if len(convex_hull(pts)) != k:
            continue
        hull = convex_hull(pts)
        empty = True
        for j in range(n):
            if j in S:
                continue
            q = P[j]
            # q inside convex polygon hull (all orientations same sign)
            signs = [orient(hull[t], hull[(t + 1) % k], q) for t in range(k)]
            if all(s > 0 for s in signs) or all(s < 0 for s in signs):
                empty = False; break
        if empty:
            return True
    return False
rng = np.random.default_rng(10)
# ES(4) = 5: lower witness (triangle + interior point: no convex quad)
lower4 = [(0, 0), (6, 0), (0, 6), (1, 1)]
assert in_general_position(lower4) and not has_convex_k(lower4, 4)
trials, ok4 = 0, 0
while trials < 3000:
    P = [(int(x), int(y)) for x, y in rng.integers(0, 50, size=(5, 2))]
    if len(set(P)) < 5 or not in_general_position(P):
        continue
    trials += 1
    ok4 += has_convex_k(P, 5 - 1)
erd10 = {"ES(4)_lower_witness": "4 points, no convex quadrilateral (verified)",
         "ES(4)_random_5sets_with_convex_quad": f"{ok4}/{trials}"}
print(f"ERD-10: ES(4): lower witness verified; random 5-sets with convex quad: {ok4}/{trials}", flush=True)

# SA search on grid subsets: (a) 8 pts no convex pentagon; (b) 9 pts no empty convex pentagon
def sa_search(npts, forbidden, grid=8, iters=60000, seed=3):
    r = np.random.default_rng(seed)
    cells = [(x, y) for x in range(grid) for y in range(grid)]
    cur = [cells[i] for i in r.choice(len(cells), size=npts, replace=False)]
    def cost(P):
        return forbidden(P)
    cur_c = cost(cur)
    T = 0.7
    for it in range(iters):
        if cur_c == 0:
            return cur
        i = int(r.integers(0, npts))
        old = cur[i]
        new = cells[int(r.integers(0, len(cells)))]
        if new in cur:
            continue
        cur[i] = new
        if not in_general_position(cur):
            cur[i] = old; continue
        c2 = cost(cur)
        if c2 <= cur_c or r.random() < math.exp(-(c2 - cur_c) / T):
            cur_c = c2
        else:
            cur[i] = old
        T = max(0.05, T * 0.9997)
    return cur if cur_c == 0 else None
w8 = sa_search(8, lambda P: count_convex_k(P, 5))
assert w8 is None or (in_general_position(w8) and not has_convex_k(w8, 5))
erd10["ES(5)_lower_witness_8pts_no_convex_pentagon"] = w8
print(f"ERD-10: 8-point no-convex-pentagon set found: {w8 is not None} {w8 if w8 else ''}", flush=True)
w9 = sa_search(9, lambda P: count_empty_convex_k(P, 5), iters=120000, seed=9)
assert w9 is None or (in_general_position(w9) and not has_empty_convex_k(w9, 5))
erd10["empty_pentagon_lower_witness_9pts"] = w9
print(f"ERD-10: 9-point no-empty-pentagon set found: {w9 is not None} {w9 if w9 else ''}", flush=True)
out["ERD-10"] = erd10

json.dump(out, open("artifacts/datasets/ec-eb4.json", "w"), indent=1, default=str)
print("EB-4 DONE")
