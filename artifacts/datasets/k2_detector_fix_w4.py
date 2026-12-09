#!/usr/bin/env python3
"""K2 scan-detector fix (W4-B2) — detector v2: variance floor + control frontier.

Week 3 episode (artifacts/swap-probes-w3.md): a 2,000-draw random scan
of 3-step graphons for H = K_{5,5}\\C_{10} returned raw min R = 1.0008,
inside the flag band — but the argmin was a near-constant graphon
(relative std ~ 0.11), and the PROVED C4 control floored at 1.0014
under the identical statistic. The bare min-R statistic (v1) selects
the lowest-variance draw, not an extremal shape: it manufactures
false flags at larger sample sizes.

A first calibration attempt (smallest tau with zero control draws in
the FLAG band at relstd >= tau) gave tau* = 0.35 — it excluded the
genuine Week 2 argmin (relstd 0.276) and is rejected in this file's
output: at k=3 resolution the proved control reaches R ~ 1.001-1.005
at EVERY spread level, so spread alone cannot certify H-specificity.
The frontier table is the real information: H's min-R frontier sits
ABOVE the C4 control's in every populated spread bin.

DETECTOR v2 — a draw W is a FLAG CANDIDATE iff ALL of:
  (a) non-triviality: relstd(W) >= TAU0 = 0.15 [PARAM]
      (episode hit 0.093-0.11 excluded; genuine W2 argmin 0.276 passes;
       constant graphon relstd = 0 excluded);
  (b) control dominance: R_H(W) < F_C4(bin of relstd(W)) — the draw
      must be more extremal than the proved-case control's frontier
      minimum at its own spread (H-specificity);
  (c) band: R_H(W) <= 1 + eps (eps = 1e-2 FLAG tier, 1e-3 CONFIRMED).
The detector always reports the full R-vs-relstd frontier for H and
the control alongside any verdict.

Verification:
  (1) constant graphon -> BELOW-FLOOR.
  (2) reconstructed episode hit (relstd ~ 0.09-0.11, R <= 1.001) ->
      BELOW-FLOOR (the Week 3 classification, now mechanical).
  (3) fresh holdout C4 scan (different seed) classified with the
      calibration frontier -> full-v2 flag count reported; the
      CONFIRMED-band count must be 0 (calibration control frontier
      minimum over relstd >= 0.15 bins is 1.0011 > 1.001).
  (4) Week 2 argmin (relstd 0.276, R = 1.0306) -> passes (a), fails
      (b)/(c): "non-trivial shape, no flag" — the correct reading.
  (5) fresh H scan under v2 -> flag candidates + frontier comparison.
"""
import json
import numpy as np

EPS_FLAG = 1e-2
EPS_CONF = 1e-3
TAU0 = 0.15  # [PARAM] non-triviality floor on relstd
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
    # frontier dominance with half-excess margin [PARAM]: the draw must sit
    # at least halfway from the band edge to the control's frontier minimum.
    if f is not None and R >= 1 + 0.5 * (f - 1):
        return "no flag (control-dominated)"
    if R <= 1 + eps:
        return "FLAG CANDIDATE"
    return "no flag (outside band)"

out = {"detector": "v2: relstd floor TAU0=0.15 [PARAM] + C4-control frontier dominance + band",
       "rejected_calibration": "tau*=0.35 (zero-control-in-band rule) excluded the genuine W2 argmin (relstd 0.276); rejected, see docstring"}

rng = np.random.default_rng(20261208)
Pc = np.full((3, 3), 0.4)
assert abs(R_H(Pc) - 1.0) < 1e-9 and abs(R_C4(Pc) - 1.0) < 1e-9

N = 2000
c4_cal = scan(rng, R_C4, 3, N)
F = frontier(c4_cal)
out["frontier_C4_calibration"] = F
h = scan(rng, R_H, 3, N)
out["frontier_H"] = frontier(h)

# (1) constant graphon
v1 = classify(1.0, 0.0, F, EPS_CONF)
print(f"check 1 constant graphon (R=1, relstd=0): {v1}")
out["check1_constant"] = v1

# (2) reconstructed episode hit
rng2 = np.random.default_rng(777)
best = None
for _ in range(20000):
    base = rng2.normal(0.74, 0.08, size=(3, 3))
    P = np.clip((base + base.T) / 2, 0.02, 0.98)
    s = relstd(P)
    if 0.09 <= s <= 0.13:
        r = R_H(P)
        if best is None or r < best[0]:
            best = (r, s, P)
r_hit, s_hit, P_hit = best
v2 = classify(r_hit, s_hit, F, EPS_CONF)
print(f"check 2 episode reconstruction: R={r_hit:.4f}, relstd={s_hit:.3f} -> {v2}")
out["check2_episode_reconstruction"] = {"R": r_hit, "relstd": s_hit,
                                        "matrix": np.round(P_hit, 3).tolist(), "verdict": v2}

# (3) holdout C4 scan, fresh seed
rng3 = np.random.default_rng(31337)
c4_hold = scan(rng3, R_C4, 3, N)
flags_flag = sum(1 for r, s in c4_hold if classify(r, s, F, EPS_FLAG) == "FLAG CANDIDATE")
flags_conf = sum(1 for r, s in c4_hold if classify(r, s, F, EPS_CONF) == "FLAG CANDIDATE")
print(f"check 3 holdout C4 (n={N}): FLAG-band candidates={flags_flag}, CONFIRMED-band candidates={flags_conf}")
out["check3_C4_holdout"] = {"flag_band_candidates": flags_flag, "confirmed_band_candidates": flags_conf}

# (4) Week 2 argmin
w2 = np.array([[0.643, 0.558, 0.329], [0.558, 0.316, 0.666], [0.329, 0.666, 0.475]])
v4 = classify(R_H(w2), relstd(w2), F, EPS_FLAG)
print(f"check 4 W2 argmin: R={R_H(w2):.4f}, relstd={relstd(w2):.3f} -> {v4}")
out["check4_w2_argmin"] = {"R": R_H(w2), "relstd": relstd(w2), "verdict": v4}

# (5) fresh H scan under v2 + before/after raw-min comparison
h_flags_flag = sum(1 for r, s in h if classify(r, s, F, EPS_FLAG) == "FLAG CANDIDATE")
h_flags_conf = sum(1 for r, s in h if classify(r, s, F, EPS_CONF) == "FLAG CANDIDATE")
h_raw_min = min(r for r, s in h)
print(f"check 5 H scan (n={N}): v1 raw min R={h_raw_min:.4f} (would-be FLAG under v1); "
      f"v2 FLAG-band candidates={h_flags_flag}, CONFIRMED-band={h_flags_conf}")
out["check5_H_scan"] = {"v1_raw_min_R": h_raw_min, "v2_flag_band_candidates": h_flags_flag,
                        "v2_confirmed_band_candidates": h_flags_conf}

json.dump(out, open("artifacts/datasets/k2-detector-fix-w4.json", "w"), indent=1)
print("wrote artifacts/datasets/k2-detector-fix-w4.json")
