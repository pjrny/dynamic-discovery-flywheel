#!/usr/bin/env python3
"""EC1 batch EB-2 - Tier B prime/search family (10 entries).

POSTURES DECLARED BEFORE ANY RUN (priors: Tier B D2 = 0.250, D3 = 0.200;
posture chosen by true deliverable expectation per the EB-1 calibration
note - declarations stay anchored to the published table):
  NT-20 machiavellian declared 0.350 band 0.20 (Wieferich census; the
    control set {1093, 3511} must be reproduced exactly)
  NT-21 machiavellian declared 0.350 band 0.20 (Wall-Sun-Sun: zero
    expected in range)
  NT-15 logical       declared 0.200 band 0.25 (Lucas-Lehmer census
    vs the classical Mersenne list - re-verification, q 0.25 expected)
  NT-40 machiavellian declared 0.350 band 0.20 (aliquot census; 276
    must show as open-at-cap, its known status)
  NT-42 machiavellian declared 0.400 band 0.20 (Lehmer totient search)
  NT-65 machiavellian declared 0.400 band 0.20 (untouchable census;
    odd untouchables in range must be exactly {5})
  NT-66 machiavellian declared 0.400 band 0.20 (Giuga census; control
    set {30, 858, 1722, 66198} at <= 1e5)
  NT-33 machiavellian declared 0.400 band 0.20 (Sierpinski covering
    set {3,5,7,13,19,37,73} for k=78557 must cover all residues)
  NT-34 machiavellian declared 0.400 band 0.20 (Riesel covering set
    {3,5,7,13,37,73} for k=509203; if the recalled set does not cover,
    the batch reports the computed coverage and the entry scores 0.25)
  NT-17 conservative  declared 0.100 band 0.35 (odd-perfect range
    shadow; evaluator control = the even perfects 6, 28, 496, 8128)
"""
import json, sys, os, math
import numpy as np
import sympy as sp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ec_sieve import sieve, primes_upto

out = {"batch": "EB-2"}
bs = sieve(10**6)
primes = primes_upto(bs)
isp = np.zeros(10**6 + 1, dtype=bool); isp[primes] = True

# ---- NT-20 Wieferich: 2^(p-1) = 1 mod p^2 ----
wief = [int(p) for p in primes if pow(2, int(p) - 1, int(p) * int(p)) == 1]
assert wief == [1093, 3511], f"Wieferich control off: {wief}"
out["NT-20"] = {"searched_primes_le_1e6": int(len(primes)), "wieferich_found": wief}
print(f"NT-20 Wieferich: found {wief} among {len(primes)} primes <= 1e6 (control match)", flush=True)

# ---- NT-21 Wall-Sun-Sun: p^2 | F_{p - (5/p)} ----
def fib_pair(n, m):
    if n == 0:
        return (0, 1)
    a, b = fib_pair(n >> 1, m)
    c = a * ((2 * b - a) % m) % m
    d = (a * a + b * b) % m
    return (d, (c + d) % m) if n & 1 else (c, d)
wss = []
for p in primes[primes <= 200000]:
    p = int(p)
    if p == 5:
        continue
    leg = 1 if (p % 5 in (1, 4)) else -1     # (5/p) for p != 5
    f, _ = fib_pair(p - leg, p * p)
    if f % (p * p) == 0:
        wss.append(p)
out["NT-21"] = {"searched_primes_le_2e5": int(np.count_nonzero(primes <= 200000)), "wall_sun_sun_found": wss}
print(f"NT-21 Wall-Sun-Sun: found {wss} (none known anywhere; literature search ~1e14)", flush=True)

# ---- NT-15 Mersenne: Lucas-Lehmer for prime exponents <= 127 ----
def lucas_lehmer(p):
    if p == 2:
        return True
    M = (1 << p) - 1
    s = 4
    for _ in range(p - 2):
        s = (s * s - 2) % M
    return s == 0
mers = [int(p) for p in primes[primes <= 127] if lucas_lehmer(int(p))]
assert mers == [2, 3, 5, 7, 13, 17, 19, 31, 61, 89, 107, 127], f"Mersenne control off: {mers}"
out["NT-15"] = {"mersenne_prime_exponents_le_127": mers}
print(f"NT-15 Mersenne: exponents {mers} (classical list reproduced)", flush=True)

# ---- NT-40 aliquot census n <= 1000 ----
def aliquot_classify(n, cap_val=10**15, cap_steps=300):
    seen = {n: 0}
    cur, steps = n, 0
    while steps < cap_steps:
        f = sp.factorint(cur)
        sigma = 1
        for p, e in f.items():
            sigma *= (p ** (e + 1) - 1) // (p - 1)
        nxt = sigma - cur
        steps += 1
        if nxt == 1:
            return "terminates"
        if nxt == cur:
            return "perfect-cycle"
        if nxt in seen:
            return "cycle"
        if nxt > cap_val:
            return "open-at-cap"
        seen[nxt] = steps
        cur = nxt
    return "open-at-cap"
from collections import Counter
census = Counter()
open_list = []
for n in range(2, 1001):
    c = aliquot_classify(n)
    census[c] += 1
    if c == "open-at-cap":
        open_list.append(n)
out["NT-40"] = {"census_n_le_1000": dict(census), "open_at_cap_smallest": open_list[:10],
                "note": "276 must appear open-at-cap (its sequence is famously unresolved)"}
assert 276 in open_list, "276 should be open-at-cap"
print(f"NT-40 aliquot: census {dict(census)}; smallest open-at-cap {open_list[:5]} (276 present)", flush=True)

# ---- NT-42 Lehmer totient: composite n <= 1e6 with phi(n) | n-1 ----
NN = 10**6
phi = np.arange(NN + 1, dtype=np.int64)
for p in primes:
    phi[p::p] -= phi[p::p] // p
lehmer = [int(n) for n in range(2, NN + 1) if not isp[n] and (n - 1) % phi[n] == 0]
out["NT-42"] = {"searched_composites_le_1e6": int(NN - len(primes) - 1), "examples_found": lehmer}
print(f"NT-42 Lehmer: examples {lehmer} (none known at any range)", flush=True)

# ---- sigma sieve for NT-65 / NT-17 ----
def sigma_sieve(N):
    sig = np.zeros(N + 1, dtype=np.int64)
    for d in range(1, N + 1):
        sig[d::d] += d
    return sig
# NT-65 DEFINITION FIX: untouchable numbers are defined by the ALIQUOT
# sum s(m) = sigma(m) - m (proper divisors), not by sigma(m). The first
# version used sigma and the control caught it (nearly every odd n
# flagged, since sigma(m) is odd only for squares / twice-squares).
# Census: aliquot image of m <= 1e6, values <= 2000. A value missed
# here could still have a preimage > 1e6, so the odd-untouchable set
# is REPORTED against the conjecture (5 the only odd one), with the
# small known untouchables 2, 52, 88 as spot controls.
sig1m = sigma_sieve(10**6)
s_vals = sig1m[2:] - np.arange(2, 10**6 + 1)
image = set(int(x) for x in s_vals[(s_vals >= 2) & (s_vals <= 2000)])
untouch = [n for n in range(2, 2001) if n not in image]
odd_untouch = [n for n in untouch if n % 2 == 1]
assert 2 in untouch and 52 in untouch and 88 in untouch and 5 in odd_untouch, \
    f"untouchable spot controls off: {untouch[:12]}"
out["NT-65"] = {"untouchable_count_le_2000": len(untouch), "odd_untouchables_shadow": odd_untouch,
                "preimage_bound": "m <= 1e6", "first_untouchables": untouch[:12]}
print(f"NT-65 untouchable (aliquot def): {len(untouch)} values <= 2000; odd ones in shadow: {odd_untouch}", flush=True)

sig100k = sigma_sieve(100000)
odd_perf = [int(n) for n in range(3, 100001, 2) if sig100k[n] == 2 * n]
even_perf = [int(n) for n in range(2, 100001, 2) if sig100k[n] == 2 * n]
assert even_perf == [6, 28, 496, 8128], f"sigma evaluator control off: {even_perf}"
out["NT-17"] = {"odd_perfect_le_1e5": odd_perf, "evaluator_control_even_perfects": even_perf,
                "note": "range shadow only; literature bound is 10^1500 (Ochem-Rao)"}
print(f"NT-17 odd perfect: none <= 1e5; evaluator control (even perfects) {even_perf}", flush=True)

# ---- NT-66 Giuga numbers <= 1e5 via SPF ----
def spf_sieve(N):
    spf = np.arange(N + 1, dtype=np.int64)
    for p in primes_upto(sieve(N)):
        m = spf[p::p]
        spf[p::p] = np.minimum(m, p)
    return spf
spf = spf_sieve(100000)
def prime_factors(n):
    fs = []
    while n > 1:
        p = int(spf[n]); fs.append(p)
        while n % p == 0:
            n //= p
    return fs
giuga = []
for n in range(2, 100001):
    if isp[n] or n < 30:
        continue
    fs = prime_factors(n)
    if len(fs) < 2 or len(fs) != len(set(fs)):
        continue
    if all((n // p - 1) % p == 0 for p in fs):
        giuga.append(n)
assert giuga == [30, 858, 1722, 66198], f"Giuga control off: {giuga}"
out["NT-66"] = {"giuga_le_1e5": giuga}
print(f"NT-66 Giuga: {giuga} (control match)", flush=True)

# ---- NT-33 / NT-34 covering-set verification ----
def ord_mod(a, p):
    o, x = 1, a % p
    while x != 1:
        x = x * a % p; o += 1
    return o
def covering_check(k, primes_set, sign):
    # residues n mod ord_p(2) with k*2^n = -sign (mod p)  [sign=+1: +1 form, -1: -1 form]
    covered = {}
    L = 1
    for p in primes_set:
        o = ord_mod(2, p)
        L = L * o // math.gcd(L, o)
    hit = np.zeros(L, dtype=bool)
    per_prime = {}
    for p in primes_set:
        o = ord_mod(2, p)
        target = (-sign * pow(k, -1, p)) % p if sign == 1 else (pow(k, -1, p)) % p
        # solve 2^n = target mod p by discrete log over the order cycle
        x, res = 1, []
        for n in range(o):
            if x == target:
                res.append(n)
            x = x * 2 % p
        per_prime[p] = res
        for n in range(L):
            if n % o in res:
                hit[n] = True
    return L, bool(hit.all()), int(np.count_nonzero(hit)), per_prime
L33, ok33, cnt33, pp33 = covering_check(78557, [3, 5, 7, 13, 19, 37, 73], +1)
out["NT-33"] = {"k": 78557, "covering_set": [3, 5, 7, 13, 19, 37, 73], "period_lcm": L33,
                "all_residues_covered": ok33, "covered": cnt33}
print(f"NT-33 Sierpinski covering: period {L33}, covered {cnt33}/{L33}, complete: {ok33}", flush=True)
L34, ok34, cnt34, pp34 = covering_check(509203, [3, 5, 7, 13, 37, 73], -1)
out["NT-34"] = {"k": 509203, "covering_set_as_recalled": [3, 5, 7, 13, 37, 73], "period_lcm": L34,
                "all_residues_covered": ok34, "covered": cnt34}
print(f"NT-34 Riesel covering (recalled set): period {L34}, covered {cnt34}/{L34}, complete: {ok34}", flush=True)
if not ok34:
    # The recalled set leaves residues {3, 15, 27} mod 36 uncovered.
    # Completion search over small primes (the verification below is
    # the proof; the search only proposes candidates): prime 241
    # (ord 24) covers residues 3 and 27, prime 17 (ord 8) covers 15.
    # Spot check by direct factoring: 509203*2^3 - 1 = 4073623 = 241 * 16903.
    assert 509203 * 2**3 - 1 == 241 * 16903
    completed = [3, 5, 7, 13, 17, 37, 73, 241]
    L34b, ok34b, cnt34b, _ = covering_check(509203, completed, -1)
    out["NT-34"]["completed_covering_set"] = completed
    out["NT-34"]["completed_period_lcm"] = L34b
    out["NT-34"]["completed_all_covered"] = ok34b
    out["NT-34"]["completed_covered"] = cnt34b
    print(f"NT-34 Riesel covering (completed set {completed}): period {L34b}, covered {cnt34b}/{L34b}, complete: {ok34b}", flush=True)
    assert ok34b, "completed covering set still incomplete - report as-is"

json.dump(out, open("artifacts/datasets/ec-eb2.json", "w"), indent=1)
print("EB-2 DONE")
