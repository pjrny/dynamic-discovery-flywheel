#!/usr/bin/env python3
"""Bench spot executions (W3-B3).
R1-A1: calibration game - candidate forecasters vs exact worst-case
  adversary (K4-P3 survivors-protocol shape), plus a small-T exact
  deterministic-minimax DP (A2's first values, 3-bin grid).
R3-A1: coverage-utility Shapley certificate - exact Shapley vs additive
  per-element certificate over all enumerated set-family instances,
  in exact rational arithmetic (K3-P2 enumeration shape).
"""
import itertools, json
from fractions import Fraction
from functools import lru_cache

out = {}

# ================= R1 =================
GRID = [Fraction(0), Fraction(1, 4), Fraction(1, 2), Fraction(3, 4), Fraction(1)]

def cal_error(rounds):
    """rounds: list of (p, y). Per-bin normalised calibration error."""
    bins = {}
    for p, y in rounds:
        s, n = bins.get(p, (Fraction(0), 0))
        bins[p] = (s + (p - y), n + 1)
    return sum(abs(s) for s, _ in bins.values()) / len(rounds)

def worst_case(strategy, T):
    """Exact worst-case calibration error of a deterministic adaptive
    strategy against an adaptive adversary (full game tree)."""
    best = Fraction(-1)
    def rec(hist):
        nonlocal best
        if len(hist) == T:
            best = max(best, cal_error(hist))
            return
        p = strategy(hist)
        for y in (0, 1):
            rec(hist + [(p, y)])
    rec([])
    return best

def strat_const(hist): return Fraction(1, 2)
def strat_last(hist): return Fraction(hist[-1][1]) if hist else Fraction(1, 2)
def strat_ftl(hist):
    if not hist: return Fraction(1, 2)
    f = Fraction(sum(y for _, y in hist), len(hist))
    return min(GRID, key=lambda g: (abs(g - f), g))
def strat_hedged(hist):
    """Empirical frequency snapped to grid, then shrunk one grid step
    toward 1/2 (the SPR-flavoured hedge, deterministic form)."""
    if not hist: return Fraction(1, 2)
    f = Fraction(sum(y for _, y in hist), len(hist))
    g = min(GRID, key=lambda g: (abs(g - f), g))
    if g > Fraction(1, 2): return g - Fraction(1, 4)
    if g < Fraction(1, 2): return g + Fraction(1, 4)
    return g

cands = {"const_1/2": strat_const, "last_outcome": strat_last,
         "empirical_freq_FTL": strat_ftl, "hedged_freq": strat_hedged}
r1 = {}
for name, st in cands.items():
    r1[name] = {}
    for T in (6, 8, 10):
        w = worst_case(st, T)
        r1[name][T] = float(w)
        print(f"R1 {name} T={T}: worst-case Cal = {w} = {float(w):.4f}", flush=True)
out["R1_worst_case"] = r1

# small-T exact deterministic minimax (3-bin grid), backward induction
G3 = [Fraction(0), Fraction(1, 2), Fraction(1)]
def minimax(T):
    @lru_cache(maxsize=None)
    def V(state, t):
        # state: tuple over bins of (n_b, ysum_b)
        if t == T:
            return sum(abs(n * b - ys) for b, (n, ys) in zip(G3, state)) / T
        best = None
        for bi, b in enumerate(G3):
            worst = None
            for y in (0, 1):
                ns = list(state); n, ys = ns[bi]; ns[bi] = (n + 1, ys + y)
                v = V(tuple(ns), t + 1)
                worst = v if worst is None else max(worst, v)
            best = worst if best is None else min(best, worst)
        return best
    return V(tuple((0, 0) for _ in G3), 0)

mm = {}
for T in (3, 4, 5, 6):
    v = minimax(T)
    mm[T] = float(v)
    print(f"R1 minimax (3-bin, deterministic) T={T}: {v} = {float(v):.4f}", flush=True)
out["R1_minimax_3bin"] = mm

# ================= R3 =================
U = list(range(5))
FAMILY = [frozenset(), frozenset({0}), frozenset({0, 1}), frozenset({1, 2}),
          frozenset({2, 3, 4}), frozenset({0, 2, 4}), frozenset({1, 3}),
          frozenset({0, 1, 2, 3, 4})]
N = 4

def shapley(v, n):
    phi = [Fraction(0)] * n
    for perm in itertools.permutations(range(n)):
        S = frozenset()
        for i in perm:
            phi[i] += v(S | {i}) - v(S)
            S = S | {i}
    return [p / 24 for p in phi]  # 4! = 24

checked = 0
for inst in itertools.product(range(len(FAMILY)), repeat=N):
    A = [FAMILY[idx] for idx in inst]
    def v(S, A=A):
        u = frozenset()
        for i in S: u |= A[i]
        return Fraction(len(u))
    phi = shapley(v, N)
    # certificate: sum of per-element coverage games
    cert = [Fraction(0)] * N
    for e in U:
        def ve(S, e=e, A=A):
            return Fraction(1) if any(e in A[i] for i in S) else Fraction(0)
        pe = shapley(ve, N)
        for i in range(N): cert[i] += pe[i]
    assert phi == cert, f"certificate FAILED on {inst}"
    assert sum(phi) == v(frozenset(range(N))), "efficiency failed"
    checked += 1
print(f"R3: certificate verified exactly on {checked}/{len(FAMILY)**N} instances", flush=True)
out["R3_instances_verified"] = checked
out["R3_instances_total"] = len(FAMILY) ** N

json.dump(out, open("/tmp/bench_r1_r3.json", "w"), indent=1)
print("DONE", flush=True)
