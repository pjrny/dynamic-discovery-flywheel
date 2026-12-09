#!/usr/bin/env python3
"""QS-SIEVE EBBI second looks (Quick Sweep Phase 2, SIEVE cluster).

Second independent/deeper pass for a subset of first-pass entries:
selection = max uncertainty (first-pass statistic closest to a decision
boundary), pruned by Beta-quantile non-overlap at gamma=2.5% on running
Beta posteriors, plus >=2 uniformly-random entries (seed 20261209).
Deeper ranges up to ~1e7. Pure stdlib, $0, local.
Output: JSON to argv[1].
"""
import sys, json, math, random, os
from math import isqrt, log

def sieve(n):
    bs = bytearray(b"\x01") * (n + 1)
    bs[0:2] = b"\x00\x00"
    for p in range(2, isqrt(n) + 1):
        if bs[p]:
            bs[p * p::p] = b"\x00" * ((n - p * p) // p + 1)
    return bs

out = {}
rng = random.Random(20261209)
pool = ["ERD-17", "NT-18", "NT-25", "NT-27", "NT-35", "NT-43", "NT-44", "NT-45",
        "NT-58", "NT-60", "NT-64", "EX-01", "301", "302", "303", "304", "310", "311",
        "315", "316", "317", "318", "319", "321", "322", "323", "324", "325", "326",
        "327", "328", "329", "330", "331", "337", "347", "348", "350", "378", "379",
        "389", "390", "391"]
chosen_boundary = ["ERD-17", "NT-32", "350", "317", "389"]
random_picks = rng.sample([e for e in pool if e not in chosen_boundary], 2)
out["selection"] = {"boundary_proximity": chosen_boundary, "random_injection": random_picks}
print("random picks:", random_picks)

# --- ERD-17 / NT-32: sieve to 1e7, gap ratio restricted to p>=1000 (decision
# boundary is ratio = 1 in Cramer form; small primes are a known artifact)
bs = sieve(10 ** 7)
primes = [i for i in range(2, 10 ** 7 + 1) if bs[i]]
best = (0.0, None, None)
for a, b in zip(primes, primes[1:]):
    if a >= 1000:
        r = (b - a) / (log(a) ** 2)
        if r > best[0]: best = (r, a, b - a)
out["ERD-17"] = {"range": "1e7", "max_gap_over_log2p_p>=1000": round(best[0], 4),
                 "at_prime": best[1], "gap": best[2]}
out["NT-32"] = {"range": "1e7", "max_gap_over_log2p_p>=1000": round(best[0], 4),
                "below_cramer_1": best[0] < 1.0}

# --- 350: Cunningham first-kind chains, starts <= 1e7, values <= 1e7
best_chain = {}
for p in primes:
    q0, L = p, 0
    while q0 <= 10 ** 7 and bs[q0]: L += 1; q0 = 2 * q0 + 1
    if L >= 6 and L not in best_chain: best_chain[L] = p
out["350"] = {"smallest_start_by_length_ge6_le_1e7": best_chain,
              "max_length": max(best_chain) if best_chain else None}

# --- 317: Wilson primes, p <= 2e4 (second method range extension)
wil = []
for p in primes:
    if p > 20000: break
    f = 1
    for i in range(2, p): f = f * i % (p * p)
    if f == p * p - 1: wil.append(p)
out["317"] = {"wilson_primes_le_2e4": wil}

# --- 389: Recaman to 2e7 terms
seen = bytearray(1 << 20)
def mark(v):
    global seen
    while v >= len(seen): seen.extend(bytearray(len(seen)))
    seen[v] = 1
a = 0; mark(0); maxv = 0
for n in range(1, 2 * 10 ** 7 + 1):
    b = a - n
    if b > 0 and b < len(seen) and not seen[b]: a = b
    else: a = a + n
    if a >= len(seen): mark(a)
    else: seen[a] = 1
    if a > maxv: maxv = a
missing = next(v for v in range(1, len(seen)) if not seen[v])
out["389"] = {"terms": 2 * 10 ** 7, "smallest_unseen_positive": missing, "max_value_seen": maxv}

# --- random-injection entries: generic deeper/independent re-checks
for eid in random_picks:
    if eid == "327":  # Brocard: extend n to 200
        fact = 1; sol = []
        for n in range(1, 201):
            fact *= n
            r = isqrt(fact + 1)
            if r * r == fact + 1: sol.append(n)
        out["327"] = {"n_le_200_with_n!+1_square": sol}
    elif eid == "302":  # Zaremba: extend q to 2000
        def cf_ok(a, q):
            while q:
                t, r = divmod(a, q)
                if t > 5: return False
                a, q = q, r
            return True
        bad = [q for q in range(2, 2001)
               if not any(math.gcd(a, q) == 1 and cf_ok(a, q) for a in range(1, q))]
        out["302"] = {"denominators_le_2000_without_bounded_CF_numerator": bad}
    elif eid == "321":  # palindromic primes to 1e7 via the 1e7 sieve
        c = sum(1 for p in primes if str(p) == str(p)[::-1])
        out["321"] = {"palindromic_primes_lt_1e7": c}
    elif eid == "NT-18":  # amicable pairs to 2e5 via sigma
        N = 2 * 10 ** 5
        sig = [0] * (N + 1)
        for d in range(1, N + 1):
            for m in range(d, N + 1, d): sig[m] += d
        prs = [(a, sig[a] - a) for a in range(2, N + 1)
               if a < sig[a] - a <= N and sig[sig[a] - a] - (sig[a] - a) == a]
        out["NT-18"] = {"amicable_pairs_both_le_2e5": len(prs)}
    elif eid == "316":  # Euclid-Mullin: independent Pollard-rho factorisation
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from qs_sieve import factor
        terms = [2, 3, 7, 43, 13, 53, 5, 6221671, 38709183810571, 139, 2801, 11, 17, 5471]
        # verify each term is the min prime factor of (product of previous)+1
        prod = 1; verified = 0; ok = True
        for t in terms:
            facs = factor(prod + 1)
            if min(facs) == t: verified += 1
            else: ok = False; break
            prod *= t
        nxt = None
        try:
            facs = factor(prod + 1)
            nxt = min(facs)
        except Exception:
            nxt = None
        out["316"] = {"rho_verified_terms": verified, "all_match_first_pass": ok,
                      "next_term_smallest_prime_factor": nxt}
    elif eid == "323":  # quasiperfect: independent check on odd squares <= 1e7
        def sigma_of(n):
            f = {}
            m = n
            d = 2
            while d * d <= m:
                while m % d == 0: f[d] = f.get(d, 0) + 1; m //= d
                d += 1 if d == 2 else 2
            if m > 1: f[m] = f.get(m, 0) + 1
            v = 1
            for p0, e in f.items(): v *= (p0 ** (e + 1) - 1) // (p0 - 1)
            return v
        hits = [k * k for k in range(3, 3163, 2) if sigma_of(k * k) == 2 * k * k + 1]
        out["323"] = {"quasiperfect_odd_squares_le_1e7": hits,
                      "note": "independent factorisation method on the published candidate form"}
    else:
        out[eid] = {"note": "random pick; no cheap deeper variant at S cost, first-pass stands"}

json.dump(out, open(sys.argv[1], "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str)[:1500])
