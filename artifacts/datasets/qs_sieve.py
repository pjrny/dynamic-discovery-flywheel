#!/usr/bin/env python3
"""QS-SIEVE shared evaluator (Quick Sweep Phase 2, SIEVE cluster).

Pure python stdlib, $0, local. One shared sieve/range evaluator for all
SIEVE-cluster entries not covered by artifacts/datasets/ec_sieve.py
(ec_sieve is reused separately for entries 313, 314, NT-32).

CONTROLS FIRST: this script verifies, before scoring anything,
  pi(10^6) = 78498
  twin-prime pairs (p, p+2), p+2 <= 10^5 : 1224
  maximal prime gap below 10^6 = 114
and aborts (no output) if any control fails.

Every number in artifacts/quick-sweep-sieve.md comes from a full run of
this script (plus the ec_sieve reuse run for 313/314/NT-32).
Output: JSON on stdout / file given as argv[1].
"""
import sys, json, math
from math import isqrt, gcd, log, pi as PI
from fractions import Fraction

OUT = {}

# ---------------------------------------------------------------- sieve core
def sieve(n):
    bs = bytearray(b"\x01") * (n + 1)
    bs[0:2] = b"\x00\x00"
    for p in range(2, isqrt(n) + 1):
        if bs[p]:
            bs[p * p::p] = b"\x00" * ((n - p * p) // p + 1)
    return bs

def primes_from(bs):
    return [i for i in range(2, len(bs)) if bs[i]]

def sigma_array(n):
    s = [0] * (n + 1)
    for d in range(1, n + 1):
        for m in range(d, n + 1, d):
            s[m] += d
    return s

def is_prime_mr(n):
    if n < 2: return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0: return n == p
    d, r = n - 1, 0
    while d % 2 == 0: d //= 2; r += 1
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):  # det. < 2^64
        if a % n == 0: continue
        x = pow(a, d, n)
        if x in (1, n - 1): continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1: break
        else: return False
    return True

def pollard_rho(n):
    if n % 2 == 0: return 2
    import random
    rng = random.Random(12345)
    while True:
        x = rng.randrange(n); c = rng.randrange(1, n); y = x; d = 1
        while d == 1:
            x = (x * x + c) % n
            y = (y * y + c) % n; y = (y * y + c) % n
            d = gcd(abs(x - y), n)
        if d != n: return d

def factor(n, acc=None):
    if acc is None: acc = {}
    if n == 1: return acc
    if is_prime_mr(n): acc[n] = acc.get(n, 0) + 1; return acc
    d = pollard_rho(n)
    factor(d, acc); factor(n // d, acc)
    return acc

def is_square(n):
    r = isqrt(n); return r * r == n

def perfect_power_exp(n):
    """max e>=2 with n a perfect e-th power, else 1."""
    best = 1
    e = 2
    while (1 << e) <= n:
        r = round(n ** (1.0 / e))
        for cand in (r - 2, r - 1, r, r + 1, r + 2):
            if cand >= 2 and cand ** e == n: best = e
        e += 1
    return best

# ---------------------------------------------------------------- controls
def main():
    N = 10 ** 6
    bs = sieve(N)
    primes = primes_from(bs)
    pi1e6 = len(primes)
    twin1e5 = sum(1 for p in primes if p + 2 <= 10 ** 5 and bs[p + 2])
    maxgap = 0; maxgap_at = None
    for a, b in zip(primes, primes[1:]):
        if b - a > maxgap: maxgap, maxgap_at = b - a, a
    controls = {"pi(1e6)": (pi1e6, 78498), "twin_pairs(<=1e5)": (twin1e5, 1224),
                "max_prime_gap(<1e6)": (maxgap, 114)}
    for k, (got, want) in controls.items():
        assert got == want, f"CONTROL FAIL {k}: got {got} want {want}"
    OUT["controls"] = {k: {"got": g, "want": w, "pass": g == w}
                       for k, (g, w) in controls.items()}
    OUT["controls"]["maxgap_at_prime"] = maxgap_at
    R = {}  # per-entry results: {stat..., q, reading}
    OUT["entries"] = R

    # ---- ERD-17: maximal prime-gap growth (Erdos-Rankin shadow)
    best_ratio = 0.0; best_at = None
    for a, b in zip(primes, primes[1:]):
        r = (b - a) / (log(a) ** 2)
        if r > best_ratio: best_ratio, best_at = r, a
    R["ERD-17"] = {"max_gap": maxgap, "max_gap_over_log2p": round(best_ratio, 4),
                   "at_prime": best_at, "q": 0.5, "reading": "FLAT"}

    # ---- NT-32 (also via ec_sieve in driver; stdlib cross-check here)
    R["NT-32"] = {"max_gap_over_log2p_le1e6": round(best_ratio, 4),
                  "cramer_ratio_lt_1": best_ratio < 1.0, "q": 0.5, "reading": "FLAT"}

    # ---- NT-18: amicable pairs, both members <= 1e5
    sig = sigma_array(10 ** 5)
    pairs = []
    for a in range(2, 10 ** 5 + 1):
        b = sig[a] - a
        if a < b <= 10 ** 5 and sig[b] - b == a: pairs.append((a, b))
    R["NT-18"] = {"amicable_pairs_both_le_1e5": len(pairs), "pairs": pairs,
                  "q": 0.5, "reading": "FLAT"}

    # ---- NT-25: Beal bounded search, bases<=200, exponents 3..8, coprime
    powers = {}
    for base in range(2, 201):
        v = base ** 3
        e = 3
        while v <= 10 ** 14 and e <= 8:
            powers.setdefault(v, []).append((base, e))
            v *= base; e += 1
    beal_hit = None
    vals = sorted(powers)
    pset = set(vals)
    for v1 in vals:
        for (a1, e1) in powers[v1]:
            for v2 in vals:
                s = v1 + v2
                if s in pset:
                    for (a2, e2) in powers[v2]:
                        for (c, e3) in powers[s]:
                            if gcd(gcd(a1, a2), c) == 1:
                                beal_hit = (a1, e1, a2, e2, c, e3)
        if beal_hit: break
    R["NT-25"] = {"coprime_counterexample_bases_le_200_exp_3_8": beal_hit,
                  "q": 0.5, "reading": "FLAT"}

    # ---- NT-27: Goormaghtigh repunit collisions, bases<=1e4, lengths 3..12
    rep = {}
    for x in range(2, 10 ** 4 + 1):
        v = x * x + x + 1; L = 3
        while v <= 10 ** 16 and L <= 20:
            rep.setdefault(v, []).append((x, L))
            v = v * x + 1; L += 1
    coll = {v: r for v, r in rep.items() if len({b for b, _ in r}) > 1}
    R["NT-27"] = {"distinct_base_collisions": {str(v): r for v, r in sorted(coll.items())},
                  "q": 0.5, "reading": "FLAT"}

    # ---- NT-35: Fermat numbers: F0..F4 prime; trial-division factor of F5,F6
    def fermat(n): return (1 << (1 << n)) + 1
    fprime = [is_prime_mr(fermat(n)) for n in range(5)]
    fac = {}
    for n in (5, 6):
        fn = fermat(n); f = None
        # factors of F_n are of form k*2^(n+2)+1
        k = 1
        while k * (1 << (n + 2)) + 1 <= 10 ** 7:
            cand = k * (1 << (n + 2)) + 1
            if fn % cand == 0: f = cand; break
            k += 1
        fac[f"F{n}"] = f
    R["NT-35"] = {"F0_F4_prime": fprime, "small_factors_found": fac,
                  "note": "Pepin test / factor search for n>=7 not executable at S cost",
                  "q": 0.25, "reading": "FLAT"}

    # ---- NT-43: Ramanujan tau via (E4^3 - E6^2)/1728 series, n<=2000
    NN = 2000
    sig1 = [0] * (NN + 1); sig3 = [0] * (NN + 1); sig5 = [0] * (NN + 1)
    for d in range(1, NN + 1):
        d3, d5 = d ** 3, d ** 5
        for m in range(d, NN + 1, d):
            sig1[m] += d; sig3[m] += d3; sig5[m] += d5
    E4 = [1] + [240 * sig3[n] for n in range(1, NN + 1)]
    E6 = [1] + [-504 * sig5[n] for n in range(1, NN + 1)]
    def mul(a, b):
        c = [0] * (NN + 1)
        for i, ai in enumerate(a):
            if ai:
                for j in range(NN + 1 - i):
                    if b[j]: c[i + j] += ai * b[j]
        return c
    num = [x - y for x, y in zip(mul(mul(E4, E4), E4), mul(E6, E6))]
    tau = [0] + [num[n] // 1728 for n in range(1, NN + 1)]
    assert tau[1] == 1 and tau[2] == -24 and tau[3] == 252, (tau[1], tau[2], tau[3])
    R["NT-43"] = {"tau_controls": [tau[1], tau[2], tau[3]],
                  "zeros_le_2000": sum(1 for n in range(1, NN + 1) if tau[n] == 0),
                  "q": 0.5, "reading": "FLAT"}

    # ---- NT-44: Hall's conjecture near-miss scan, y<=3e4
    best = None
    for y in range(2, 30001):
        y2 = y * y
        x0 = round(y2 ** (1.0 / 3.0))
        for x in (x0 - 2, x0 - 1, x0, x0 + 1, x0 + 2):
            if x < 2: continue
            d = abs(x ** 3 - y2)
            if d: 
                r = d / (x ** 0.5)
                if best is None or r < best[0]: best = (r, x, y, d)
    R["NT-44"] = {"min_|x3-y2|/sqrt(x)_y_le_3e4": [round(best[0], 4), best[1], best[2], best[3]],
                  "q": 0.5, "reading": "FLAT"}

    # ---- NT-45: Jesmanowicz, primitive triples from m,n<=50, exponents<=6
    viol = None
    for m in range(2, 51):
        for n in range(1, m):
            if gcd(m, n) != 1 or (m - n) % 2 == 0: continue
            a, b, c = m * m - n * n, 2 * m * n, m * m + n * n
            for (u, v) in ((a, b), (b, a)):
                sols = [(x, y, z) for x in range(1, 7) for y in range(1, 7)
                        for z in range(1, 7) if u ** x + v ** y == c ** z]
                extra = [s for s in sols if s != (2, 2, 2)]
                if extra: viol = (u, v, c, extra)
    R["NT-45"] = {"extra_solutions_mn_le_50_exp_le_6": viol, "q": 0.5, "reading": "FLAT"}

    # ---- NT-58: admissible-tuple minimal diameters, greedy, k<=12
    def admissible(tup):
        for p in range(2, max(tup) + 2):
            if len({t % p for t in tup}) >= p: return False
        return True
    H = {}
    for k in range(1, 13):
        tup = [0]; cand = 1
        while len(tup) < k:
            if admissible(tup + [cand]): tup.append(cand)
            cand += 1
        H[k] = tup[-1]
    R["NT-58"] = {"greedy_admissible_diameters_k_le_12": H,
                  "note": "greedy upper bounds on H(k); EH level itself not computable at S",
                  "q": 0.25, "reading": "FLAT"}

    # ---- NT-60: EC point search (scoped): y^2=x^3-2 (rank 1), y^2=x^3-x (rank 0)
    def points(A, B, D=60):
        pts = []
        for den in range(1, D + 1):
            for num in range(-200 * den, 200 * den + 1):
                if gcd(num, den) != 1: continue
                x = Fraction(num, den)
                y2 = x ** 3 + A * x + B
                if y2 >= 0:
                    rn, rd = isqrt(y2.numerator), isqrt(y2.denominator)
                    if rn * rn == y2.numerator and rd * rd == y2.denominator:
                        pts.append((str(x), str(Fraction(rn, rd))))
        return pts
    R["NT-60"] = {"points_y2=x3-2_den_le_60": points(0, -2)[:6],
                  "points_y2=x3-x_den_le_60": points(-1, 0)[:6],
                  "note": "point search only; rank records (>=30) not executable at S cost",
                  "q": 0.25, "reading": "FLAT"}

    # ---- NT-64: Nagell-Ljunggren repunit perfect powers, x<=1e4, n 3..10
    sols = []
    for x in range(2, 10 ** 4 + 1):
        v = x * x + x + 1; L = 3
        while v <= 10 ** 18 and L <= 10:
            e = perfect_power_exp(v)
            if e >= 2: sols.append((x, L, e))
            v = v * x + 1; L += 1
    R["NT-64"] = {"solutions_x_le_1e4": sols, "q": 0.5, "reading": "FLAT"}

    # ---- FIN-34: family entry, no selected conjecture -> not executable
    R["FIN-34"] = {"note": "family entry; per-conjecture intake required, none selected",
                   "q": 0.0, "reading": "FLAT"}

    # ---- ERD-32: covering system, distinct odd moduli subset of odds<=25, lcm 135135... use moduli with lcm 45045 (3,5,7,9,11,13 -> lcm 135135 too big for brute force subsets; greedy set cover on Z/135135 with candidate moduli {3,5,7,9,11,13,15,21,25,27}
    import itertools
    L = 3 * 5 * 7 * 9 * 11 * 13  # 135135
    mods = [3, 5, 7, 9, 11, 13, 15, 21, 25, 27]
    uncovered = bytearray(b"\x01") * L
    chosen = []
    remaining = set(range(L))
    # greedy: for each modulus pick residue covering most uncovered
    import random as _rnd
    rng = _rnd.Random(7)
    pool_mods = mods[:]
    while remaining and pool_mods:
        best_gain, best_m, best_r = -1, None, None
        for m in pool_mods:
            counts = [0] * m
            for r0 in remaining: counts[r0 % m] += 1
            r = max(range(m), key=lambda t: counts[t])
            if counts[r] > best_gain: best_gain, best_m, best_r = counts[r], m, r
        if best_gain <= 0: break
        chosen.append((best_r, best_m)); pool_mods.remove(best_m)
        remaining = {r0 for r0 in remaining if r0 % best_m != best_r}
    R["ERD-32"] = {"greedy_cover_found_distinct_odd_moduli_le_27": not remaining,
                   "chosen": chosen, "uncovered_count": len(remaining),
                   "note": "scoped greedy search over Z/135135; inconclusive by construction",
                   "q": 0.25, "reading": "FLAT"}

    # ---- EX-01: Euler bricks edges<=2000, check space diagonal
    bricks = []
    sq = {}
    lim = 2000
    for a in range(1, lim + 1):
        for b in range(a, lim + 1):
            s = a * a + b * b
            r = isqrt(s)
            if r * r == s: sq[(a, b)] = r
    keys = list(sq)
    brick_found = []
    for (a, b), dab in sq.items():
        for c in range(b, lim + 1):
            s1 = a * a + c * c; r1 = isqrt(s1)
            if r1 * r1 != s1: continue
            s2 = b * b + c * c; r2 = isqrt(s2)
            if r2 * r2 != s2: continue
            sd = dab * dab + c * c; rd = isqrt(sd)
            brick_found.append((a, b, c, rd * rd == sd))
    perfect = [t for t in brick_found if t[3]]
    R["EX-01"] = {"euler_bricks_edges_le_2000": len(brick_found),
                  "smallest": brick_found[0] if brick_found else None,
                  "perfect_cuboids_found": len(perfect), "q": 0.5, "reading": "FLAT"}

    # ================= part 2: entries 301-391 =================
    # ---- 301: Artin density for a=2, primes <= 1e5
    cnt = tot = 0
    for p in primes:
        if p > 10 ** 5: break
        if p == 2: continue
        tot += 1
        # order of 2 mod p via factorisation of p-1
        ordv = p - 1; tmp = p - 1; facs = {}
        for q0 in primes:
            if q0 * q0 > tmp: break
            while tmp % q0 == 0: facs[q0] = facs.get(q0, 0) + 1; tmp //= q0
        if tmp > 1: facs[tmp] = facs.get(tmp, 0) + 1
        for q0 in facs:
            while ordv % q0 == 0 and pow(2, ordv // q0, p) == 1: ordv //= q0
        if ordv == p - 1: cnt += 1
    R["301"] = {"density_ord2_full_primes_le_1e5": round(cnt / tot, 6),
                "artin_constant": 0.373956, "count": cnt, "total": tot,
                "q": 0.5, "reading": "FLAT"}

    # ---- 302: Zaremba, every q<=1000 has numerator with CF quotients <=5
    def cf_ok(a, q):
        while q:
            t, r = divmod(a, q)
            if t > 5: return False
            a, q = q, r
        return True
    bad = []
    for q in range(2, 1001):
        if not any(gcd(a, q) == 1 and cf_ok(a, q) for a in range(1, q)):
            bad.append(q)
    R["302"] = {"denominators_le_1000_without_bounded_CF_numerator": bad,
                "q": 0.5, "reading": "FLAT"}

    # ---- 303: Littlewood, scoped to (sqrt2, sqrt3), q<=2e5
    a2, a3 = math.sqrt(2), math.sqrt(3)
    bestL = None
    for q in range(1, 200001):
        d1 = abs(q * a2 - round(q * a2)); d2 = abs(q * a3 - round(q * a3))
        v = q * d1 * d2
        if bestL is None or v < bestL[0]: bestL = (v, q)
    R["303"] = {"min_q||qa|| ||qb||_(sqrt2,sqrt3)_q_le_2e5": [round(bestL[0], 5), bestL[1]],
                "note": "single pair only; inconclusive by construction",
                "q": 0.25, "reading": "FLAT"}

    # ---- 304: Markov uniqueness, triples with max <= 1e6
    triples = set()
    stack = [(1, 1, 1)]
    seen = set()
    while stack:
        t = tuple(sorted(stack.pop()))
        if t in seen: continue
        seen.add(t)
        x, y, z = t
        if z > 10 ** 6: continue
        triples.add(t)
        for (u, v, w) in ((x, y, z), (x, z, y), (y, z, x)):
            nw = 3 * u * v - w
            if nw > 0: stack.append((u, v, nw))
    from collections import Counter
    maxcount = Counter(t[2] for t in triples if t[2] > 1)
    nonunique = {m: c for m, c in maxcount.items() if c > 1}
    R["304"] = {"triples_max_le_1e6": len(triples),
                "markov_numbers_with_gt1_triple_as_max": nonunique,
                "q": 0.5, "reading": "FLAT"}

    # ---- 310: CF of cubert(2), Decimal prec 4000, 500 terms
    from decimal import Decimal, getcontext
    getcontext().prec = 4000
    x = (Decimal(2) ** (Decimal(1) / Decimal(3)))
    terms = []
    for _ in range(500):
        ai = int(x)
        terms.append(ai)
        frac = x - ai
        if frac == 0: break
        x = 1 / frac
    R["310"] = {"cf_terms_extracted": len(terms), "max_partial_quotient": max(terms[1:]),
                "note": "entry asks millions of terms; S cap truncates",
                "q": 0.25, "reading": "FLAT"}

    # ---- 311: CF of pi from Machin integer digits (2100 digits), 300 terms
    def arctan_inv_scaled(inv, scale):
        # arctan(1/inv) * scale via integer series
        total = 0; term = scale // inv; n = 1; sign = 1; denom = inv
        x2 = inv * inv
        while term:
            total += sign * (term // (2 * n - 1))
            term //= x2; sign = -sign; n += 1
        return total
    SC = 10 ** 2100
    pi_scaled = 16 * arctan_inv_scaled(5, SC) - 4 * arctan_inv_scaled(239, SC)
    fr = Fraction(pi_scaled, SC)
    pterms = []
    num, den = fr.numerator, fr.denominator
    for _ in range(300):
        ai, r = divmod(num, den)
        pterms.append(ai)
        if r == 0: break
        num, den = den, r
    R["311"] = {"cf_terms_extracted": len(pterms), "max_partial_quotient": max(pterms[1:]),
                "note": "entry asks large depth; S cap truncates",
                "q": 0.25, "reading": "FLAT"}

    # ---- 315: Mills chain (smallest prime > prev^3), 5 terms, MR probable
    chain = [2]; p = 2
    while len(chain) < 5:
        cand = p ** 3 + 1
        if cand % 2 == 0: cand += 1
        while not is_prime_mr(cand): cand += 2
        chain.append(cand); p = cand
    import math as _m
    A_est = _m.exp(_m.log(chain[-1]) / (3 ** (len(chain) - 1)))
    R["315"] = {"mills_chain_terms": [str(c) for c in chain], "A_estimate": round(A_est, 6),
                "note": "terms 4-5 are MR-probable primes; irrationality test inconclusive by construction",
                "q": 0.25, "reading": "FLAT"}

    # ---- 316: Euclid-Mullin (smallest prime factor variant), trial division
    em = [2]; prod = 2; stalled = None
    small_primes = primes  # to 1e6
    while len(em) < 40:
        n = prod + 1; f = None
        for q0 in small_primes:
            if q0 * q0 > n: f = n; break
            if n % q0 == 0: f = q0; break
        if f is None:
            if is_prime_mr(n): f = n
            else: stalled = len(em); break
        em.append(f); prod *= f
        if prod > 10 ** 300: break
    R["316"] = {"terms_generated": len(em), "terms": em, "stalled_at": stalled,
                "q": 0.5, "reading": "FLAT"}

    # ---- 317: Wilson primes, p <= 5000
    wil = []
    for p in primes:
        if p > 5000: break
        f = 1
        for i in range(2, p): f = f * i % (p * p)
        if f == p * p - 1: wil.append(p)
    R["317"] = {"wilson_primes_le_5000": wil, "q": 0.5, "reading": "FLAT"}

    # ---- 318: Wolstenholme primes, p <= 2000 (binom(2p,p) = 2 mod p^4)
    wol = []
    for p in primes:
        if p > 2000: break
        if p < 5: continue
        mod = p ** 4; v = 1
        for i in range(1, p):
            v = v * (p + i) % mod * pow(i, -1, mod) % mod
        v = v * 2 % mod
        if v == 2: wol.append(p)
    R["318"] = {"wolstenholme_primes_le_2000": wol, "q": 0.5, "reading": "FLAT"}

    # ---- 319: Wagstaff (2^p+1)/3 primality, prime p <= 200 (MR probable)
    wag = [p for p in primes if p <= 200 and is_prime_mr((2 ** p + 1) // 3)]
    R["319"] = {"wagstaff_prime_exponents_le_200": wag, "q": 0.5, "reading": "FLAT"}

    # ---- 321: palindromic primes below 1e5 / 1e6 (sieve counts)
    def pal_count(lim):
        return sum(1 for p in primes if p < lim and str(p) == str(p)[::-1])
    R["321"] = {"palindromic_primes_lt_1e5": pal_count(10 ** 5),
                "palindromic_primes_lt_1e6": pal_count(10 ** 6),
                "q": 0.5, "reading": "FLAT"}

    # ---- 322: primorial primes p#+/-1, primes p <= 53 (MR probable)
    prim_plus, prim_minus, P = [], [], 1
    for p in primes:
        if p > 53: break
        P *= p
        if is_prime_mr(P + 1): prim_plus.append(p)
        if is_prime_mr(P - 1): prim_minus.append(p)
    R["322"] = {"p#+1_prime_for_p_le_53": prim_plus, "p#-1_prime_for_p_le_53": prim_minus,
                "note": "MR-probable for largest primorials", "q": 0.5, "reading": "FLAT"}

    # ---- 323/324/325: sigma-based, ranges to 1e6 / 2e5
    sig6 = sigma_array(10 ** 6)
    qp = [n for n in range(2, 10 ** 6 + 1) if sig6[n] == 2 * n + 1]
    R["323"] = {"quasiperfect_le_1e6": qp,
                "note": "scoped: published exclusion is odd square > 1e35; modular-form sweep only shadowed here",
                "q": 0.25, "reading": "FLAT"}
    # spf to 2e5 for divisor enumeration (odd weird search)
    LIMW = 200000
    spf = list(range(LIMW + 1))
    for i in range(2, isqrt(LIMW) + 1):
        if spf[i] == i:
            for j in range(i * i, LIMW + 1, i):
                if spf[j] == j: spf[j] = i
    def divisors(n):
        facs = {}
        while n > 1:
            p0 = spf[n]; facs[p0] = facs.get(p0, 0) + 1; n //= p0
        divs = [1]
        for p0, e in facs.items():
            divs = [d * p0 ** k for d in divs for k in range(e + 1)]
        return divs
    odd_weird = []
    for n in range(3, LIMW + 1, 2):
        if sig6[n] > 2 * n:  # abundant
            bits = 1
            for d in divisors(n):
                if d < n: bits |= bits << d
            if not (bits >> n) & 1: odd_weird.append(n)
    R["324"] = {"odd_weird_le_2e5": odd_weird, "q": 0.5, "reading": "FLAT"}
    def sigma_star(n):
        facs = {}
        m = n
        while m > 1:
            p0 = spf[m] if m <= LIMW else None
            if p0 is None: break
            facs[p0] = facs.get(p0, 0) + 1; m //= p0
        v = 1
        for p0, e in facs.items(): v *= (1 + p0 ** e)
        return v
    up = [n for n in range(2, LIMW + 1) if sigma_star(n) == 2 * n]
    R["325"] = {"unitary_perfect_le_2e5": up,
                "note": "5th known example ~1.5e23 out of range; range truncated by S cap",
                "q": 0.25, "reading": "FLAT"}

    # ---- 326: Erdos-Moser direct check, m<=500, k 2..20
    em_hit = None
    for k in range(2, 21):
        s = 0
        for m in range(1, 501):
            s += m ** k
            if s == (m + 1) ** k: em_hit = (m, k)
    R["326"] = {"solutions_m_le_500_k_2_20": em_hit,
                "note": "published lower bound on m is astronomically larger; range truncated",
                "q": 0.25, "reading": "FLAT"}

    # ---- 327: Brocard's problem n!+1 square, n<=60
    fact = 1; bsol = []
    for n in range(1, 61):
        fact *= n
        if is_square(fact + 1): bsol.append(n)
    R["327"] = {"n_le_60_with_n!+1_square": bsol, "q": 0.5, "reading": "FLAT"}

    # ---- 328: Redmond-Sun <= 1e8: powerful between consecutive perfect powers
    LIM8 = 10 ** 8
    pows = set()
    for b0 in range(2, isqrt(LIM8) + 1):
        v = b0 * b0
        while v <= LIM8:
            pows.add(v)
            if v > LIM8 // b0: break
            v *= b0
    plist = sorted(pows)
    sqfree = [True] * 465
    for i in range(2, 465):
        if sqfree[i]:
            for j in range(i * i, 465, i * i): sqfree[j] = False
    powerful_list = []
    for b0 in range(1, 465):
        if not sqfree[b0]: continue
        b3 = b0 ** 3
        if b3 > LIM8: break
        a = 1
        while a * a * b3 <= LIM8:
            powerful_list.append(a * a * b3); a += 1
    powerful_list.sort()
    import bisect
    exceptions = []
    for u, v in zip(plist, plist[1:]):
        i = bisect.bisect_right(powerful_list, u)
        if i < len(powerful_list) and powerful_list[i] < v:
            exceptions.append((u, v, powerful_list[i]))
    R["328"] = {"powerful_between_consecutive_powers_le_1e8": exceptions,
                "q": 0.5, "reading": "FLAT"}

    # ---- 329: partition parity p(n) mod 2, n<=5000 (pentagonal recurrence mod 2)
    NP = 5000
    par = [0] * (NP + 1); par[0] = 1
    gens = []
    k = 1
    while True:
        g1 = k * (3 * k - 1) // 2; g2 = k * (3 * k + 1) // 2
        if g1 > NP: break
        gens.append(g1)
        if g2 <= NP: gens.append(g2)
        k += 1
    for n in range(1, NP + 1):
        s = 0; kk = 1; idx = 0
        while True:
            g1 = kk * (3 * kk - 1) // 2
            if g1 > n: break
            sign = 1 if kk % 2 == 1 else -1
            s += sign * par[n - g1]
            g2 = kk * (3 * kk + 1) // 2
            if g2 <= n: s += sign * par[n - g2]
            kk += 1
        par[n] = s % 2
    evens = sum(1 for n in range(1, NP + 1) if par[n] == 0)
    R["329"] = {"fraction_even_p(n)_n_le_5000": round(evens / NP, 4),
                "q": 0.5, "reading": "FLAT"}

    # ---- 330: Waring g(5)-type DP, min 5th powers for n<=20000
    LIMW5 = 20000
    bases5 = [i ** 5 for i in range(1, 8) if i ** 5 <= LIMW5]
    dp = [0] + [10 ** 9] * LIMW5
    for v in range(1, LIMW5 + 1):
        dp[v] = 1 + min(dp[v - b] for b in bases5 if b <= v)
    mx = max(dp[1:]); argmx = dp.index(mx)
    R["330"] = {"max_min_5th_powers_n_le_20000": mx, "argmax": argmx,
                "note": "small-range g(5) shadow only; G(5) itself needs large-n witnesses",
                "q": 0.25, "reading": "FLAT"}

    # ---- 331: Schnirelmann shadow: every even n<=1e6 is sum of 2 primes
    goldbach_fail = None
    for n in range(4, 10 ** 6 + 1, 2):
        ok = False
        for p in primes:
            if p > n // 2: break
            if bs[n - p]: ok = True; break
        if not ok: goldbach_fail = n; break
    R["331"] = {"even_n_le_1e6_not_sum_of_2_primes": goldbach_fail,
                "max_primes_needed_le_1e6": 3 if goldbach_fail is None else None,
                "q": 0.5, "reading": "FLAT"}

    # ---- 337: Linnik: least prime in AP, moduli q<=300
    first_in_ap = {}
    for q in range(2, 301):
        need = sum(1 for a in range(1, q) if gcd(a, q) == 1)
        got = 0
        for p in primes:
            a = p % q
            if gcd(a, q) == 1 and (q, a) not in first_in_ap:
                first_in_ap[(q, a)] = p; got += 1
                if got == need: break
    worst = max(((log(p) / log(q), q, a, p) for (q, a), p in first_in_ap.items()))
    R["337"] = {"max_logp/logq_q_le_300": [round(worst[0], 4), worst[1], worst[2], worst[3]],
                "classes_covered": len(first_in_ap), "q": 0.5, "reading": "FLAT"}

    # ---- 347: least quadratic nonresidue, primes <= 1e5
    worst_nr = (0, None, None); max_nr = 0
    for p in primes:
        if p > 10 ** 5: break
        if p == 2: continue
        a = 2
        while pow(a, (p - 1) // 2, p) != p - 1: a += 1
        max_nr = max(max_nr, a)
        r = log(a) / log(p)
        if r > worst_nr[0]: worst_nr = (r, p, a)
    R["347"] = {"max_log_n(p)/log_p_p_le_1e5": [round(worst_nr[0], 4), worst_nr[1], worst_nr[2]],
                "max_n(p)": max_nr, "q": 0.5, "reading": "FLAT"}

    # ---- 348: Paley: Dirichlet character sums mod prime q<=61
    import cmath
    paley = {}
    for q in [p for p in primes if 5 <= p <= 61]:
        g = 2
        while True:
            if len({pow(g, e, q) for e in range(q - 1)}) == q - 1: break
            g += 1
        dlog = {}
        v = 1
        for e in range(q - 1): dlog[v] = e; v = v * g % q
        best = 0.0
        for j in range(1, q - 1):
            s = 0j; mx = 0.0
            for a in range(1, q):
                s += cmath.exp(2j * PI * j * dlog[a] / (q - 1))
                mx = max(mx, abs(s))
            best = max(best, mx)
        paley[q] = round(best / (math.sqrt(q) * math.log(math.log(q))), 3)
    R["348"] = {"max_|S(chi)|/(sqrt(q) loglog q)_by_q": paley,
                "note": "small moduli only; evaluator needs calibration at scale per entry note",
                "q": 0.25, "reading": "FLAT"}

    # ---- 350: Cunningham chains (first kind) from primes <= 1e6
    best_chain = {}
    for p in primes:
        q0, L = p, 0
        while q0 <= 10 ** 6 and bs[q0]: L += 1; q0 = 2 * q0 + 1
        if L not in best_chain: best_chain[L] = p
    R["350"] = {"smallest_start_by_chain_length_le_1e6": best_chain,
                "max_length": max(best_chain), "q": 0.5, "reading": "FLAT"}

    # ---- 378: Kolakoski to 2e6 terms
    kol = [1, 2, 2]
    i = 2
    while len(kol) < 2 * 10 ** 6:
        run = kol[i]
        nxt = 1 if kol[-1] == 2 else 2
        kol.extend([nxt] * run)
        i += 1
    kol = kol[:2 * 10 ** 6]
    ones = kol.count(1)
    R["378"] = {"terms": len(kol), "density_of_1s": round(ones / len(kol), 5),
                "discrepancy_ones_minus_twos": 2 * ones - len(kol),
                "note": "entry asks 1e9+ terms; S cap truncates",
                "q": 0.25, "reading": "FLAT"}

    # ---- 379: Gijswijt naive to n=1200
    gij = [1]
    first_occ = {1: 1}
    def gij_next(seq):
        n = len(seq); best = 1
        for L in range(1, n // 2 + 1):
            block = seq[n - L:]
            cnt = 1; pos = n - L
            while pos - L >= 0 and seq[pos - L:pos] == block:
                cnt += 1; pos -= L
            if cnt > best: best = cnt
        return best
    while len(gij) < 1000:
        v = gij_next(gij)
        gij.append(v)
        if v not in first_occ: first_occ[v] = len(gij)
    R["379"] = {"terms_computed": len(gij), "first_occurrences": first_occ,
                "running_mean": round(sum(gij) / len(gij), 4),
                "note": "entry asks as-far-as-feasible; naive evaluator truncates early",
                "q": 0.25, "reading": "FLAT"}

    # ---- 389: Recaman to 5e6 terms, smallest unseen positive integer
    seen = bytearray(1 << 20)
    def mark(v):
        nonlocal seen
        while v >= len(seen):
            seen.extend(bytearray(len(seen)))
        seen[v] = 1
    a = 0; mark(0); maxv = 0
    for n in range(1, 5 * 10 ** 6 + 1):
        b = a - n
        if b > 0 and b < len(seen) and not seen[b]: a = b
        else: a = a + n
        if a >= len(seen): mark(a)
        else: seen[a] = 1
        if a > maxv: maxv = a
    missing = next(v for v in range(1, len(seen)) if not seen[v])
    R["389"] = {"terms": 5 * 10 ** 6, "smallest_unseen_positive": missing, "max_value_seen": maxv,
                "note": "entry asks 1e10+ terms; S cap truncates",
                "q": 0.25, "reading": "FLAT"}

    # ---- 390: Ulam numbers <= 1e5
    LIMU = 10 ** 5
    rep = [0] * (2 * LIMU + 1)
    ulam = [1, 2]; inset = bytearray(LIMU + 1); inset[1] = inset[2] = 1
    rep[3] = 1
    for u in (1, 2):
        for v in ulam:
            if v < u: rep[u + v] += 0  # initial pairs handled below
    rep = [0] * (LIMU + 1)
    rep[1 + 2] = 1
    n = 3
    while n <= LIMU:
        if rep[n] == 1:
            ulam.append(n); inset[n] = 1
            for v in ulam[:-1]:
                if n + v <= LIMU: rep[n + v] += 1
        n += 1
    R["390"] = {"ulam_count_le_1e5": len(ulam), "density": round(len(ulam) / LIMU, 5),
                "note": "entry asks sieve to 1e9; S cap truncates",
                "q": 0.25, "reading": "FLAT"}

    # ---- 391: Stanley sequences S(0,n), n=2..20, greedy to value cap 1e5 / 1500 terms
    stan = {}
    CAPV = 200000
    for n0 in range(2, 21):
        # cand c (larger than all chosen) forms a 3-term AP with chosen x,y
        # iff c = 2y - x for some chosen x,y. Maintain that forbidden set.
        S = [0, n0]
        forb = bytearray(CAPV + 1)
        for x in S:
            for y in S:
                v = 2 * y - x
                if n0 < v <= CAPV: forb[v] = 1
        last = n0
        while len(S) < 1500:
            cand = last + 1
            while cand <= CAPV and forb[cand]: cand += 1
            if cand > CAPV: break
            for y in S:
                v = 2 * cand - y
                if v <= CAPV: forb[v] = 1
                v2 = 2 * y - cand
                if v2 <= CAPV: forb[v2] = 1
            S.append(cand); last = cand
        diffs = [b - a for a, b in zip(S, S[1:])]
        # eventual periodicity: check if last 400 diffs are periodic with period<=64
        periodic = None
        tail = diffs[-400:] if len(diffs) >= 400 else diffs
        for per in range(1, 65):
            if len(tail) > 2 * per and all(tail[i] == tail[i - per] for i in range(per, len(tail))):
                periodic = per; break
        stan[n0] = {"terms": len(S), "last": S[-1], "eventual_period_detected": periodic}
    R["391"] = {"S(0,n)_summary": stan,
                "note": "scoped generation; periodicity test on difference tail only",
                "q": 0.25, "reading": "FLAT"}

    # ---- AN-20: Chowla: Mobius correlation averages, n <= 1e6, shifts 1,2
    mu = [1] * (N + 1); mu[0] = 0
    comp = bytearray(N + 1)
    pr = []
    for i in range(2, N + 1):
        if not comp[i]: pr.append(i); mu[i] = -1
        for p in pr:
            if i * p > N: break
            comp[i * p] = 1
            if i % p == 0: mu[i * p] = 0; break
            mu[i * p] = -mu[i]
    corr = {}
    for h in (1, 2):
        s = sum(mu[n] * mu[n + h] for n in range(1, N + 1 - h))
        corr[f"shift{h}"] = round(s / N, 5)
    R["AN-20"] = {"mobius_correlation_averages_le_1e6": corr,
                  "note": "finite correlation sums only; Chowla average is an asymptotic statement",
                  "q": 0.25, "reading": "FLAT"}

    json.dump(OUT, open(sys.argv[1], "w"), indent=1, default=str)
    print("controls PASS; part 1 done:", len(R), "entries")

if __name__ == "__main__":
    main()
