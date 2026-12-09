#!/usr/bin/env python3
"""K5-P2 ALS, corrected Khatri-Rao ordering. Self-test first: must reproduce
W rank 3 and <2,2,2> rank 7 at ~1e-14 (the B5 calibration) before any
<3,3,3> number is trusted."""
import json
import numpy as np

def mm_tensor(m):
    T = np.zeros((m * m, m * m, m * m))
    for i in range(m):
        for j in range(m):
            for k in range(m):
                T[i * m + j, j * m + k, i * m + k] = 1.0
    return T

def als(T, R, restarts, sweeps, seed):
    d = T.shape[0]
    Tn = np.linalg.norm(T)
    T1 = T.reshape(d, -1)                       # cols (j,k), k fastest
    T2 = T.transpose(1, 0, 2).reshape(d, -1)    # cols (i,k), k fastest
    T3 = T.transpose(2, 0, 1).reshape(d, -1)    # cols (i,j), j fastest
    r = np.random.default_rng(seed)
    best = np.inf
    for _ in range(restarts):
        A = r.normal(size=(d, R)); B = r.normal(size=(d, R)); C = r.normal(size=(d, R))
        for _ in range(sweeps):
            M = np.einsum("jr,kr->jkr", B, C).reshape(-1, R)
            A = np.linalg.lstsq(M, T1.T, rcond=None)[0].T
            M = np.einsum("ir,kr->ikr", A, C).reshape(-1, R)
            B = np.linalg.lstsq(M, T2.T, rcond=None)[0].T
            M = np.einsum("ir,jr->ijr", A, B).reshape(-1, R)
            C = np.linalg.lstsq(M, T3.T, rcond=None)[0].T
        rec = np.einsum("ir,jr,kr->ijk", A, B, C)
        best = min(best, float(np.linalg.norm(T - rec) / Tn))
    return best

W = np.zeros((2, 2, 2)); W[0, 0, 1] = W[0, 1, 0] = W[1, 0, 0] = 1.0
e_w = als(W, 3, 30, 300, seed=7)
e_222 = als(mm_tensor(2), 7, 30, 300, seed=8)
print(f"SELF-TEST W rank3: {e_w:.2e}   <2,2,2> rank7: {e_222:.2e}", flush=True)
assert e_w < 1e-10 and e_222 < 1e-10, "ALS implementation still wrong - aborting"

T3 = mm_tensor(3)
out = {"self_test": {"W_rank3": e_w, "<2,2,2>_rank7": e_222}}
for R, restarts, sweeps in ((24, 60, 400), (23, 80, 400), (22, 40, 400)):
    e = als(T3, R, restarts, sweeps, seed=1000 + R)
    out[f"rank_{R}"] = {"best_rel_err": e, "restarts": restarts, "sweeps": sweeps}
    print(f"ALS <3,3,3> rank {R}: best rel err {e:.3e} ({restarts}x{sweeps})", flush=True)
json.dump(out, open("/tmp/k5_als2.json", "w"), indent=1)
print("DONE", flush=True)
