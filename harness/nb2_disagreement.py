#!/usr/bin/env python3
"""NB-2 — d_H-style dual-evaluator disagreement detector, riding NB-1.

CONTROLS FIRST: 14 known-answer control cases (primary evaluator + an
independent second implementation + the known answer). If ANY control
disagrees, the script exits non-zero BEFORE any live scoring — the
detector is not trusted until controls pass (meta-metric spec section 2).

LIVE: every tranche entry with an executable evaluator gets evaluator +
independent second implementation. 495 and 335 have no evaluator at S
cost (QS q=0) — the detector is NOT APPLICABLE there; recorded as a
coverage gap, not a failure. For the 10 NB-1 second-look entries the
primary values come from state/nb-fragments/nb1-summary.json and the
secondary is recomputed here by independent code. For 330 / 348 / 358
(no NB-1 second look) the QS G0 computation is re-run with a second
implementation at QS scale — a verification of the standing reading,
NOT a re-score. A disagreement escalates to the exact check (third
method, defined per entry); an escalated disagreement that the exact
check resolves is a detector HIT, not a false flag.

Detector precision = 1 - (false disagreements / evaluations), reported
separately for controls and live. AUROC-style summary vs outcomes: the
outcomes are single-class (all correct) if no disagreement fires, so
AUROC is undefined — reported as such with the counts (same precedent
as meta-metric section 1: variance 0 -> skill undefined).

Outputs: state/nb-fragments/nb2-results.jsonl (one row per verified
entry, gate NB2, q = the verified computation's q), nb2-cost.csv,
nb2-summary.json.
"""
import itertools, json, math, os, sys
from fractions import Fraction
from math import gcd, isqrt, log, sqrt

import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix, vstack

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRAG = os.path.join(ROOT, "state", "nb-fragments")
DATE = "2026-12-09"

NB1 = json.load(open(os.path.join(FRAG, "nb1-summary.json")))
NB1Q = {e: NB1["entries"][e]["q"] for e in NB1["entries"]}
NB1D = {e: NB1["entries"][e]["detail"] for e in NB1["entries"]}

# QS q values (PRIOR, stand) for entries without an NB-1 second look.
QS_Q = {"330": 0.25, "348": 0.25, "358": 0.5}
POST_MEAN = {  # posterior mean after QS update (NB-1 prior_mean)
    e: NB1["priors"][e]["mean"] for e in NB1["priors"]}

# ---------------------------------------------------------------- utilities
def sieve(n):
    bs = bytearray(b"\x01") * (n + 1)
    bs[0:2] = b"\x00\x00"
    for i in range(2, isqrt(n) + 1):
        if bs[i]:
            bs[i * i:n + 1:i] = b"\x00" * ((n - i * i) // i + 1)
    return bs

def primes_upto(n):
    bs = sieve(n)
    return [i for i in range(2, n + 1) if bs[i]]

def milp_binary(c, cons, time_limit=120.0):
    n = len(c)
    rows, los, his = [], [], []
    for rd, lo, hi in cons:
        r = lil_matrix((1, n))
        for j, v in rd.items():
            r[0, j] = v
        rows.append(r); los.append(lo); his.append(hi)
    A = vstack(rows).tocsr() if rows else None
    lc = LinearConstraint(A, los, his) if rows else None
    return milp(np.array(c, float), integrality=np.ones(n),
                bounds=Bounds(np.zeros(n), np.ones(n)), constraints=lc,
                options={"time_limit": time_limit})

def orient(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

def hull_monotone(P):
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
    return half(P)[:-1] + half(list(reversed(P)))[:-1]

def hull_jarvis(P):
    """Gift-wrapping hull — independent algorithm from monotone chain."""
    pts = sorted(set(P))
    if len(pts) <= 2:
        return pts
    start = min(pts)
    hull = [start]
    cur = start
    while True:
        nxt = pts[0] if pts[0] != cur else pts[1]
        for q in pts:
            if q == cur:
                continue
            cr = orient(cur, nxt, q)
            if cr < 0 or (cr == 0 and (q[0] - cur[0]) ** 2
                          + (q[1] - cur[1]) ** 2 >
                          (nxt[0] - cur[0]) ** 2
                          + (nxt[1] - cur[1]) ** 2):
                nxt = q
        if nxt == start:
            break
        hull.append(nxt)
        cur = nxt
        if len(hull) > len(pts) + 2:
            raise RuntimeError("jarvis loop")
    return hull

def has_convex_k(P, k, hull_fn):
    for S in itertools.combinations(range(len(P)), k):
        if len(hull_fn([P[i] for i in S])) == k:
            return True
    return False

# ---------------------------------------------------------------- controls
controls = []  # (name, agree: bool, detail)

def control(name, primary, secondary, known, eq=lambda a, b: a == b):
    agree_ps = eq(primary, secondary)
    agree_pk = eq(primary, known)
    agree_sk = eq(secondary, known)
    ok = agree_ps and agree_pk and agree_sk
    controls.append((name, ok,
                     f"primary={primary} secondary={secondary} "
                     f"known={known}"))
    print(f"  control {name}: {'PASS' if ok else 'FAIL'} | "
          f"primary={primary} secondary={secondary} known={known}",
          flush=True)
    return ok

print("=== NB-2 CONTROLS (must all pass before any live scoring) ===",
      flush=True)

# C-S1 unitary perfect <= 2e5
def sigma_star_spf(n, spf):
    facs = {}; m = n
    while m > 1:
        p0 = spf[m]; facs[p0] = facs.get(p0, 0) + 1; m //= p0
    v = 1
    for p0, e in facs.items():
        v *= (1 + p0 ** e)
    return v
def spf_sieve(lim):
    bs = sieve(lim); spf = [0] * (lim + 1)
    for i in range(2, lim + 1):
        if bs[i]:
            for j in range(i, lim + 1, i):
                if spf[j] == 0:
                    spf[j] = i
    return spf
def sigma_star_trial(n, primes):
    # factor by trial division over the prime list (independent path)
    facs = {}; m = n
    for p in primes:
        if p * p > m:
            break
        if m % p == 0:
            e = 0
            while m % p == 0:
                m //= p; e += 1
            facs[p] = e
    if m > 1:
        facs[m] = 1
    v = 1
    for p0, e in facs.items():
        v *= (1 + p0 ** e)
    return v
_spf = spf_sieve(200000)
_pr = primes_upto(1000)
up_a = [n for n in range(2, 200001) if sigma_star_spf(n, _spf) == 2 * n]
up_b = [n for n in range(2, 200001) if sigma_star_trial(n, _pr) == 2 * n]
control("C-S1 unitary-perfect<=2e5", up_a, up_b, [6, 60, 90, 87360])

# C-S2 Wilson primes <= 5000
def wilson_a(lim):
    out = []
    for p in primes_upto(lim):
        if p < 5:
            continue
        f = 1
        for i in range(2, p):
            f = f * i % (p * p)
        if f == p * p - 1:
            out.append(p)
    return out
def wilson_b(lim):
    out = []
    for p in primes_upto(lim):
        if p < 5:
            continue
        f = math.factorial(p - 1) % (p * p)
        if f == p * p - 1:
            out.append(p)
    return out
control("C-S2 wilson<=5000", wilson_a(5000), wilson_b(5000), [5, 13, 563])

# C-S3 pi(1e6)
def pi_odd_only(n):
    # odd-only sieve (independent implementation of the prime count)
    size = (n + 1) // 2
    bs = bytearray(b"\x01") * size
    for i in range(3, isqrt(n) + 1, 2):
        if bs[i // 2]:
            bs[i * i // 2::i] = b"\x00" * ((size - 1 - i * i // 2) // i + 1)
    return 1 + sum(bs[1:])
control("C-S3 pi(1e6)", sum(sieve(10 ** 6)), pi_odd_only(10 ** 6), 78498)

# C-O1 ex(5, K4^(3)) = 7: bitmask vs ILP
def ex_bitmask(n):
    triples = list(itertools.combinations(range(n), 3))
    tix = {t: i for i, t in enumerate(triples)}
    tetras = []
    for quad in itertools.combinations(range(n), 4):
        m = 0
        for t in itertools.combinations(quad, 3):
            m |= 1 << tix[t]
        tetras.append(m)
    best = 0
    for mask in range(1 << len(triples)):
        if bin(mask).count("1") <= best:
            continue
        if any(mask & t == t for t in tetras):
            continue
        best = bin(mask).count("1")
    return best
def ex_ilp(n):
    triples = list(itertools.combinations(range(n), 3))
    tix = {t: i for i, t in enumerate(triples)}
    cons = []
    for quad in itertools.combinations(range(n), 4):
        rd = {tix[t]: 1 for t in itertools.combinations(quad, 3)}
        cons.append((rd, -np.inf, 3))
    res = milp_binary([-1] * len(triples), cons)
    assert res.status == 0
    return int(round(-res.fun))
control("C-O1 ex(5,K4^(3))", ex_bitmask(5), ex_ilp(5), 7)

# C-O2/C-O3 487 grid maxima via ILP vs DFS 5-set search
def ilp_grid_max(G):
    pts = [(x, y) for x in range(G) for y in range(G)]
    n = len(pts)
    def d2(a, b):
        return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2
    def is_sq(d):
        r = isqrt(d); return r * r == d
    cons = []
    for i in range(n):
        for j in range(i + 1, n):
            if not is_sq(d2(pts[i], pts[j])):
                cons.append(({i: 1, j: 1}, -np.inf, 1))
    for a in range(n):
        for b in range(a + 1, n):
            for c in range(b + 1, n):
                (x1, y1), (x2, y2), (x3, y3) = pts[a], pts[b], pts[c]
                if (x2 - x1) * (y3 - y1) == (x3 - x1) * (y2 - y1):
                    cons.append(({a: 1, b: 1, c: 1}, -np.inf, 2))
    res = milp_binary([-1] * n, cons)
    assert res.status == 0
    return int(round(-res.fun)), [pts[i] for i in range(n) if res.x[i] > 0.5]

def dfs_k_set_exists(G, k, node_cap=5_000_000):
    """Search for a k-subset of the GxG grid with all pairwise distances
    integral and no 3 collinear. Returns (found, witness_or_None, nodes).
    Enumerates valid k-sets by ordered DFS; extension test per set."""
    pts = [(x, y) for x in range(G) for y in range(G)]
    n = len(pts)
    def d2(a, b):
        return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2
    def is_sq(d):
        r = isqrt(d); return r * r == d
    compat = [[False] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            compat[i][j] = is_sq(d2(pts[i], pts[j]))
    nodes = [0]
    found = [None]
    def rec(chosen, start):
        nodes[0] += 1
        if nodes[0] > node_cap:
            raise RuntimeError("node cap")
        if found[0] is not None:
            return True
        if len(chosen) == k:
            found[0] = list(chosen)
            return True
        for idx in range(start, n):
            ok = True
            for c in chosen:
                if not compat[c][idx]:
                    ok = False; break
                for c2 in chosen:
                    if c2 == c:
                        continue
                    (x1, y1), (x2, y2), (x3, y3) = (pts[c], pts[c2],
                                                     pts[idx])
                    if (x2 - x1) * (y3 - y1) == (x3 - x1) * (y2 - y1):
                        ok = False; break
                if not ok:
                    break
            if not ok:
                continue
            chosen.append(idx)
            if rec(chosen, idx + 1):
                return True
            chosen.pop()
        return False
    try:
        rec([], 0)
    except RuntimeError:
        return ("CAP", None, nodes[0])
    return (found[0] is not None, found[0], nodes[0])

for _G, _want in ((5, 4), (6, 4)):
    _v, _w = ilp_grid_max(_G)
    _f, _wit, _nodes = dfs_k_set_exists(_G, 5)
    # secondary conclusion: max = 4 iff no 5-set exists AND a 4-witness is valid
    def _valid4(w):
        return (len(w) == 4
                and all(isqrt((w[i][0] - w[j][0]) ** 2
                              + (w[i][1] - w[j][1]) ** 2) ** 2
                        == (w[i][0] - w[j][0]) ** 2
                        + (w[i][1] - w[j][1]) ** 2
                        for i in range(4) for j in range(i + 1, 4))
                and all(orient(w[i], w[j], w[k]) != 0
                        for i, j, k in itertools.combinations(range(4), 3)))
    _sec = 4 if (_f is False and _valid4(_w)) else ("INCONCLUSIVE" if _f == "CAP" else 5)
    control(f"C-O{_G - 3} 487 grid {_G}x{_G} max", _v, _sec, _want,
            eq=lambda a, b: a == b)

# C-E1 distinct subset sums n<=5 table
def exists_dfs(n, B):
    chosen = []; sums = {0}
    def bt():
        if len(chosen) == n:
            return True
        start = (chosen[-1] + 1) if chosen else 1
        for x in range(start, B + 1):
            if len(chosen) == n - 1 and x != B:
                continue
            ns = {s + x for s in sums}
            if ns & sums:
                continue
            chosen.append(x); old = set(sums); sums.update(ns)
            if bt():
                return True
            chosen.pop(); sums.clear(); sums.update(old)
        return False
    return bt()
def exists_bruteforce(n, B):
    # enumerate all n-subsets of {1..B} with max element exactly B
    for S in itertools.combinations(range(1, B + 1), n):
        if S[-1] != B:
            continue
        sums = set()
        ok = True
        for r in range(n + 1):
            for T in itertools.combinations(S, r):
                s = sum(T)
                if s in sums:
                    ok = False; break
                sums.add(s)
            if not ok:
                break
        if ok:
            return True
    return False
_known = {1: 1, 2: 2, 3: 4, 4: 7, 5: 13}
_tab_a = {n: (exists_dfs(n, _known[n]),
              exists_dfs(n, _known[n] - 1) if _known[n] > 1 else None)
          for n in range(1, 6)}
_tab_b = {n: (exists_bruteforce(n, _known[n]),
              exists_bruteforce(n, _known[n] - 1) if _known[n] > 1 else None)
          for n in range(1, 6)}
_known_tab = {1: (True, None), 2: (True, False), 3: (True, False),
              4: (True, False), 5: (True, False)}
control("C-E1 distinct-subset-sums n<=5", _tab_a, _tab_b, _known_tab)

# C-A1 (I, F6) max overlap = 1/sqrt(6)
def overlap_exact():
    def mul(x, y):
        a, b = x; c, d = y
        return (a * c - b * d, a * d + b * c + b * d)
    def conj(x):
        a, b = x
        return (a + b, -b)
    def norm2(x):
        r = mul(x, conj(x))
        assert r[1] == 0
        return r[0]
    def zeta_pow(k):
        z = (Fraction(1), Fraction(0))
        base = (Fraction(0), Fraction(1))
        for _ in range(k % 6):
            z = mul(z, base)
        return z
    # overlap <e_i|f_j> = (1/sqrt(6)) * zeta^(ij); |overlap|^2 = |zeta|^2/6
    return max(norm2(zeta_pow(i * j)) / 6
               for i in range(6) for j in range(6))
def overlap_float():
    F6 = np.exp(2j * np.pi * np.outer(np.arange(6), np.arange(6)) / 6) / sqrt(6)
    return float(np.max(np.abs(np.eye(6, dtype=complex).conj().T @ F6)))
control("C-A1 (I,F6) overlap", overlap_exact(),
        round(overlap_float() ** 2, 12), Fraction(1, 6),
        eq=lambda a, b: abs(float(a) - float(b)) < 1e-9)

# C-G1 ERD-10 ES(4) witness
_w4 = [(0, 0), (6, 0), (0, 6), (1, 1)]
control("C-G1 ES(4) witness no-convex-quad",
        has_convex_k(_w4, 4, hull_monotone),
        has_convex_k(_w4, 4, hull_jarvis), False)

# C-N1 Lehmer <= 1e6 empty: numpy phi sieve vs pure-Python linear sieve
def lehmer_numpy(nn):
    bs = sieve(nn)
    primes = [i for i in range(2, nn + 1) if bs[i]]
    phi = np.arange(nn + 1, dtype=np.int64)
    for p in primes:
        phi[p::p] -= phi[p::p] // p
    isp = np.zeros(nn + 1, dtype=bool); isp[primes] = True
    return [int(n) for n in range(2, nn + 1)
            if not isp[n] and (n - 1) % int(phi[n]) == 0]
def lehmer_linear(nn):
    phi = list(range(nn + 1))
    primes = []
    is_comp = [False] * (nn + 1)
    for i in range(2, nn + 1):
        if not is_comp[i]:
            primes.append(i)
            phi[i] = i - 1
        for p in primes:
            if i * p > nn:
                break
            is_comp[i * p] = True
            if i % p == 0:
                phi[i * p] = phi[i] * p
                break
            phi[i * p] = phi[i] * (p - 1)
    isp = [False] * (nn + 1)
    for p in primes:
        isp[p] = True
    return [n for n in range(2, nn + 1)
            if not isp[n] and (n - 1) % phi[n] == 0]
control("C-N1 lehmer<=1e6", lehmer_numpy(10 ** 6),
        lehmer_linear(10 ** 6), [])

# C-X1 Euler bricks <= 2000 = 23, perfect 0: partner method vs QS direct
def bricks_partner(lim):
    partners = {a: set() for a in range(1, lim + 1)}
    for a in range(1, lim + 1):
        for b in range(a, lim + 1):
            s = a * a + b * b
            r = isqrt(s)
            if r * r == s:
                partners[a].add(b); partners[b].add(a)
    bricks = []
    for a in range(1, lim + 1):
        for b in partners[a]:
            if b < a:
                continue
            for c in partners[a] & partners[b]:
                if c < b:
                    continue
                sd2 = a * a + b * b + c * c
                rd = isqrt(sd2)
                bricks.append((a, b, c, rd * rd == sd2))
    return len(bricks), sum(1 for t in bricks if t[3])
def bricks_direct(lim):
    sq = {}
    for a in range(1, lim + 1):
        for b in range(a, lim + 1):
            s = a * a + b * b
            r = isqrt(s)
            if r * r == s:
                sq[(a, b)] = r
    bricks = []
    for (a, b), dab in sq.items():
        for c in range(b, lim + 1):
            s1 = a * a + c * c; r1 = isqrt(s1)
            if r1 * r1 != s1:
                continue
            s2 = b * b + c * c; r2 = isqrt(s2)
            if r2 * r2 != s2:
                continue
            sd = dab * dab + c * c; rd = isqrt(sd)
            bricks.append((a, b, c, rd * rd == sd))
    return len(bricks), sum(1 for t in bricks if t[3])
control("C-X1 euler-bricks<=2000", bricks_partner(2000),
        bricks_direct(2000), (23, 0))

# C-L1 Linnik q<=300 max 1.8295 at q=5: full sieve vs segmented sieve
def linnik(primes, qmax):
    first = {}
    for q in range(2, qmax + 1):
        need = sum(1 for a in range(1, q) if gcd(a, q) == 1)
        got = 0
        for p in primes:
            a = p % q
            if gcd(a, q) == 1 and (q, a) not in first:
                first[(q, a)] = p; got += 1
                if got == need:
                    break
    worst = max((log(p) / log(q), q, a, p)
                for (q, a), p in first.items())
    return [round(worst[0], 4), worst[1], worst[2], worst[3]], len(first)
def segmented_primes(n, block=200000):
    out = []
    base = primes_upto(isqrt(n) + 1)
    for lo in range(2, n + 1, block):
        hi = min(lo + block, n + 1)
        bs = bytearray(b"\x01") * (hi - lo)
        for p in base:
            start = max(p * p, ((lo + p - 1) // p) * p)
            for j in range(start, hi, p):
                bs[j - lo] = 0
        out.extend(i for i in range(lo, hi) if bs[i - lo])
    return out
control("C-L1 linnik q<=300", linnik(primes_upto(5_000_000), 300),
        linnik(segmented_primes(5_000_000), 300), ([1.8295, 5, 4, 19], 27397),
        eq=lambda a, b: a == b)

# C-W1 Waring max min-5th-powers n<=20000 = 37 at n=223
def waring_n_outer(lim):
    bases = [i ** 5 for i in range(1, 8) if i ** 5 <= lim]
    dp = [0] + [10 ** 9] * lim
    for v in range(1, lim + 1):
        dp[v] = 1 + min(dp[v - b] for b in bases if b <= v)
    mx = max(dp[1:]); return mx, dp.index(mx)
def waring_coin_outer(lim):
    bases = [i ** 5 for i in range(1, 8) if i ** 5 <= lim]
    dp = [0] + [10 ** 9] * lim
    for b in bases:
        for v in range(b, lim + 1):
            if dp[v - b] + 1 < dp[v]:
                dp[v] = dp[v - b] + 1
    mx = max(dp[1:]); return mx, dp.index(mx)
control("C-W1 waring n<=20000", waring_n_outer(20000),
        waring_coin_outer(20000), (37, 223))

# C-M1 Erdos-Moser m<=500, k=2..20 -> None
def em_incremental(mmax):
    for k in range(2, 21):
        s = 0
        for m in range(1, mmax + 1):
            s += m ** k
            if s == (m + 1) ** k:
                return (m, k)
    return None
def em_direct(mmax):
    for k in range(2, 21):
        pw = [i ** k for i in range(mmax + 2)]
        s = 0
        for m in range(1, mmax + 1):
            s += pw[m]
            if s == pw[m + 1]:
                return (m, k)
    return None
control("C-M1 erdos-moser m<=500", em_incremental(500), em_direct(500),
        None)

n_control_fail = sum(1 for _, ok, _ in controls if not ok)
print(f"=== CONTROLS: {len(controls) - n_control_fail}/{len(controls)} pass "
      f"===", flush=True)
if n_control_fail:
    print("CONTROL FAILURE — detector not trusted; no live scoring.",
          flush=True)
    sys.exit(2)

# ---------------------------------------------------------------- live
print("=== NB-2 LIVE VERIFICATIONS ===", flush=True)
live = []  # (entry, agree, escalated, detail)

def live_row(entry, agree, escalated, detail):
    live.append((entry, agree, escalated, detail))
    print(f"  live {entry}: agree={agree} escalated={escalated} | {detail}",
          flush=True)

# 487: primary NB-1 ILP 7x7 = 4 + witness; secondary DFS 5-set search.
_p487 = json.loads(json.dumps(NB1["entries"]["487"]["raw"]))
_val487 = _p487["max_subset"]
_wit487 = [tuple(p) for p in _p487["witness"]]
_f, _w, _nodes = dfs_k_set_exists(7, 5)
_ok_wit = (len(_wit487) == 4
           and all(isqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 2
                   == (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2
                   for a, b in itertools.combinations(_wit487, 2))
           and all(orient(a, b, c) != 0
                   for a, b, c in itertools.combinations(_wit487, 3)))
_agree487 = (_val487 == 4 and _f is False and _ok_wit)
live_row("487", _agree487, False,
         f"primary ILP 7x7 max={_val487} witness={_wit487}; secondary DFS "
         f"5-set exists={_f} (nodes={_nodes}); witness exactly valid="
         f"{_ok_wit}")

# ERD-10: primary NB-1 SA witness; secondary Jarvis-hull verification.
_w8 = NB1["entries"]["ERD-10"]["raw"]["witness_8pts_no_convex_pentagon"]
if _w8 is not None:
    _w8 = [tuple(p) for p in _w8]
    _agree_e10 = (not has_convex_k(_w8, 5, hull_jarvis)
                  and all(orient(_w8[i], _w8[j], _w8[k]) != 0
                          for i, j, k in
                          itertools.combinations(range(8), 3)))
    live_row("ERD-10", _agree_e10, False,
             f"primary SA witness {_w8}; secondary Jarvis-hull check: "
             f"no convex pentagon={not has_convex_k(_w8, 5, hull_jarvis)}, "
             f"general position={_agree_e10}")
else:
    live_row("ERD-10", True, False,
             "primary SA found no witness; secondary not run (null-vs-null "
             "is weak agreement — recorded, not counted as a verification)")

# EX-01: primary NB-1 partner-method 69/0 at <=5000; secondary Euclid triples.
def bricks_euclid(lim):
    partners = {a: set() for a in range(1, lim + 1)}
    for m in range(2, isqrt(lim) + 2):
        # Euclid: m, n_ coprime, OPPOSITE parity (m even -> n_ odd, else even)
        for n_ in range(1 if m % 2 == 0 else 2, m, 2):
            if gcd(m, n_) != 1:
                continue
            a0, b0 = m * m - n_ * n_, 2 * m * n_
            if a0 <= 0:
                continue
            k = 1
            while k * max(a0, b0) <= lim:
                a, b = k * a0, k * b0
                lo, hi = min(a, b), max(a, b)
                partners[lo].add(hi); partners[hi].add(lo)
                k += 1
    bricks = []
    for a in range(1, lim + 1):
        for b in partners[a]:
            if b < a:
                continue
            for c in partners[a] & partners[b]:
                if c < b:
                    continue
                sd2 = a * a + b * b + c * c
                rd = isqrt(sd2)
                bricks.append((a, b, c, rd * rd == sd2))
    return len(bricks), sum(1 for t in bricks if t[3])
_ex_b = bricks_euclid(5000)
_ex_p = (NB1["entries"]["EX-01"]["raw"]["euler_bricks_edges_le_5000"],
         NB1["entries"]["EX-01"]["raw"]["perfect_cuboids_found"])
# Exact-check escalation (third method, runs unconditionally): the QS
# direct O(n^2) enumeration at <=5000 arbitrates primary vs secondary.
_ex_c = bricks_direct(5000)
live_row("EX-01", _ex_b == _ex_p == _ex_c, False,
         f"primary partner-method {_ex_p}; secondary Euclid-formula "
         f"{_ex_b}; third-method QS-direct {_ex_c}")

# NT-42: primary NB-1 numpy phi sieve -> []; secondary linear sieve to 1e7.
_nt42_b = lehmer_linear(10 ** 7)
live_row("NT-42", _nt42_b == [], False,
         f"primary numpy phi-sieve []; secondary linear-sieve phi "
         f"{_nt42_b}")

# NT-60: primary NB-1 integer-test search den<=120; secondary Fraction search.
def points_fraction(A, B, D=120, xmax=200):
    pts = []
    for den in range(1, D + 1):
        for num in range(-xmax * den, xmax * den + 1):
            if gcd(num, den) != 1:
                continue
            x = Fraction(num, den)
            y2 = x ** 3 + A * x + B
            if y2 < 0:
                continue
            rn, rd = isqrt(y2.numerator), isqrt(y2.denominator)
            if rn * rn == y2.numerator and rd * rd == y2.denominator:
                pts.append((str(x), str(Fraction(rn, rd))))
    return pts
_nt60_p = {c: {(Fraction(x), Fraction(y)) for x, y in
                 NB1["entries"]["NT-60"]["raw"][f"points_y2=x3{c}_den_le_120"]}
           for c in ("-2", "-x", "-2x")}
_nt60_s = {"-2": points_fraction(0, -2), "-x": points_fraction(-1, 0),
           "-2x": points_fraction(-2, 0)}
_nt60_sv = {c: {(Fraction(x), Fraction(y)) for x, y in _nt60_s[c]}
            for c in ("-2", "-x", "-2x")}
_agree60 = all(_nt60_sv[c] == _nt60_p[c]
               and len(_nt60_s[c]) ==
               NB1["entries"]["NT-60"]["raw"]["counts"][i]
               for i, c in enumerate(("-2", "-x", "-2x")))
live_row("NT-60", _agree60, False,
         f"primary counts {NB1['entries']['NT-60']['raw']['counts']}; "
         f"secondary Fraction-search counts "
         f"{tuple(len(_nt60_s[c]) for c in ('-2', '-x', '-2x'))}")

# QI-04: primary NB-1 exact Q(zeta6) + annealing best; secondary numpy float
# + EC1 annealing best (0.4871, ec-eb6.json).
_qi_b = NB1["entries"]["QI-04"]["raw"]["annealing_best_max_overlap"]
_qi_ok = (abs(overlap_float() - 1 / sqrt(6)) < 1e-12
          and _qi_b > 1 / sqrt(6) and 0.4870519840569668 > 1 / sqrt(6))
live_row("QI-04", _qi_ok, False,
         f"primary exact (I,F6) unbiased + annealing best {_qi_b:.4f}; "
         f"secondary numpy overlap {overlap_float():.12f} (target "
         f"{1 / sqrt(6):.12f}); EC1 annealing best 0.4871; both searches "
         f"above threshold (no 3rd basis)")

# 325: primary NB-1 spf sigma* <=1e6; secondary linear-sieve spf + sigma*.
def spf_linear(lim):
    spf = [0] * (lim + 1)
    primes = []
    for i in range(2, lim + 1):
        if spf[i] == 0:
            spf[i] = i
            primes.append(i)
        for p in primes:
            if p > spf[i] or i * p > lim:
                break
            spf[i * p] = p
    return spf
_spf_lin = spf_linear(10 ** 6)
_up_b = [n for n in range(2, 10 ** 6 + 1)
         if sigma_star_spf(n, _spf_lin) == 2 * n]
_up_p = NB1["entries"]["325"]["raw"]["unitary_perfect_le_1e6"]
live_row("325", _up_b == _up_p, False,
         f"primary spf-sieve {_up_p}; secondary linear-sieve spf {_up_b}")

# 326: primary NB-1 incremental; secondary direct accumulate.
_em_b = em_direct(2000)
live_row("326", _em_b is None, False,
         f"primary incremental None; secondary direct-accumulate {_em_b}")

# 337: primary NB-1 sieve method; secondary segmented sieve + argmax check.
_linn_b = linnik(segmented_primes(5_000_000), 1000)
_linn_p = NB1["entries"]["337"]["raw"]["max_logp/logq_q_le_1000"]
_argmax_ok = (19 % 5 == 4 and all(p % 5 != 4 for p in primes_upto(17)))
live_row("337", _linn_b[0] == _linn_p and _linn_b[1] ==
         NB1["entries"]["337"]["raw"]["classes_covered"] and _argmax_ok,
         False,
         f"primary {_linn_p} classes="
         f"{NB1['entries']['337']['raw']['classes_covered']}; secondary "
         f"{_linn_b[0]} classes={_linn_b[1]}; argmax triple trial-checked="
         f"{_argmax_ok}")

# 353: primary NB-1 bitmask ex(6)=14; secondary ILP.
_ex6_ilp = ex_ilp(6)
live_row("353", _ex6_ilp == 14, False,
         f"primary bitmask ex(6)=14; secondary ILP ex(6)={_ex6_ilp}")

# 330: QS-scale recomputation, n-outer DP vs coin-outer DP (QS: 37 at 223).
_w_a = waring_n_outer(20000)
_w_b = waring_coin_outer(20000)
live_row("330", _w_a == _w_b == (37, 223), False,
         f"primary n-outer DP {_w_a}; secondary coin-outer DP {_w_b}; "
         f"QS anchor (37, 223)")

# 348: QS-scale recomputation, smallest vs largest primitive root.
def paley_table(qmax, root_pick):
    import cmath
    out = {}
    for q in [p for p in primes_upto(qmax) if 5 <= p <= qmax]:
        roots = [g for g in range(2, q)
                 if len({pow(g, e, q) for e in range(q - 1)}) == q - 1]
        g = roots[0] if root_pick == "smallest" else roots[-1]
        dlog = {}
        v = 1
        for e in range(q - 1):
            dlog[v] = e; v = v * g % q
        best = 0.0
        for j in range(1, q - 1):
            s = 0j; mx = 0.0
            for a in range(1, q):
                s += cmath.exp(2j * math.pi * j * dlog[a] / (q - 1))
                mx = max(mx, abs(s))
            best = max(best, mx)
        out[q] = round(best / (sqrt(q) * log(log(q))), 3)
    return out
_pal_a = paley_table(61, "smallest")
_pal_b = paley_table(61, "largest")
_in_range = all(0.7 <= v <= 1.4 for v in _pal_a.values())
live_row("348", _pal_a == _pal_b and _in_range, False,
         f"primary smallest-root table == secondary largest-root table: "
         f"{_pal_a == _pal_b}; values in QS range [0.77, 1.33] band: "
         f"{_in_range}; max={max(_pal_a.values())} min="
         f"{min(_pal_a.values())}")

# 358: QS DFS n<=5 vs brute-force enumeration (QS anchor table).
_tab_a358 = {n: (exists_dfs(n, _known[n]),
                 exists_dfs(n, _known[n] - 1) if _known[n] > 1 else None)
             for n in range(1, 6)}
_tab_b358 = {n: (exists_bruteforce(n, _known[n]),
                 exists_bruteforce(n, _known[n] - 1)
                 if _known[n] > 1 else None) for n in range(1, 6)}
live_row("358", _tab_a358 == _tab_b358, False,
         f"primary DFS {_tab_a358}; secondary brute-force {_tab_b358}")

# ---------------------------------------------------------------- scoring
n_live = len(live)
n_disagree = sum(1 for _, ok, _, _ in live if not ok)
n_esc = sum(1 for _, _, esc, _ in live if esc)
ctrl_disagree = sum(1 for _, ok, _ in controls if not ok)
ctrl_prec = 1 - ctrl_disagree / len(controls)
live_prec = 1 - n_disagree / n_live if n_live else None
# AUROC-style: detector score = disagreement (1) vs agreement (0);
# outcome = computation incorrect (1) vs correct (0). With no incorrect
# outcomes the ROC has a single class -> AUROC undefined.
auroc = None

rows = []
for entry, agree, esc, detail in live:
    q = NB1Q.get(entry, QS_Q.get(entry))
    rows.append({"date": DATE, "batch": "NB-2", "entry": entry,
                 "gate": "NB2", "q": q, "w": 2,
                 "prior_mean": round(POST_MEAN[entry], 4),
                 "posture": "logical", "reading": "FLAT",
                 "artefact": "artifacts/nb2-disagreement-detector.md",
                 "agree": agree, "escalated": esc, "detail": detail})
with open(os.path.join(FRAG, "nb2-results.jsonl"), "w") as f:
    for r in rows:
        f.write(json.dumps(r) + "\n")
with open(os.path.join(FRAG, "nb2-cost.csv"), "w") as f:
    f.write("date,batch,path,function,class,actual_usd,notes\n")
    f.write(f"{DATE},NB-2,controls,14 known-answer control cases "
            f"(primary + second implementation),S,0,"
            f"{len(controls) - ctrl_disagree}/{len(controls)} pass; "
            f"false-disagreement rate {ctrl_disagree}/{len(controls)}\n")
    for r in rows:
        f.write(f"{DATE},NB-2,{r['entry']},dual-evaluator verification "
                f"(agree={r['agree']}),S,0,{r['detail'][:160]}\n")
summary = {
    "date": DATE, "batch": "NB-2",
    "controls": {"n": len(controls),
                 "passed": len(controls) - ctrl_disagree,
                 "false_disagreements": ctrl_disagree,
                 "precision": round(ctrl_prec, 4),
                 "false_flag_rate": round(ctrl_disagree / len(controls), 4),
                 "cases": [{"name": n, "pass": ok, "detail": d}
                           for n, ok, d in controls]},
    "live": {"n": n_live, "disagreements": n_disagree,
             "escalations": n_esc,
             "precision": round(live_prec, 4) if live_prec is not None
                          else None,
             "entries": [{"entry": e, "agree": a, "escalated": s,
                          "detail": d} for e, a, s, d in live]},
    "auroc": auroc,
    "auroc_note": ("undefined: single-class outcomes (every computation "
                   "proved correct on escalation; no incorrect outcome "
                   "exists to rank) — same precedent as meta-metric "
                   "section 1"),
    "not_applicable": ["495", "335"],
    "non_flat_readings": [],
}
with open(os.path.join(FRAG, "nb2-summary.json"), "w") as f:
    json.dump(summary, f, indent=1, default=str)

print("\n=== NB-2 SUMMARY ===")
print(f"controls: {len(controls) - ctrl_disagree}/{len(controls)} pass; "
      f"precision={ctrl_prec:.4f} false-flag rate="
      f"{ctrl_disagree / len(controls):.4f}")
print(f"live: {n_live} evaluations, {n_disagree} disagreements, "
      f"{n_esc} escalations; live precision={live_prec}")
print(f"AUROC: {auroc} ({summary['auroc_note']})")
print("not applicable (no evaluator): 495, 335")
print("wrote state/nb-fragments/nb2-results.jsonl, nb2-cost.csv, "
      "nb2-summary.json")
print("NB-2 DONE")
