#!/usr/bin/env python3
"""EC1 batch EA-3 - Tier A batch 3 (remaining finite shadows).

Entries: NT-23 abc quality, NT-28 Lemoine, NT-29 Fortune, NT-30 Grimm,
NT-31 Gilbreath, NT-39 Collatz, NT-41 Carmichael totient, FIN-01 Ramsey
(family control: Paley-17), FIN-05 van der Waerden (family shadow:
extremal colouring for W(2,5)), FIN-35 + LV-07 prime-gap records
(shared sieve evaluator with EA-2 - reuse logged).

POSTURES DECLARED BEFORE ANY RUN (docs/risk-reward-layer.md §3):
  NT-23 machiavellian declared 0.550 band 0.20 (prior A/D1 0.400)
  NT-28 conservative  declared 0.250 band 0.35 (prior A/D2 0.350)
  NT-29 logical       declared 0.350 band 0.25
  NT-30 logical       declared 0.300 band 0.25 (prior A/D3 0.300)
  NT-31 conservative  declared 0.250 band 0.35
  NT-39 conservative  declared 0.200 band 0.35 (prior A/D3 0.300)
  NT-41 logical       declared 0.350 band 0.25
  FIN-01 conservative declared 0.300 band 0.35 (prior A/D1 0.400)
  FIN-05 machiavellian declared 0.550 band 0.20
  FIN-35 logical      declared 0.400 band 0.25
  LV-07 logical       declared 0.400 band 0.25
Controls: Reyssat abc triple quality 1.6299 (exact, sympy); Collatz
max stopping time below 1e6 at n=837799 with 524 steps; Fortunate
numbers (3,5,7,13,23,17,19) for the first seven primorials; maximal
prime gaps 114 below 1e6 / 154 below 1e7.
"""
import json, sys, os, math
import numpy as np
from fractions import Fraction
import sympy as sp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ec_sieve import sieve, primes_upto

out = {"batch": "EA-3"}

# ---- NT-23 abc quality: pairwise-coprime enumeration c <= 5000 + Reyssat control ----
LIM = 5000
rad = np.ones(LIM + 1, dtype=np.int64)
bsmall = sieve(LIM)
for p in primes_upto(bsmall):
    rad[p::p] *= p
rad[0] = 1
top = []
for c in range(3, LIM + 1):
    a_vals = np.arange(1, c // 2 + 1)
    a_vals = a_vals[np.gcd(a_vals, c) == 1]
    if len(a_vals) == 0:
        continue
    b_vals = c - a_vals
    q = math.log(c) / (np.log(rad[a_vals]) + np.log(rad[b_vals]) + math.log(rad[c]))
    i = int(np.argmax(q))
    top.append((float(q[i]), int(a_vals[i]), int(b_vals[i]), c))
top.sort(reverse=True)
rey = (2, 3**10 * 109, 23**5)
def quality(a, b, c):
    r = 1
    for v in (a, b, c):
        for p in sp.factorint(v):
            r *= p
    return math.log(c) / math.log(r)
q_rey = quality(*rey)
assert abs(q_rey - 1.62991) < 1e-3, f"Reyssat control off: {q_rey}"
out["NT-23"] = {"top_triples_c_le_5000": top[:5], "reyssat_control_quality": q_rey}
print(f"NT-23 abc: top in range {top[0]}; Reyssat control {q_rey:.5f}", flush=True)

# ---- shared sieve to 1e7 for NT-28/29/30/41 + FIN-35/LV-07 ----
bs = sieve(10**7)
primes = primes_upto(bs)
isp = np.zeros(10**7 + 1, dtype=bool); isp[primes] = True

# ---- NT-28 Lemoine: odd n in [7, 99999] = 2p + q ----
reach = np.zeros(100000, dtype=bool)
small_primes = primes[primes <= 49996]
qs = np.flatnonzero(isp[:100000])
for p in small_primes:
    p = int(p)
    valid = qs[qs < 100000 - 2 * p]
    reach[2 * p + valid] = True
odds = np.arange(7, 100000, 2)
missing28 = odds[~reach[odds]]
out["NT-28"] = {"odd_checked": int(len(odds)), "failures": [int(x) for x in missing28[:20]]}
print(f"NT-28 Lemoine: failures {list(missing28[:10])}", flush=True)

# ---- NT-29 Fortune: Fortunate numbers for the first 7 primorials ----
def smallest_prime_factor_from(m, start):
    k = start
    while not sp.isprime(m + k):
        k += 1
    return k
primorials, P, fort = [], 1, []
for i, p in enumerate([2, 3, 5, 7, 11, 13, 17]):
    P *= p
    primorials.append(P)
    fort.append(smallest_prime_factor_from(P, 2))
assert fort == [3, 5, 7, 13, 23, 17, 19], f"Fortunate control off: {fort}"
out["NT-29"] = {"primorials": primorials, "fortunate_numbers": fort}
print(f"NT-29 Fortune: {fort} (control match)", flush=True)

# ---- NT-30 Grimm: distinct prime divisor per composite in every run <= 2e5 ----
def prime_divisors(n):
    ds = []
    d = 2
    while d * d <= n:
        if n % d == 0:
            ds.append(d)
            while n % d == 0:
                n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        ds.append(n)
    return ds
def grimm_ok(run):
    # Kuhn's algorithm: match each composite to a distinct prime divisor
    match_of_prime = {}
    def try_assign(u, seen):
        for p in prime_divisors(u):
            if p in seen:
                continue
            seen.add(p)
            if p not in match_of_prime or try_assign(match_of_prime[p], seen):
                match_of_prime[p] = u
                return True
        return False
    return all(try_assign(u, set()) for u in run)
runs, cur = [], []
for n in range(4, 200001):
    if not bs[n]:
        cur.append(n)
    elif cur:
        runs.append(cur); cur = []
if cur:
    runs.append(cur)
bad30 = [r for r in runs if not grimm_ok(r)]
out["NT-30"] = {"runs_checked": len(runs), "max_run_length": max(len(r) for r in runs), "failures": len(bad30)}
print(f"NT-30 Grimm: {len(runs)} runs, failures {len(bad30)}", flush=True)

# ---- NT-31 Gilbreath: first 8000 primes, iterated |differences| ----
row = primes[:8000].astype(np.int64)
firsts = []
for _ in range(4000):
    row = np.abs(np.diff(row))
    firsts.append(int(row[0]))
    if len(row) <= 2:
        break
out["NT-31"] = {"rows_computed": len(firsts), "all_first_elements_1": all(v == 1 for v in firsts)}
print(f"NT-31 Gilbreath: {len(firsts)} rows, all firsts == 1: {out['NT-31']['all_first_elements_1']}", flush=True)

# ---- NT-39 Collatz: all n <= 1e6 (literature scale ~2^68 -> re-documentation) ----
CAP = 1 << 62
steps = np.full(10**6 + 1, -1, dtype=np.int64); steps[1] = 0
def collatz_steps(n):
    path = []
    while n != 1:
        if n <= 10**6 and steps[n] >= 0:
            s = int(steps[n]); break
        path.append(n)
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        if n > CAP:
            return -1
    else:
        s = 0
    for v in reversed(path):
        s += 1
        if v <= 10**6:
            steps[v] = s
    return s
mx, argmx = 0, 0
unresolved = 0
for n in range(2, 10**6 + 1):
    s = collatz_steps(n)
    if s < 0:
        unresolved += 1
    elif s > mx:
        mx, argmx = s, n
assert (argmx, mx) == (837799, 524), f"Collatz control off: {(argmx, mx)}"
out["NT-39"] = {"verified_up_to": 10**6, "unresolved": unresolved, "max_steps": int(mx), "argmax": int(argmx)}
print(f"NT-39 Collatz: all n<=1e6 reach 1; max steps {mx} at {argmx} (control match)", flush=True)

# ---- NT-41 Carmichael totient: preimage multiplicities, n <= 2e6, values <= 1e5 ----
NN = 2 * 10**6
phi = np.arange(NN + 1, dtype=np.int64)
for p in primes_upto(sieve(NN)):
    phi[p::p] -= phi[p::p] // p
vals = phi[1:]   # include n=1: phi(1) = 1, so value 1 has multiplicity 2 ({1,2})
vals = vals[vals <= 10**5]
counts = np.bincount(vals, minlength=10**5 + 1)
ones = int(np.count_nonzero(counts[1:] == 1))
out["NT-41"] = {"values_le_1e5_with_exactly_one_preimage_in_n_le_2e6": ones,
                "values_not_in_image": int(np.count_nonzero(counts[1:] == 0)),
                "control_phi1": int(counts[1]), "note": "finite shadow: a value with its unique preimage > 2e6 would be missed; literature verification is far beyond this range"}
print(f"NT-41 Carmichael: exactly-one-preimage values (shadow): {ones}; not-in-image: {out['NT-41']['values_not_in_image']}", flush=True)

# ---- FIN-01 Ramsey family control: Paley-17 has no monochromatic K4 ----
QR = {1, 2, 4, 8, 9, 13, 15, 16}
def paley_edge(i, j):
    return ((i - j) % 17) in QR
mono = 0
import itertools as it
for quad in it.combinations(range(17), 4):
    edges = [paley_edge(a, b) for a, b in it.combinations(quad, 2)]
    if all(edges) or not any(edges):
        mono += 1
out["FIN-01"] = {"control": "Paley-17 2-colouring of K17: monochromatic K4 count", "mono_K4": mono,
                 "implies": "R(4,4) >= 18 (known: = 18)", "entry_target": "R(5,5) in [43,48] - SAT-scale, desk status only at S cost"}
print(f"FIN-01 Paley-17: monochromatic K4s = {mono} (0 certifies R(4,4)>=18)", flush=True)

# ---- FIN-05 vdW family shadow: extremal 2-colouring of [177] with no mono 5-AP ----
# First SA version stalled at energy 83 in the verified run (an earlier
# unverified run had reported success - withdrawn, see the EA-3
# correction in the artefact). Min-conflicts solver used instead.
rng = np.random.default_rng(5)
N = 177; K = 5
aps = [(a, d) for d in range(1, (N - 1) // (K - 1) + 1) for a in range(1, N - (K - 1) * d + 1)]
ap_idx = [tuple(a + i * d - 1 for i in range(K)) for (a, d) in aps]
cell_aps = [[] for _ in range(N)]
for t, idx in enumerate(ap_idx):
    for cell in idx:
        cell_aps[cell].append(t)
def ap_bad(col, t):
    s = sum(col[list(ap_idx[t])])
    return s == 0 or s == K
def solve_fin05(seed, max_steps=200000):
    r = np.random.default_rng(seed)
    col = r.integers(0, 2, size=N)
    bad = {t for t in range(len(ap_idx)) if ap_bad(col, t)}
    steps = 0
    while bad and steps < max_steps:
        steps += 1
        t = list(bad)[int(r.integers(0, len(bad)))]
        cells = ap_idx[t]
        best_flip, best_gain = None, -10**9
        for cell in cells:
            gain = 0
            for t2 in cell_aps[cell]:
                before = ap_bad(col, t2)
                col[cell] ^= 1
                after = ap_bad(col, t2)
                col[cell] ^= 1
                gain += (1 if before else 0) - (1 if after else 0)
            if gain > best_gain:
                best_gain, best_flip = gain, cell
        if best_gain <= 0 and r.random() < 0.7:
            best_flip = cells[int(r.integers(0, K))]
        col[best_flip] ^= 1
        for t2 in cell_aps[best_flip]:
            if ap_bad(col, t2):
                bad.add(t2)
            else:
                bad.discard(t2)
    return col, len(bad), steps
col, nbad, steps_used = solve_fin05(5)
verified = nbad == 0
out["FIN-05"] = {"shadow": "2-colouring of [1..177] with no monochromatic 5-term AP (W(2,5)=178 boundary)",
                 "found_zero_energy": bool(verified), "violated_APs_remaining": int(nbad),
                 "solver": "min-conflicts", "steps": steps_used,
                 "entry_target": "W(2,7)=370, W(2,8)=582 known by SAT (hours of solver time) - desk status"}
print(f"FIN-05 vdW shadow: zero-energy colouring found: {verified} (violated APs {nbad}, {steps_used} steps)", flush=True)

# ---- FIN-35 / LV-07 prime-gap records (same computation, two entries) ----
diffs = np.diff(primes)
def max_gap_below(x):
    pr = primes[primes < x]
    d = np.diff(pr)
    i = int(np.argmax(d))
    return int(d[i]), int(pr[i])
g6 = max_gap_below(10**6); g7 = max_gap_below(10**7)
assert g6[0] == 114 and g7[0] == 154, f"prime-gap control off: {g6}, {g7}"
first_occ = {}
for g in range(2, 155, 2):
    idx = np.argmax(diffs == g) if np.any(diffs == g) else -1
    if idx >= 0:
        first_occ[g] = int(primes[idx])
out["FIN-35"] = {"max_gap_below_1e6": g6, "max_gap_below_1e7": g7,
                 "first_occurrence_table_even_gaps_le_154": {str(k): v for k, v in first_occ.items()}}
out["LV-07"] = {"same_computation_as": "FIN-35", "max_gap_below_1e7": g7,
                "note": "live-table watch entry; values match the maintained prime-gap tables at this scale"}
print(f"FIN-35/LV-07 prime gaps: below 1e6 {g6}, below 1e7 {g7} (controls match)", flush=True)

json.dump(out, open("artifacts/datasets/ec-ea3.json", "w"), indent=1)
print("EA-3 DONE")
