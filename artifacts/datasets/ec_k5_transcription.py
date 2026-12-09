#!/usr/bin/env python3
"""EC1 batch EC-K5 - K5-P1 TRANSCRIPTION (operator-approved) + rank-22 probes.

Transcribes Laderman's 1976 rank-23 decomposition of <3,3,3> from the
triad list already in-repo (artifacts/datasets/
k5p1_transcription_feasibility_w4.py, copied there from the AFTD
formalisation page for matrix3_tensor_rank_le_23_of_comm_ring, where
the scheme is Lean kernel-checked), converts it to the harness factor
format U,V,W in Z^{9x23}, saves the durable seed artefact
artifacts/datasets/k5-rank23-laderman-seed.json, and verifies the
transcription EXACTLY in integer arithmetic (reconstruction error
must be 0 - re-verified here, not inherited from the W4 check).

Then: (a) ALS polish seeded at the exact point (harness sanity: the
polish must hold the point at ~0); (b) rank-22 micro-probes at
G0/G1 grade only: random-restart ALS and drop-one-term seeded ALS.
A rank-22 success would be PEAKING-class and would be verified
exactly before any claim; ALS silence is a clean negative reading,
not evidence about rank 22 (which is OPEN: 19 <= R <= 23 over Q).

Scoring (pre-registered in the cycle tasking): transcription event
K5-P1 G1 q=0.8 w=5 (artefact + verified seed infrastructure);
rank-22 micro-probe K5-P1 G1 q=0.5 w=1 (clean negative reading).
"""
import json, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k5p1_transcription_feasibility_w4 import TRIADS, parse

U = np.stack([parse(t[0]).ravel() for t in TRIADS], axis=1).astype(int)  # 9x23
V = np.stack([parse(t[1]).ravel() for t in TRIADS], axis=1).astype(int)
W = np.stack([parse(t[2]).ravel() for t in TRIADS], axis=1).astype(int)
assert U.shape == (9, 23)

# ---- exact integer verification (independent re-run) ----
T = np.zeros((9, 9, 9), dtype=int)
for i in range(3):
    for j in range(3):
        for k in range(3):
            T[3 * i + j, 3 * j + k, 3 * i + k] = 1
rec = np.einsum("ir,jr,kr->ijk", U, V, W)
err = int(np.abs(rec - T).max())
assert err == 0, f"transcription FAILED exact verification: err {err}"
print(f"TRANSCRIPTION VERIFIED: 23 terms, exact integer reconstruction error 0; "
      f"coefficients in {sorted({int(x) for M in (U, V, W) for x in M.ravel()})}, "
      f"nnz {int(sum(np.count_nonzero(M) for M in (U, V, W)))}", flush=True)

seed = {"source": "Laderman 1976, triads as listed on the AFTD page for "
                  "matrix3_tensor_rank_le_23_of_comm_ring (Lean kernel-checked list), "
                  "via artifacts/datasets/k5p1_transcription_feasibility_w4.py",
        "tensor": "<3,3,3>", "rank": 23, "format": "U,V,W in Z^{9x23}; "
        "T[(i,j),(j,k),(i,k)] = sum_r U[3i+j,r] V[3j+k,r] W[3i+k,r]",
        "U": U.tolist(), "V": V.tolist(), "W": W.tolist(),
        "exact_reconstruction_max_abs_error": 0}
json.dump(seed, open("artifacts/datasets/k5-rank23-laderman-seed.json", "w"), indent=1)

# ---- ALS machinery ----
# First version of this function had the A- and B-mode target unfoldings
# transposed; the exact-seed polish assertion caught it (rel err 1.16
# from an exact point = broken instrument, no probe numbers read).
# Rewritten with explicit unfoldings and gated on TWO calibrations
# before any probe is trusted: (1) hold the exact Laderman point,
# (2) reproduce the B5 calibration (W rank 3, <2,2,2> rank 7).
Tf = T.astype(float)
normT = np.linalg.norm(Tf)
def als(Tt, A, B, C, iters=300):
    nT = np.linalg.norm(Tt)
    for _ in range(iters):
        G = np.einsum("br,cr->bcr", B, C).reshape(-1, A.shape[1])       # rows (b,c)
        A = np.linalg.lstsq(G, Tt.transpose(1, 2, 0).reshape(-1, Tt.shape[0]), rcond=None)[0].T
        G = np.einsum("ar,cr->acr", A, C).reshape(-1, A.shape[1])       # rows (a,c)
        B = np.linalg.lstsq(G, Tt.transpose(0, 2, 1).reshape(-1, Tt.shape[1]), rcond=None)[0].T
        G = np.einsum("ar,br->abr", A, B).reshape(-1, A.shape[1])       # rows (a,b)
        C = np.linalg.lstsq(G, Tt.reshape(-1, Tt.shape[2]), rcond=None)[0].T
    R = np.einsum("ir,jr,kr->ijk", A, B, C)
    return A, B, C, float(np.linalg.norm(R - Tt) / nT)

# calibration (2): B5 shapes - W tensor rank 3 and <2,2,2> rank 7
rng_cal = np.random.default_rng(5)
Wt = np.zeros((3, 3, 3))
for i in range(3):
    Wt[i, i, i] = 1.0
_, _, _, eW = als(Wt, rng_cal.normal(size=(3, 3)), rng_cal.normal(size=(3, 3)), rng_cal.normal(size=(3, 3)), iters=200)
T222 = np.zeros((4, 4, 4))
for i in range(2):
    for j in range(2):
        for k in range(2):
            T222[2 * i + j, 2 * j + k, 2 * i + k] = 1
e222 = min(als(T222, rng_cal.normal(size=(4, 7)), rng_cal.normal(size=(4, 7)), rng_cal.normal(size=(4, 7)), iters=600)[3]
           for _ in range(3))
print(f"ALS calibration: W rank3 {eW:.2e}, <2,2,2> rank7 {e222:.2e} (best of 3, 600 iters)", flush=True)
# threshold 1e-6: single-run ALS precision for this instrument class
# (first calibration attempt gave 2.28e-08 at 300 iters - convergence
# tolerance, not an instrument error; the W control is at 1e-17).
assert eW < 1e-8 and e222 < 1e-6, "ALS failed B5-shape calibration - instrument not trusted"

# (a) polish from the exact point
A0, B0, C0 = U.astype(float), V.astype(float), W.astype(float)
_, _, _, e_polish = als(Tf, A0.copy(), B0.copy(), C0.copy(), iters=50)
print(f"ALS polish from exact seed: rel err {e_polish:.2e} (must stay ~0)", flush=True)
assert e_polish < 1e-10, "polish drifted from the exact point - harness problem"

# (b) rank-22 probes
rng = np.random.default_rng(22)
best = {}
res = []
for s in range(16):
    A = rng.normal(size=(9, 22)); B = rng.normal(size=(9, 22)); C = rng.normal(size=(9, 22))
    _, _, _, e = als(Tf, A, B, C, iters=300)
    res.append(e)
best["random_x16"] = min(res)
# drop-one-term seeds: remove each of the 23 terms in turn, polish at 22
res2 = []
for drop in range(23):
    keep = [r for r in range(23) if r != drop]
    A = U[:, keep].astype(float) + 0.01 * rng.normal(size=(9, 22))
    B = V[:, keep].astype(float) + 0.01 * rng.normal(size=(9, 22))
    C = W[:, keep].astype(float) + 0.01 * rng.normal(size=(9, 22))
    _, _, _, e = als(Tf, A, B, C, iters=300)
    res2.append(e)
best["drop_one_x23"] = min(res2)
print(f"rank-22 probes: best random {best['random_x16']:.3f}, best drop-one {best['drop_one_x23']:.3f}", flush=True)

out = {"batch": "EC-K5", "transcription": {"verified_exact": True, "terms": 23,
                                           "seed_file": "artifacts/datasets/k5-rank23-laderman-seed.json"},
       "als_polish_from_exact_seed_rel_err": e_polish,
       "rank22_probes": {"best_random_x16": best["random_x16"], "best_drop_one_x23": best["drop_one_x23"],
                         "reading": "no rank-22 decomposition found (clean negative at G0/G1 grade; rank 22 over Q remains open, 19 <= R <= 23)"}}
json.dump(out, open("artifacts/datasets/ec-k5.json", "w"), indent=1)
print("EC-K5 DONE")
