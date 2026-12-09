#!/usr/bin/env python3
"""K5-P1 G1 (W3-B2): structured-seed decomposition attempt on <3,3,3>.

P2's verdict (W2-B4): plain ALS cannot reproduce the known rank-23
(stalls at 1.5e-02); any serious attempt needs structured initialisation.
This G1 tests exactly that prescription, with three seed classes:
  A: drop-and-polish - best plain-ALS rank-24 factors, weakest term
     dropped, ALS polish at rank 23 (+ small perturbations).
  B: basis-transformed naive - exact rank-27 naive decomposition, random
     orthogonal change of basis on each mode (rank-preserving), terms
     ranked by norm product, top 23 kept, ALS polish.
  C: block-Strassen - exact rank-26 decomposition from the 2+1 block
     split (Strassen on the <2,2,2> block, naive on rectangular
     blocks), 3 weakest terms dropped, ALS polish at rank 23.
Gate discipline: self-test (W rank 3, <2,2,2> rank 7) and exact integer
verification of both exact seeds run BEFORE any <3,3,3> number is read.
"""
import json
import numpy as np

def mm_tensor(m):
    T = np.zeros((m * m, m * m, m * m))
    for i in range(m):
        for j in range(m):
            for k in range(m):
                T[i * m + j, j * m + k, i * m + k] = 1.0
    return T

def unfoldings(T):
    d = T.shape[0]
    return (T.reshape(d, -1),
            T.transpose(1, 0, 2).reshape(d, -1),
            T.transpose(2, 0, 1).reshape(d, -1))

def als_polish(T, A, B, C, sweeps):
    d = T.shape[0]
    T1, T2, T3 = unfoldings(T)
    for _ in range(sweeps):
        M = np.einsum("jr,kr->jkr", B, C).reshape(-1, A.shape[1])
        A = np.linalg.lstsq(M, T1.T, rcond=None)[0].T
        M = np.einsum("ir,kr->ikr", A, C).reshape(-1, A.shape[1])
        B = np.linalg.lstsq(M, T2.T, rcond=None)[0].T
        M = np.einsum("ir,jr->ijr", A, B).reshape(-1, A.shape[1])
        C = np.linalg.lstsq(M, T3.T, rcond=None)[0].T
    return A, B, C

def rel_err(T, A, B, C):
    rec = np.einsum("ir,jr,kr->ijk", A, B, C)
    return float(np.linalg.norm(T - rec) / np.linalg.norm(T))

def als_random(T, R, restarts, sweeps, seed):
    d = T.shape[0]
    rng = np.random.default_rng(seed)
    best, best_f = np.inf, None
    for _ in range(restarts):
        A = rng.normal(size=(d, R)); B = rng.normal(size=(d, R)); C = rng.normal(size=(d, R))
        A, B, C = als_polish(T, A, B, C, sweeps)
        e = rel_err(T, A, B, C)
        if e < best: best, best_f = e, (A, B, C)
    return best, best_f

def term_norms(A, B, C):
    return np.linalg.norm(A, axis=0) * np.linalg.norm(B, axis=0) * np.linalg.norm(C, axis=0)

# ---------- self-test gate ----------
W = np.zeros((2, 2, 2)); W[0, 0, 1] = W[0, 1, 0] = W[1, 0, 0] = 1.0
e_w, _ = als_random(W, 3, 20, 300, seed=7)
e_222, _ = als_random(mm_tensor(2), 7, 20, 300, seed=8)
print(f"SELF-TEST W rank3: {e_w:.2e}   <2,2,2> rank7: {e_222:.2e}", flush=True)
assert e_w < 1e-10 and e_222 < 1e-10, "ALS gate failed - aborting"

T = mm_tensor(3)
out = {"self_test": {"W_rank3": e_w, "<2,2,2>_rank7": e_222}}

# ---------- exact seed C: block-Strassen rank 26 ----------
# Strassen terms for <2,2,2>, basis order (0,0),(0,1),(1,0),(1,1) per mode
# mode A index (i,j), mode B index (j,k), mode C index (i,k).
STR = [  # (avec, bvec, cvec)
    ((1,0,0,1),  (1,0,0,1),   (1,0,0,1)),
    ((0,0,1,1),  (1,0,0,0),   (0,0,1,-1)),
    ((1,0,0,0),  (0,1,0,-1),  (0,1,0,1)),
    ((0,0,0,1),  (-1,0,1,0),  (1,0,1,0)),
    ((1,1,0,0),  (0,0,0,1),   (-1,1,0,0)),
    ((-1,0,1,0), (1,1,0,0),   (0,0,0,1)),
    ((0,1,0,-1), (0,0,1,1),   (1,0,0,0)),
]
# verify Strassen block exactly (integer arithmetic)
A2 = np.array([t[0] for t in STR], dtype=object).T
B2 = np.array([t[1] for t in STR], dtype=object).T
C2 = np.array([t[2] for t in STR], dtype=object).T
rec = np.einsum("ir,jr,kr->ijk", A2.astype(float), B2.astype(float), C2.astype(float))
assert np.array_equal(rec, mm_tensor(2)), "Strassen factors wrong - aborting"
print("Strassen <2,2,2> block: exact (integer check passed)", flush=True)

def block_terms(I, J, L):
    """Exact decomposition of the <|I|,|J|,|L|> block embedded in <3,3,3>.
    I = i-indices, J = j-indices, L = l-indices (subsets of {0,1,2})."""
    terms = []
    if len(I) == 2 and len(J) == 2 and len(L) == 2:
        for (av, bv, cv) in STR:
            A = np.zeros(9); B = np.zeros(9); C = np.zeros(9)
            for a in range(4):
                i, j = I[a // 2], J[a % 2]
                A[i * 3 + j] = av[a]
            for a in range(4):
                j, l = J[a // 2], L[a % 2]
                B[j * 3 + l] = bv[a]
            for a in range(4):
                i, l = I[a // 2], L[a % 2]
                C[i * 3 + l] = cv[a]
            terms.append((A, B, C))
    else:  # naive block decomposition
        for i in I:
            for j in J:
                for l in L:
                    A = np.zeros(9); B = np.zeros(9); C = np.zeros(9)
                    A[i * 3 + j] = 1.0; B[j * 3 + l] = 1.0; C[i * 3 + l] = 1.0
                    terms.append((A, B, C))
    return terms

parts = [{0, 1}, {2}]
all_terms = []
for I in parts:
    for J in parts:
        for L in parts:
            all_terms += block_terms(sorted(I), sorted(J), sorted(L))
A26 = np.array([t[0] for t in all_terms]).T
B26 = np.array([t[1] for t in all_terms]).T
C26 = np.array([t[2] for t in all_terms]).T
e26 = rel_err(T, A26, B26, C26)
print(f"Block-Strassen seed: rank {A26.shape[1]}, rel err {e26:.2e}", flush=True)
assert A26.shape[1] == 26 and e26 < 1e-12, "block seed not exact - aborting"
out["block_seed"] = {"rank": 26, "rel_err": e26}

# ---------- Phase A: regenerate rank-24 near-miss (plain ALS) ----------
e24, f24 = als_random(T, 24, 40, 500, seed=2400)
A24, B24, C24 = f24
print(f"Plain ALS rank 24 (regenerated): {e24:.3e}", flush=True)
out["plain_rank24_regen"] = e24

rng = np.random.default_rng(3100)
results = {}

def try_seeds(name, seed_list, R=23, sweeps=800):
    best = np.inf
    for (A, B, C) in seed_list:
        A, B, C = als_polish(T, A.copy(), B.copy(), C.copy(), sweeps)
        best = min(best, rel_err(T, A, B, C))
    results[name] = best
    print(f"Seed class {name}: best rank-{R} rel err {best:.3e} over {len(seed_list)} seeds", flush=True)
    return best

# Class A: drop weakest term of rank-24 factors + perturbations
n24 = term_norms(A24, B24, C24)
drop = int(np.argmin(n24))
keep = [r for r in range(24) if r != drop]
seedsA = []
for s in range(16):
    sc = 0.0 if s == 0 else 0.05
    seedsA.append((A24[:, keep] + sc * rng.normal(size=(9, 23)),
                   B24[:, keep] + sc * rng.normal(size=(9, 23)),
                   C24[:, keep] + sc * rng.normal(size=(9, 23))))
try_seeds("A_drop_and_polish", seedsA)

# Class B: basis-transformed naive rank 27, top-23 by norm
naive = []
for i in range(3):
    for j in range(3):
        for l in range(3):
            A = np.zeros(9); B = np.zeros(9); C = np.zeros(9)
            A[i * 3 + j] = 1.0; B[j * 3 + l] = 1.0; C[i * 3 + l] = 1.0
            naive.append((A, B, C))
A27 = np.array([t[0] for t in naive]).T; B27 = np.array([t[1] for t in naive]).T; C27 = np.array([t[2] for t in naive]).T
assert rel_err(T, A27, B27, C27) < 1e-12
seedsB = []
for s in range(16):
    QA, _ = np.linalg.qr(rng.normal(size=(9, 9)))
    QB, _ = np.linalg.qr(rng.normal(size=(9, 9)))
    QC, _ = np.linalg.qr(rng.normal(size=(9, 9)))
    At, Bt, Ct = QA @ A27, QB @ B27, QC @ C27
    nn = term_norms(At, Bt, Ct)
    top = np.argsort(-nn)[:23]
    seedsB.append((At[:, top], Bt[:, top], Ct[:, top]))
try_seeds("B_basis_transformed_naive", seedsB)

# Class C: block-Strassen rank 26, drop 3 weakest, polish at 23
n26 = term_norms(A26, B26, C26)
keepC = list(np.argsort(-n26)[:23])
seedsC = []
for s in range(16):
    sc = 0.0 if s == 0 else 0.03
    seedsC.append((A26[:, keepC] + sc * rng.normal(size=(9, 23)),
                   B26[:, keepC] + sc * rng.normal(size=(9, 23)),
                   C26[:, keepC] + sc * rng.normal(size=(9, 23))))
try_seeds("C_block_strassen_truncated", seedsC)

out["structured_rank23"] = results
out["plain_rank23_baseline_W2"] = 1.5e-02
json.dump(out, open("/tmp/k5_p1_g1.json", "w"), indent=1)
print("DONE", json.dumps(results), flush=True)
