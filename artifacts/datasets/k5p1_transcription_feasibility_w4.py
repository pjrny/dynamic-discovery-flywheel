#!/usr/bin/env python3
"""K5-P1 transcribe-or-park: PARTIAL feasibility check (W4-B4).

Scope (per the Week 4 tasking): locate a published rank-23 <3,3,3>
decomposition in machine-readable form and parse its format. This is
NOT the full transcription (no dataset import, no ALS polish seeding,
no harness integration) — it establishes, with evidence, what the
transcription option concretely involves.

Source parsed here: Laderman's 1976 scheme as printed in the AFTD
formalisation page for `matrix3_tensor_rank_le_23_of_comm_ring`
(rainwangphy.github.io/aftd-platform), which lists all 23 triads in
Lean `!![...]` matrix syntax, coefficients in {-1, 0, 1}, and records
that the list is kernel-checked in Lean (verified 06 Oct 2026,
axioms: Classical.choice, Quot.sound, propext). The triads below are
copied verbatim from that page.

Parse: each triad is (u, v, w), 3x3 matrices flattened row-major;
u weighs A-entries, v weighs B-entries, w weighs C-entries with
w[i,j] scaling output entry (i,j) — the same row-major C convention
as this repo's harness (k5_p1_g1.py: rec = sum_r A[i,r] B[j,r] C[k,r]
over the <3,3,3> tensor T[(i,j),(j,k),(i,k)]).

Parse validation: exact integer reconstruction of the 9x9x9 tensor
from the parsed factors vs the true matmul tensor (max abs error
must be 0), plus a float bilinear evaluation on random A, B.
"""
import json
import numpy as np

TRIADS = [
 ("1,1,1;-1,-1,0;0,-1,-1", "0,0,0;0,1,0;0,0,0", "0,1,0;0,0,0;0,0,0"),
 ("1,0,0;-1,0,0;0,0,0", "0,-1,0;0,1,0;0,0,0", "0,0,0;1,1,0;0,0,0"),
 ("0,0,0;0,1,0;0,0,0", "-1,1,0;1,-1,-1;-1,0,1", "0,0,0;1,0,0;0,0,0"),
 ("-1,0,0;1,1,0;0,0,0", "1,-1,0;0,1,0;0,0,0", "0,1,0;1,1,0;0,0,0"),
 ("0,0,0;1,1,0;0,0,0", "-1,1,0;0,0,0;0,0,0", "0,1,0;0,1,0;0,0,0"),
 ("1,0,0;0,0,0;0,0,0", "1,0,0;0,0,0;0,0,0", "1,1,1;1,1,0;1,0,1"),
 ("-1,0,0;0,0,0;1,1,0", "1,0,-1;0,0,1;0,0,0", "0,0,1;0,0,0;1,0,1"),
 ("-1,0,0;0,0,0;1,0,0", "0,0,1;0,0,-1;0,0,0", "0,0,0;0,0,0;1,0,1"),
 ("0,0,0;0,0,0;1,1,0", "-1,0,1;0,0,0;0,0,0", "0,0,1;0,0,0;0,0,1"),
 ("1,1,1;0,-1,-1;-1,-1,0", "0,0,0;0,0,1;0,0,0", "0,0,1;0,0,0;0,0,0"),
 ("0,0,0;0,0,0;0,1,0", "-1,0,1;1,-1,-1;-1,1,0", "0,0,0;0,0,0;1,0,0"),
 ("0,0,-1;0,0,0;0,1,1", "0,0,0;0,1,0;1,-1,0", "0,1,0;0,0,0;1,1,0"),
 ("0,0,1;0,0,0;0,0,-1", "0,0,0;0,1,0;0,-1,0", "0,0,0;0,0,0;1,1,0"),
 ("0,0,1;0,0,0;0,0,0", "0,0,0;0,0,0;1,0,0", "1,1,1;1,0,1;1,1,0"),
 ("0,0,0;0,0,0;0,1,1", "0,0,0;0,0,0;-1,1,0", "0,1,0;0,0,0;0,1,0"),
 ("0,0,-1;0,1,1;0,0,0", "0,0,0;0,0,1;1,0,-1", "0,0,1;1,0,1;0,0,0"),
 ("0,0,1;0,0,-1;0,0,0", "0,0,0;0,0,1;0,0,-1", "0,0,0;1,0,1;0,0,0"),
 ("0,0,0;0,1,1;0,0,0", "0,0,0;0,0,0;-1,0,1", "0,0,1;0,0,1;0,0,0"),
 ("0,1,0;0,0,0;0,0,0", "0,0,0;1,0,0;0,0,0", "1,0,0;0,0,0;0,0,0"),
 ("0,0,0;0,0,1;0,0,0", "0,0,0;0,0,0;0,1,0", "0,0,0;0,1,0;0,0,0"),
 ("0,0,0;1,0,0;0,0,0", "0,0,1;0,0,0;0,0,0", "0,0,0;0,0,1;0,0,0"),
 ("0,0,0;0,0,0;1,0,0", "0,1,0;0,0,0;0,0,0", "0,0,0;0,0,0;0,1,0"),
 ("0,0,0;0,0,0;0,0,1", "0,0,0;0,0,0;0,0,1", "0,0,0;0,0,0;0,0,1"),
]

def parse(mat):
    rows = mat.split(";")
    return np.array([[int(x) for x in row.split(",")] for row in rows], dtype=object)

U = np.stack([parse(t[0]).ravel() for t in TRIADS], axis=1)  # 9 x 23
V = np.stack([parse(t[1]).ravel() for t in TRIADS], axis=1)
W = np.stack([parse(t[2]).ravel() for t in TRIADS], axis=1)

out = {"source": "AFTD page for matrix3_tensor_rank_le_23_of_comm_ring (Laderman 1976 triads, Lean-listed)",
       "n_terms": int(U.shape[1]),
       "factor_shape": list(U.shape),
       "coefficient_set": sorted({int(x) for M in (U, V, W) for x in M.ravel()}),
       "nnz_total": int(sum(np.count_nonzero(M) for M in (U, V, W)))}

# exact integer reconstruction of the <3,3,3> tensor
T = np.zeros((9, 9, 9), dtype=object)
for i in range(3):
    for j in range(3):
        for k in range(3):
            T[3 * i + j, 3 * j + k, 3 * i + k] = 1
rec = np.einsum("ir,jr,kr->ijk", U.astype(int), V.astype(int), W.astype(int))
err = int(np.abs(rec - T.astype(int)).max())
out["exact_reconstruction_max_abs_error"] = err

# float bilinear evaluation sanity (the source's own semantics)
rng = np.random.default_rng(1)
A = rng.normal(size=(3, 3)); B = rng.normal(size=(3, 3))
M = (U.astype(float).T @ A.ravel()) * (V.astype(float).T @ B.ravel())
C = (W.astype(float) @ M).reshape(3, 3)
out["bilinear_eval_max_abs_error_vs_matmul"] = float(np.abs(C - A @ B).max())

print(json.dumps(out, indent=1))
assert out["n_terms"] == 23 and err == 0
json.dump(out, open("artifacts/datasets/k5p1-transcription-feasibility-w4.json", "w"), indent=1)
print("parse check PASSED: 23 terms, exact reconstruction error 0")
