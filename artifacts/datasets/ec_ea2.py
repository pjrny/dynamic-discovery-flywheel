#!/usr/bin/env python3
"""EC1 batch EA-2 - Tier A prime-pattern finite shadows (10 entries, ONE
shared evaluator: artifacts/datasets/ec_sieve.py).

Entries: NT-03 Goldbach, NT-04 twin primes, NT-05 Legendre, NT-06
Brocard, NT-07 Andrica, NT-08 Oppermann, NT-09 Polignac, NT-10 Dickson,
NT-14 Landau n^2+1, NT-19 Sophie Germain.

POSTURES DECLARED BEFORE ANY RUN (docs/risk-reward-layer.md §3):
  conservative (declared = prior-0.10, band 0.35): NT-03, NT-05, NT-06,
    NT-07, NT-08 - pure range re-verifications below literature scale,
    expected q = 0.25.
  logical (declared = prior, band 0.25): NT-04, NT-09, NT-10, NT-14,
    NT-19 - quantitative counts vs Hardy-Littlewood-type predictions,
    expected q = 0.5 if the ratio lands in the pre-registered tolerance
    band [0.8, 1.25] (finite-size slack), else the reading is the
    deviation itself and gets investigated before scoring.
Priors: A/D2 = 0.350, A/D3 = 0.300.
Controls (in ec_sieve.check_controls) must pass before any reading.
"""
import json, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ec_sieve import sieve, primes_upto, check_controls

X = 10**7
bs = sieve(2 * X + 2)                      # headroom for Sophie Germain 2p+1
primes = primes_upto(bs[:X + 1])
ctrl = check_controls(bs[:X + 1], primes)
print(f"controls PASS: {ctrl}", flush=True)
isp = np.zeros(X + 1, dtype=bool); isp[primes] = True
out = {"batch": "EA-2", "controls": {k: list(v) for k, v in ctrl.items()}}

# ---- NT-03 Goldbach: FFT convolution of the prime indicator ----
ind = isp.astype(np.float64)
n_fft = 1 << 25   # >= 2*X+1: LINEAR convolution. (First run used 2^24 <
                  # 2e7+1, so wrap-around aliasing inflated every count -
                  # the absurd "minimum 16358" was caught by inspection
                  # before any scoring: control catch, logged in artefact.)
F = np.fft.rfft(ind, n_fft)
conv = np.fft.irfft(F * F, n_fft)
r = np.rint(conv[:10**6 + 1]).astype(np.int64)   # ordered prime-pair counts
assert int(r[4]) == 1 and int(r[10]) == 3, "Goldbach spot control off: r(4)=%d r(10)=%d" % (r[4], r[10])
evens = np.arange(4, 10**6 + 1, 2)
min_r = int(r[evens].min()); argmin = int(evens[np.argmin(r[evens])])
out["NT-03"] = {"verified_even_up_to": 10**6, "min_ordered_pair_count": min_r, "argmin": argmin,
                "literature_scale": "4e18 (Oliveira e Silva et al.) - ours is re-documentation"}
print(f"NT-03 Goldbach: all even n<=1e6 have >= {min_r} ordered prime pairs (min at {argmin})", flush=True)

# ---- NT-04 twin primes vs Hardy-Littlewood ----
twin_count = ctrl["twin_pairs(<=1e7)"][0]
C2 = 0.6601618158468696
li2 = np.sum(1.0 / np.log(np.arange(2, X + 1, dtype=np.float64)) ** 2)  # ~ integral dx/ln^2 x
pred04 = 2 * C2 * li2
out["NT-04"] = {"count_pairs_le_1e7": twin_count, "HL_prediction": float(pred04),
                "ratio": float(twin_count / pred04)}
print(f"NT-04 twin: count {twin_count}, HL pred {pred04:.0f}, ratio {twin_count/pred04:.3f}", flush=True)

# ---- NT-05 Legendre: prime between n^2 and (n+1)^2, n <= 3162 ----
bad05 = [n for n in range(1, 3163) if not isp[n * n + 1:(n + 1) * (n + 1)].any()]
out["NT-05"] = {"n_checked": 3162, "failures": bad05}
print(f"NT-05 Legendre: failures {bad05}", flush=True)

# ---- NT-06 Brocard: >=4 primes between p^2 and q^2 (consecutive p<q, q^2<=1e7) ----
pcum = np.cumsum(isp)
bad06 = []
pairs_checked = 0
for i in range(len(primes) - 1):
    p, q = int(primes[i]), int(primes[i + 1])
    if q * q > X:
        break
    if p < 3:
        continue   # Brocard's statement scope is p >= 3; the (2,3) pair has
                   # only {5,7} between 4 and 9 - a boundary case outside
                   # the statement, logged in the artefact, not a failure.
    pairs_checked += 1
    cnt = int(pcum[q * q - 1] - pcum[p * p])
    if cnt < 4:
        bad06.append((p, q, cnt))
out["NT-06"] = {"pairs_checked": pairs_checked, "failures": bad06,
                "boundary_case_outside_scope": "(2,3): 2 primes between 4 and 9"}
print(f"NT-06 Brocard: {pairs_checked} consecutive pairs (p>=3) checked, failures {bad06}", flush=True)

# ---- NT-07 Andrica: max sqrt gap ----
sq = np.sqrt(primes.astype(np.float64))
gaps = np.diff(sq)
out["NT-07"] = {"max_sqrt_gap": float(gaps.max()), "at_prime": int(primes[int(np.argmax(gaps))]),
                "conjecture_bound": 1.0}
print(f"NT-07 Andrica: max sqrt-gap {gaps.max():.4f} at p={primes[int(np.argmax(gaps))]}", flush=True)

# ---- NT-08 Oppermann: primes in (n^2-n, n^2) and (n^2, n^2+n), 2<=n<=3162 ----
bad08 = []
for n in range(2, 3163):
    if not isp[n * n - n + 1:n * n].any() or not isp[n * n + 1:n * n + n].any():
        bad08.append(n)
out["NT-08"] = {"n_checked": 3161, "failures": bad08}
print(f"NT-08 Oppermann: failures {bad08}", flush=True)

# ---- NT-09 Polignac: prime-gap census ----
diffs = np.diff(primes)
gapset = sorted(set(int(g) for g in diffs))
missing = [g for g in range(2, 202, 2) if g not in gapset]
first_occ = {}
for g in sorted(set(int(x) for x in diffs)):
    if g <= 100 and g % 2 == 0:
        first_occ[g] = int(primes[int(np.argmax(diffs == g))])
spot = {6: 23, 8: 89, 10: 139, 12: 199, 14: 113}
spot_ok = all(first_occ.get(g) == p for g, p in spot.items())
out["NT-09"] = {"max_gap_le_1e7": int(diffs.max()), "even_gaps_missing_below_200": missing,
                "first_occurrences_le_100": {str(k): v for k, v in sorted(first_occ.items())},
                "spot_controls": spot, "spot_controls_ok": bool(spot_ok)}
print(f"NT-09 Polignac: missing even gaps<200: {missing}; spot controls ok: {spot_ok}; max gap {diffs.max()}", flush=True)
assert spot_ok, "NT-09 spot control failed - investigate before scoring"

# ---- NT-10 Dickson: constellation counts vs singular-series predictions ----
def count_pattern(offset):
    lim = X - max(offset)
    base = isp[:lim + 1].copy()
    for o in offset[1:]:
        base &= isp[o:o + lim + 1]
    return int(np.count_nonzero(base))
def singular_series(offset):
    # prod_p (1 - nu_p/p) / (1 - 1/p)^k, nu_p = #distinct residues of offset mod p
    k = len(offset)
    pr = primes[primes <= 100000]
    prod = 1.0
    for p in pr:
        p = int(p)
        nu = len({o % p for o in offset})
        if nu == p:
            return 0.0
        prod *= (1 - nu / p) / (1 - 1 / p) ** k
        if prod == 0:
            break
    return float(prod)
pats = {"twin(0,2)": (0, 2), "cousin(0,4)": (0, 4), "sexy(0,6)": (0, 6),
        "triplet(0,2,6)": (0, 2, 6), "triplet(0,4,6)": (0, 4, 6), "quadruplet(0,2,6,8)": (0, 2, 6, 8)}
nt10 = {}
for name, off in pats.items():
    cnt = count_pattern(off)
    S = singular_series(off)
    # HL-type prediction: S * integral_2^X dx / ln^k x  (rough, +-25% band pre-registered)
    xs = np.arange(2, X + 1, dtype=np.float64)
    pred = S * float(np.sum(1.0 / np.log(xs) ** len(off)))
    nt10[name] = {"count": cnt, "singular_series": S, "prediction": pred, "ratio": cnt / pred if pred else None}
    print(f"NT-10 {name}: count {cnt}, S {S:.4f}, pred {pred:.0f}, ratio {cnt/pred:.3f}", flush=True)
out["NT-10"] = nt10

# ---- NT-14 Landau n^2+1 ----
ns = np.arange(1, 3163)
vals = ns * ns + 1
cnt14 = int(np.count_nonzero(isp[vals]))
C_landau = 1.372813462818768   # prod_p (1 - (-1|p)/(p-1)), literature constant
pred14 = (C_landau / 2) * 3162 / np.log(3162)
out["NT-14"] = {"count_n_le_3162": cnt14, "HL_prediction": float(pred14), "ratio": float(cnt14 / pred14)}
print(f"NT-14 Landau: count {cnt14}, pred {pred14:.1f}, ratio {cnt14/pred14:.3f}", flush=True)

# ---- NT-19 Sophie Germain ----
isp2 = np.zeros(2 * X + 3, dtype=bool); isp2[primes_upto(bs)] = True
sg = int(np.count_nonzero(isp2[2 * primes.astype(np.int64) + 1]))
pred19 = 2 * C2 * li2
out["NT-19"] = {"count_p_le_1e7": sg, "HL_prediction": float(pred19), "ratio": float(sg / pred19)}
print(f"NT-19 Sophie Germain: count {sg}, pred {pred19:.0f}, ratio {sg/pred19:.3f}", flush=True)

json.dump(out, open("artifacts/datasets/ec-ea2.json", "w"), indent=1)
print("EA-2 DONE")
