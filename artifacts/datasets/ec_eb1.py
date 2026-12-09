#!/usr/bin/env python3
"""EC1 batch EB-1 - Tier B graphon family (queue positions 1-4 of the
graphon slice): ERD-29, ERD-27 (SKIP - trigger-gated), LV-08, LV-10.

Detector v2 functions copied from artifacts/datasets/
k2_detector_fix_w4.py (that module executes its own scan at import;
the functions are reproduced here verbatim with attribution).

POSTURES DECLARED BEFORE ANY RUN (priors: Tier B D3 = 0.200):
  ERD-29 logical      declared 0.200 band 0.25 - fresh detector-v2
    rescan of K2-P1's target; expected FLAT (frontier above control).
  LV-08  logical      declared 0.200 band 0.25 - evaluator extended
    to a proved tree case (control must floor at R >= 1).
  LV-10  conservative declared 0.100 band 0.35 - method-side smoke
    (Monte Carlo homomorphism estimator vs exact density).
  ERD-27 NOT RUN: its pool note gates it on the K2 branch trigger +
    operator decision. The queue rule ranked it #1; the gate overrides
    the queue. Logged as a skip, unscored.
"""
import json
import numpy as np

# ---- detector v2 (from k2_detector_fix_w4.py, verbatim) ----
EPS_FLAG = 1e-2
EPS_CONF = 1e-3
TAU0 = 0.15
BINS = (0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, float("inf"))
NB = {0: (1, 2, 3), 1: (2, 3, 4), 2: (0, 3, 4), 3: (0, 1, 4), 4: (0, 1, 2)}
LET = "abcde"
SUBS = ["".join(LET[i] for i in NB[j]) for j in range(5)]
EINSUM = ",".join(SUBS) + "->"

def tH(P):
    k = P.shape[0]
    G = np.einsum("xb,yb,zb->xyz", P, P, P) / k
    return float(np.einsum(EINSUM, G, G, G, G, G, optimize=True)) / k**5

def R_H(P):
    return tH(P) / P.mean()**15

def tC4(P):
    k = P.shape[0]
    G2 = np.einsum("xb,yb->xy", P, P) / k
    return float(np.sum(G2 * G2)) / k**2

def R_C4(P):
    return tC4(P) / P.mean()**4

def relstd(P):
    return float(P.std() / P.mean())

def sym_rand(rng, k):
    M = rng.uniform(0.02, 0.98, size=(k, k))
    return (M + M.T) / 2

def scan(rng, Rfun, k, n):
    return [(Rfun(P), relstd(P)) for P in (sym_rand(rng, k) for _ in range(n))]

def bin_of(s):
    for lo, hi in zip(BINS[:-1], BINS[1:]):
        if lo <= s < hi:
            return f"[{lo:.2f},{hi if hi != float('inf') else 'inf'})"
    return None

def frontier(draws):
    out = {}
    for lo, hi in zip(BINS[:-1], BINS[1:]):
        vals = [r for r, s in draws if lo <= s < hi]
        out[f"[{lo:.2f},{hi if hi != float('inf') else 'inf'})"] = (min(vals) if vals else None, len(vals))
    return out

def classify(R, s, control_frontier, eps):
    if s < TAU0:
        return "BELOW-FLOOR"
    f = control_frontier[bin_of(s)][0]
    if f is not None and R >= 1 + 0.5 * (f - 1):
        return "no flag (control-dominated)"
    if R <= 1 + eps:
        return "FLAG CANDIDATE"
    return "no flag (outside band)"

# ---- ERD-29: fresh detector-v2 rescan (new seed) ----
rng = np.random.default_rng(777001)
Pc = np.full((3, 3), 0.4)
assert abs(R_H(Pc) - 1.0) < 1e-9 and abs(R_C4(Pc) - 1.0) < 1e-9
c4 = scan(rng, R_C4, 3, 2000)
F = frontier(c4)
h = scan(rng, R_H, 3, 2000)
FH = frontier(h)
flags = [ (r, s) for (r, s) in h if classify(r, s, F, EPS_FLAG) == "FLAG CANDIDATE"]
flags_conf = [ (r, s) for (r, s) in h if classify(r, s, F, EPS_CONF) == "FLAG CANDIDATE"]
erd29 = {"H_frontier": {k: v for k, v in FH.items()}, "C4_frontier": {k: v for k, v in F.items()},
         "flag_candidates_eps1e-2": len(flags), "flag_candidates_eps1e-3": len(flags_conf),
         "min_R_overall": min(r for r, s in h)}
print(f"ERD-29: flag candidates FLAG={len(flags)} CONFIRMED={len(flags_conf)}; min R {erd29['min_R_overall']:.4f}", flush=True)
for b in FH:
    print(f"  bin {b}: H min {FH[b][0]} (n={FH[b][1]}) vs C4 min {F[b][0]} (n={F[b][1]})", flush=True)

# ---- LV-08: evaluator extended to a PROVED tree case (P4) ----
def R_P4(P):
    k = P.shape[0]
    t = float(np.ones(k) @ np.linalg.matrix_power(P, 3) @ np.ones(k)) / k**4
    return t / P.mean()**3
rng8 = np.random.default_rng(808)
draws8 = [R_P4(sym_rand(rng8, 4)) for _ in range(500)]
lv08 = {"H": "P4 (tree, Sidorenko proved)", "draws": 500, "min_R": min(draws8),
        "control": "min R must be >= 1 - 1e-9 (proved case floors at the constant graphon)"}
print(f"LV-08: P4 min R over 500 draws = {min(draws8):.6f} (proved floor 1.0)", flush=True)
assert min(draws8) >= 1 - 1e-9

# ---- LV-10: entropy-method-side smoke - MC homomorphism density vs exact ----
rng10 = np.random.default_rng(1010)
rows = []
for trial in range(5):
    P = sym_rand(rng10, 3)
    exact = tC4(P)
    # MC: sample 4 vertices uniformly, product of the 4 cycle edge weights / k^0
    idx = rng10.integers(0, 3, size=(200000, 4))
    vals = P[idx[:, 0], idx[:, 1]] * P[idx[:, 1], idx[:, 2]] * P[idx[:, 2], idx[:, 3]] * P[idx[:, 3], idx[:, 0]]
    mc = float(vals.mean())
    rows.append({"exact_tC4": exact, "mc_estimate": mc, "rel_dev": abs(mc - exact) / exact})
lv10 = {"trials": rows, "max_rel_dev": max(r["rel_dev"] for r in rows)}
print(f"LV-10: MC vs exact t(C4), max rel dev {lv10['max_rel_dev']:.4f} over 5 graphons", flush=True)

out = {"batch": "EB-1", "ERD-29": erd29, "ERD-27": {"status": "SKIPPED - trigger-gated (K2 branch trigger + operator decision); unscored"},
       "LV-08": lv08, "LV-10": lv10}
json.dump(out, open("artifacts/datasets/ec-eb1.json", "w"), indent=1, default=str)
print("EB-1 DONE")
