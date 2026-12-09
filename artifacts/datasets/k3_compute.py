#!/usr/bin/env python3
"""K3 Week 2 computations.
(1) f(4,2) exact: max edges in a graph with Delta<=3 and matching number nu<=3
    (a 4-sunflower of 2-sets = K1,4 star [killed by Delta<=3] or 4-matching [killed by nu<=3]).
    MILP over K_n with all 4-matching constraints, n=11 and n=12.
(2) f(3,3) on universes [8],[9],[10]: max 3-uniform sunflower-free family, MILP
    max independent set in the sunflower-conflict 3-graph.
(3) K3-P3 heuristic: greedy + local search on [12] for a large 3-sunflower-free family.
"""
import itertools, json, random
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix

def max_matching_size(edges):
    # exact matching number by recursion (support graphs are small/sparse)
    edges = list(edges)
    best = 0
    def rec(i, used, cnt):
        nonlocal best
        if cnt + (len(edges) - i) <= best: return
        if i == len(edges):
            best = max(best, cnt); return
        u, v = edges[i]
        rec(i + 1, used, cnt)
        if u not in used and v not in used:
            rec(i + 1, used | {u, v}, cnt + 1)
    rec(0, set(), 0)
    return best

def all_matchings(n, k):
    """all k-matchings of K_n as tuples of edges"""
    pairs = list(itertools.combinations(range(n), 2))
    res = []
    def rec(start, used, cur):
        if len(cur) == k:
            res.append(tuple(cur)); return
        for i in range(start, len(pairs)):
            u, v = pairs[i]
            if u not in used and v not in used:
                rec(i + 1, used | {u, v}, cur + [pairs[i]])
    rec(0, set(), [])
    return res

def f_r2(r, n):
    """max edges, graph on [n], Delta<=r-1, nu<=r-1 -> f(r,2). Full-constraint MILP."""
    pairs = list(itertools.combinations(range(n), 2))
    idx = {e: i for i, e in enumerate(pairs)}
    m = len(pairs)
    matchings = all_matchings(n, r)
    nrow = n + len(matchings)
    A = lil_matrix((nrow, m), dtype=float)
    for v in range(n):
        for e in pairs:
            if v in e: A[v, idx[e]] = 1.0
    for j, M in enumerate(matchings):
        for e in M: A[n + j, idx[e]] = 1.0
    ub = np.full(nrow, float(r - 1))
    lc = LinearConstraint(A.tocsr(), np.zeros(nrow), ub)
    res = milp(-np.ones(m), constraints=lc, bounds=Bounds(0, 1),
               integrality=np.ones(m), options={"time_limit": 300})
    assert res.status == 0, res.message
    x = np.rint(res.x).astype(int)
    chosen = [pairs[i] for i in range(m) if x[i] == 1]
    assert max_matching_size(chosen) <= r - 1
    assert max(sum(1 for e in chosen if v in e) for v in range(n)) <= r - 1
    return len(chosen), chosen, len(matchings)

out = {}
for n in (11, 12):
    val, chosen, iters = f_r2(4, n)
    out[f"f(4,2)_on_K{n}"] = {"value": val, "edges": [list(e) for e in chosen], "cutting_planes": iters}
    print(f"f(4,2) restricted to {n} vertices: {val}  edges={chosen}")

def is_sunflower(A, B, C):
    return (A & B) == (B & C) == (A & C)

def f_33(n):
    sets = [frozenset(s) for s in itertools.combinations(range(n), 3)]
    S = len(sets)
    conflicts = []
    for a, b, c in itertools.combinations(range(S), 3):
        if is_sunflower(sets[a], sets[b], sets[c]):
            conflicts.append((a, b, c))
    A = lil_matrix((len(conflicts), S), dtype=float)
    for i, (a, b, c) in enumerate(conflicts):
        A[i, a] = A[i, b] = A[i, c] = 1.0
    lc = LinearConstraint(A.tocsr(), np.zeros(len(conflicts)), np.full(len(conflicts), 2.0))
    res = milp(-np.ones(S), constraints=lc, bounds=Bounds(0, 1),
               integrality=np.ones(S), options={"time_limit": 300})
    assert res.status == 0, res.message
    x = np.rint(res.x).astype(int)
    fam = [sorted(sets[i]) for i in range(S) if x[i] == 1]
    return len(fam), fam, len(conflicts)

for n in (8, 9, 10):
    val, fam, nc = f_33(n)
    out[f"f(3,3)_on_[{n}]"] = {"value": val, "family": fam, "conflict_triples": nc}
    print(f"f(3,3) max on [{n}]: {val}  (conflict triples: {nc})  family={fam}")

# K3-P3 heuristic on [12]: greedy randomised + swap local search
random.seed(20261208)
sets12 = [frozenset(s) for s in itertools.combinations(range(12), 3)]
def sunflower_free(fam):
    F = list(fam)
    for a, b, c in itertools.combinations(range(len(F)), 3):
        if is_sunflower(F[a], F[b], F[c]): return False
    return True
def conflicts_with(s, fam):
    cnt = 0
    F = list(fam)
    for a, b in itertools.combinations(range(len(F)), 2):
        if is_sunflower(s, F[a], F[b]): cnt += 1
    return cnt
best = []
for trial in range(40):
    order = sets12[:]; random.shuffle(order)
    fam = []
    for s in order:
        if conflicts_with(s, fam) == 0: fam.append(s)
    improved = True
    while improved:
        improved = False
        for s in sets12:
            if s in fam: continue
            bad = [t for t in fam if any(is_sunflower(s, t, u) for u in fam if u != t)]
            # count distinct blockers
            blockers = set()
            F = list(fam)
            for a, b in itertools.combinations(range(len(F)), 2):
                if is_sunflower(s, F[a], F[b]): blockers.add(F[a]); blockers.add(F[b])
            if len(blockers) == 1:
                fam = [t for t in fam if t not in blockers] + [s]; improved = True
    if len(fam) > len(best): best = fam
out["heuristic_[12]"] = {"value": len(best), "family": [sorted(s) for s in best], "verified_free": sunflower_free(best)}
print(f"heuristic on [12]: {len(best)}  verified sunflower-free: {sunflower_free(best)}")

json.dump(out, open("/tmp/k3_results.json", "w"), indent=1)
print("saved /tmp/k3_results.json")
