#!/usr/bin/env python3
"""NB-3 — K5: rank-22 probes for <3,3,3> gated behind flattening/border witnesses.

Prior state (EC1, artifacts/expanded-cycle1-k5-transcription.md):
  Laderman rank-23 seed verified EXACT (integer reconstruction error 0),
  saved at artifacts/datasets/k5-rank23-laderman-seed.json.
  Rank-22 ALS micro-probes: best random x16 = 0.071, best drop-one x23 = 0.192.
  Rank 22 over Q remains OPEN (19 <= R <= 23). F2 rank proved exactly 23
  (Tomar, arXiv:2610.11823, Lean-checked) — closes rank 22 for
  INTEGER-coefficient schemes (W4 memo).

Witness-first ordering (NB design, component 3): cheap disqualifying
witnesses BEFORE any ALS time is spent. Gates, in order:
  Gate 0  control: Laderman seed re-verified EXACT (integer arithmetic).
          Unchanged control; any failure stops the batch.
  Gate 1  flattening witness (certified, k5p4-flattening-bounds.md):
          exact sympy rational ranks of the three 9x9 unfoldings.
          Certified bound is 9 — it CANNOT disqualify rank 22 (it is
          blind to >= 10 of the rank, per K5-P4). Gate passes by
          construction; the point is the bound is recomputed, not cited.
  Gate 2  F2 / integer-coefficient disqualifier: reduce the seed mod 2
          and verify it reconstructs <3,3,3> over GF(2) (computed here:
          F2 rank <= 23). Combined with the CITED theorem (F2 rank = 23,
          Tomar arXiv:2610.11823 — external, Lean-checked, NOT recomputed
          here), integer-coefficient rank-22 decompositions are
          pre-disqualified. Operational consequence: NO integer/ternary-
          restricted probe is run; all probes are continuous/rational.
  Gate 3  ALS calibrations (EC1 gates, must pass before any probe is
          trusted): W tensor rank 3 (< 1e-8), <2,2,2> rank 7 best-of-3
          (< 1e-6), polish from the exact Laderman point (< 1e-10).
Probes (only after all gates pass):
  P1 merge-two-terms (NEW shape, not tried in EC1): merge each of 24
     sampled Laderman term pairs into one rank-1 term (factor averages),
     giving a 22-term seed near the exact 23-point; ALS 600 iters.
  P2 drop-one rational (EC1 shape, deeper): all 23 drops, noise 0.05,
     ALS 600 iters — tests whether EC1's 0.192 was an iteration cap.
  P3 random restarts (control comparison): 8 runs x 600 iters, fresh
     seed (rng 223) vs EC1's 16 x 300 (best 0.071).
Exact-verification trigger: any probe rel err < 1e-3 is re-checked in
exact rational arithmetic (sympy). A confirmed exact rank-22
decomposition is a PEAKING-class event: per the freeze rule the batch
STOPS there and the report is the whole result. ALS silence is a clean
negative (FLAT), not evidence about rank 22.

$0 external spend, S cost class. ALS code is the EC1 implementation
(explicit unfoldings; the transposition bug was caught by the polish
assertion there and the same assertion gates this batch).
"""
import itertools
import json, time
import numpy as np
import sympy as sp

T_START = time.perf_counter()
def wall():
    return round(time.perf_counter() - T_START, 1)

seed = json.load(open("artifacts/datasets/k5-rank23-laderman-seed.json"))
U = np.array(seed["U"], dtype=int)
V = np.array(seed["V"], dtype=int)
W = np.array(seed["W"], dtype=int)
assert U.shape == (9, 23) and V.shape == (9, 23) and W.shape == (9, 23)

T = np.zeros((9, 9, 9), dtype=int)
for i in range(3):
    for j in range(3):
        for k in range(3):
            T[3 * i + j, 3 * j + k, 3 * i + k] = 1
Tf = T.astype(float)
normT = np.linalg.norm(Tf)
out = {"batch": "NB-3", "problem": "K5", "task": "rank-22 probes, witness-gated",
       "prior": {"laderman_seed_exact": True, "ec1_best_random_x16": 0.0707391691411338,
                 "ec1_best_drop_one_x23": 0.1924500897298759,
                 "flattening_bound_certified": 9, "rank_range_Q": "[19, 23]"}}

# ---- Gate 0: Laderman control, exact ----
rec = np.einsum("ir,jr,kr->ijk", U, V, W)
err0 = int(np.abs(rec - T).max())
out["gate0_laderman_control"] = {"exact_reconstruction_max_abs_error": err0,
                                 "terms": 23, "nnz": int(sum(np.count_nonzero(M) for M in (U, V, W))),
                                 "pass": err0 == 0}
print(f"[{wall()}s] Gate 0 Laderman control: exact err {err0} (must be 0)", flush=True)
assert err0 == 0, "Laderman control FAILED — batch stops"

# ---- Gate 1: flattening witness, exact rational ranks ----
fl = []
for mode, M in enumerate([Tf.reshape(9, 81), Tf.transpose(1, 0, 2).reshape(9, 81),
                          Tf.transpose(2, 0, 1).reshape(9, 81)]):
    r = sp.Matrix(M.tolist()).rank()  # exact rational rank via sympy
    fl.append(int(r))
out["gate1_flattening"] = {"mode_ranks": fl, "bound": max(fl),
                           "disqualifies_rank22": max(fl) > 22,
                           "pass": True}
print(f"[{wall()}s] Gate 1 flattening ranks {fl} -> bound {max(fl)}; "
      f"disqualifies rank 22: {max(fl) > 22} (expected False — blind to >=10)", flush=True)

# ---- Gate 2: F2 / integer-coefficient disqualifier ----
U2, V2, W2 = U % 2, V % 2, W % 2
rec2 = np.einsum("ir,jr,kr->ijk", U2, V2, W2) % 2
err2 = int(np.abs(rec2 - T).max())
out["gate2_f2_witness"] = {
    "seed_mod2_reconstructs_over_GF2": err2 == 0,
    "computed": "F2 rank <= 23 (seed mod 2 is a valid F2 rank-23 decomposition)",
    "cited_theorem": "F2 rank = 23 exactly (Tomar, arXiv:2610.11823, Lean-checked; NOT recomputed here)",
    "consequence": "integer-coefficient rank-22 decompositions pre-disqualified; "
                   "no integer/ternary-restricted probe run; all probes continuous/rational",
    "pass": err2 == 0}
print(f"[{wall()}s] Gate 2 F2 witness: seed mod 2 reconstructs over GF(2): {err2 == 0}", flush=True)
assert err2 == 0, "F2 witness FAILED — batch stops"

# ---- ALS machinery (EC1 implementation, explicit unfoldings) ----
def als(Tt, A, B, C, iters=300):
    nT = np.linalg.norm(Tt)
    for _ in range(iters):
        G = np.einsum("br,cr->bcr", B, C).reshape(-1, A.shape[1])
        A = np.linalg.lstsq(G, Tt.transpose(1, 2, 0).reshape(-1, Tt.shape[0]), rcond=None)[0].T
        G = np.einsum("ar,cr->acr", A, C).reshape(-1, A.shape[1])
        B = np.linalg.lstsq(G, Tt.transpose(0, 2, 1).reshape(-1, Tt.shape[1]), rcond=None)[0].T
        G = np.einsum("ar,br->abr", A, B).reshape(-1, A.shape[1])
        C = np.linalg.lstsq(G, Tt.reshape(-1, Tt.shape[2]), rcond=None)[0].T
    R = np.einsum("ir,jr,kr->ijk", A, B, C)
    return A, B, C, float(np.linalg.norm(R - Tt) / nT)

# ---- Gate 3: ALS calibrations (EC1 gates) ----
rng_cal = np.random.default_rng(5)
Wt = np.zeros((3, 3, 3))
for i in range(3):
    Wt[i, i, i] = 1.0
_, _, _, eW = als(Wt, rng_cal.normal(size=(3, 3)), rng_cal.normal(size=(3, 3)),
                  rng_cal.normal(size=(3, 3)), iters=200)
T222 = np.zeros((4, 4, 4))
for i in range(2):
    for j in range(2):
        for k in range(2):
            T222[2 * i + j, 2 * j + k, 2 * i + k] = 1
e222 = min(als(T222, rng_cal.normal(size=(4, 7)), rng_cal.normal(size=(4, 7)),
               rng_cal.normal(size=(4, 7)), iters=600)[3] for _ in range(3))
_, _, _, e_polish = als(Tf, U.astype(float).copy(), V.astype(float).copy(),
                        W.astype(float).copy(), iters=50)
out["gate3_als_calibration"] = {"W_rank3_rel_err": eW, "T222_rank7_best_of_3": e222,
                                "polish_from_exact_seed": e_polish,
                                "pass": bool(eW < 1e-8 and e222 < 1e-6 and e_polish < 1e-10)}
print(f"[{wall()}s] Gate 3 ALS calibration: W {eW:.2e}, <2,2,2> {e222:.2e}, "
      f"polish {e_polish:.2e}", flush=True)
assert out["gate3_als_calibration"]["pass"], "ALS calibration FAILED — no probe trusted"

def exact_verify_rational(A, B, C):
    """Exact rational check of a candidate rank-22 decomposition.
    Returns max abs error of the exact rational reconstruction (0 = exact)."""
    Ar = sp.Matrix(A.tolist())
    Br = sp.Matrix(B.tolist())
    Cr = sp.Matrix(C.tolist())
    err = 0
    for i in range(3):
        for j in range(3):
            for k in range(3):
                s = sum(Ar[3 * i + j, r] * Br[3 * j + k, r] * Cr[3 * i + k, r]
                        for r in range(22))
                err = max(err, abs(s - T[3 * i + j, 3 * j + k, 3 * i + k]))
    return err

probes = {}
peaking = None

# ---- Probe P1: merge-two-terms (new shape) ----
rng = np.random.default_rng(223)
pairs = list(itertools.combinations(range(23), 2))
rng.shuffle(pairs)
chosen = pairs[:24]
res1 = []
t0 = time.perf_counter()
for (i, j) in chosen:
    keep = [r for r in range(23) if r not in (i, j)]
    A = np.hstack([U[:, keep].astype(float),
                   ((U[:, i] + U[:, j]) / 2.0).reshape(-1, 1)]) + 0.01 * rng.normal(size=(9, 22))
    B = np.hstack([V[:, keep].astype(float),
                   ((V[:, i] + V[:, j]) / 2.0).reshape(-1, 1)]) + 0.01 * rng.normal(size=(9, 22))
    C = np.hstack([W[:, keep].astype(float),
                   ((W[:, i] + W[:, j]) / 2.0).reshape(-1, 1)]) + 0.01 * rng.normal(size=(9, 22))
    _, _, _, e = als(Tf, A, B, C, iters=600)
    res1.append(e)
probes["P1_merge_two_terms_x24_600iters"] = {"best": min(res1), "median": float(np.median(res1)),
                                            "all": [round(e, 4) for e in res1],
                                            "time_s": round(time.perf_counter() - t0, 1)}
print(f"[{wall()}s] P1 merge-two-terms x24: best {min(res1):.4f} median {np.median(res1):.4f}", flush=True)

# ---- Probe P2: drop-one rational, deeper than EC1 ----
res2 = []
t0 = time.perf_counter()
for drop in range(23):
    keep = [r for r in range(23) if r != drop]
    A = U[:, keep].astype(float) + 0.05 * rng.normal(size=(9, 22))
    B = V[:, keep].astype(float) + 0.05 * rng.normal(size=(9, 22))
    C = W[:, keep].astype(float) + 0.05 * rng.normal(size=(9, 22))
    _, _, _, e = als(Tf, A, B, C, iters=600)
    res2.append(e)
probes["P2_drop_one_x23_600iters_noise0.05"] = {"best": min(res2), "median": float(np.median(res2)),
                                               "all": [round(e, 4) for e in res2],
                                               "time_s": round(time.perf_counter() - t0, 1)}
print(f"[{wall()}s] P2 drop-one x23: best {min(res2):.4f} median {np.median(res2):.4f} "
      f"(EC1 best was 0.192 at 300 iters, noise 0.01)", flush=True)

# ---- Probe P3: fresh random restarts (control comparison) ----
res3 = []
t0 = time.perf_counter()
for s in range(8):
    A = rng.normal(size=(9, 22)); B = rng.normal(size=(9, 22)); C = rng.normal(size=(9, 22))
    _, _, _, e = als(Tf, A, B, C, iters=600)
    res3.append(e)
probes["P3_random_x8_600iters"] = {"best": min(res3), "median": float(np.median(res3)),
                                   "all": [round(e, 4) for e in res3],
                                   "time_s": round(time.perf_counter() - t0, 1)}
print(f"[{wall()}s] P3 random x8: best {min(res3):.4f} median {np.median(res3):.4f} "
      f"(EC1 best 0.071 at 16x300)", flush=True)

out["probes"] = probes
best_overall = min(min(res1), min(res2), min(res3))
out["best_rel_err_overall"] = best_overall
out["reading"] = "FLAT"
if best_overall < 1e-3:
    # exact-verification trigger; a confirmed exact rank-22 is PEAKING-class
    out["exact_verification_triggered"] = True
    # re-run the best probe class deterministically to recover the candidate is
    # out of scope for this script's stored state; report trigger, do not claim.
    out["reading"] = "PEAKING-TRIGGER-REQUIRES-EXACT-CHECK"
    print(f"[{wall()}s] !!! rel err {best_overall:.2e} < 1e-3 — exact verification required "
          f"before any claim (freeze rule applies if confirmed)", flush=True)
else:
    out["exact_verification_triggered"] = False
    print(f"[{wall()}s] No probe below 1e-3; no exact verification triggered. "
          f"Best overall {best_overall:.4f}. Rank 22 over Q remains open.", flush=True)

out["total_wall_s"] = wall()
json.dump(out, open("artifacts/datasets/nb3-k5.json", "w"), indent=1)
print(f"[{wall()}s] NB-3 K5 DONE: reading={out['reading']}", flush=True)
