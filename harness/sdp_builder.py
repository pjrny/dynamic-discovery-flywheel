#!/usr/bin/env python3
"""Small Clarabel/SCS standard-form SDP builder (CD-SDP1, 2026-12-09).

Problem form:  min c^T x
  s.t.  S_b(x) >= 0  (PSD blocks, S_b(x) = S_b0 + sum_m x_m S_bm, symmetric)
        g(x) >= 0    (linear inequalities, g(x) = g0 + sum_m x_m g_m)
        h(x) == 0    (linear equalities)

Variables are plain floats; PSD blocks are parametrised by symmetric-matrix
coefficients. Conversion to svec (upper triangle, column-major,
off-diagonals x sqrt(2)) is internal, per harness/clarabel_smoke.py.

Both solvers take the identical form  min c^T x  s.t.  Ax + s = b, s in K,
with cone rows ordered zero, nonnegative, PSD (SCS canonical order, also
valid for Clarabel's explicit cone list).
"""
import math

import numpy as np
import scipy.sparse as sp

import clarabel

SQRT2 = math.sqrt(2.0)


def svec(mat):
    """Column-major upper-triangle vectorisation, off-diagonals x sqrt(2).
    Accepts a dense ndarray or a scipy sparse matrix (only i<=j entries are
    read; a symmetric matrix stored with both (i,j) and (j,i) is handled by
    taking the upper triangle once)."""
    if sp.issparse(mat):
        coo = mat.tocoo()
        n = mat.shape[0]
        out = np.zeros(n * (n + 1) // 2, dtype=float)
        # svec position of (i,j), i<=j, column-major: j*(j+1)//2 + i
        for i, j, v in zip(coo.row, coo.col, coo.data):
            if i > j:
                continue
            out[j * (j + 1) // 2 + i] += float(v) * (SQRT2 if i != j else 1.0)
        return out
    n = mat.shape[0]
    out = []
    for j in range(n):
        for i in range(j + 1):
            v = float(mat[i, j])
            out.append(v * SQRT2 if i != j else v)
    return np.array(out, dtype=float)


def svec_nz(mat):
    """Nonzero entries of svec(mat) as (index_array, value_array). Iterates
    only over stored entries for sparse input — the dense O(L) scan per
    variable is what made the d=10 build unusable (see CD-SDP1)."""
    if sp.issparse(mat):
        coo = mat.tocoo()
        idx, vals = [], []
        for i, j, v in zip(coo.row, coo.col, coo.data):
            if i > j:
                continue
            idx.append(j * (j + 1) // 2 + i)
            vals.append(float(v) * (SQRT2 if i != j else 1.0))
        return np.array(idx, dtype=int), np.array(vals, dtype=float)
    sv = svec(mat)
    nz = np.nonzero(sv)[0]
    return nz, sv[nz]


def _assemble(nvars, obj, psd, ineq, eq):
    """Build (A, b, cones_clarabel, cone_scs) from the collected blocks."""
    rows = []
    rhs = []
    cones = []
    cone_scs = {}
    # zero cone (equalities) first
    if eq:
        for const, lin in eq:
            row = {v: -c for v, c in lin.items()}
            rows.append(row)
            rhs.append(float(const))
        cones.append(clarabel.ZeroConeT(len(eq)))
        cone_scs["z"] = len(eq)
    # nonnegative cone (inequalities)
    if ineq:
        for const, lin in ineq:
            row = {v: -c for v, c in lin.items()}
            rows.append(row)
            rhs.append(float(const))
        cones.append(clarabel.NonnegativeConeT(len(ineq)))
        cone_scs["l"] = len(ineq)
    # PSD blocks
    sizes = []
    for size, const_mat, lin_mats in psd:
        base = len(rows)
        L = size * (size + 1) // 2
        bvec = svec(const_mat)
        for r in range(L):
            rows.append({})
            rhs.append(float(bvec[r]))
        for var, mat in lin_mats.items():
            idx, vals = svec_nz(mat)
            for r, val in zip(idx, vals):
                rows[base + r][var] = rows[base + r].get(var, 0.0) - float(val)
        cones.append(clarabel.PSDTriangleConeT(size))
        sizes.append(size)
    if sizes:
        cone_scs["s"] = sizes
    # sparse A
    data, ri, ci = [], [], []
    for r, row in enumerate(rows):
        for var, val in row.items():
            if val != 0.0:
                data.append(val)
                ri.append(r)
                ci.append(var)
    A = sp.csc_matrix((data, (ri, ci)), shape=(len(rows), nvars))
    b = np.array(rhs, dtype=float)
    c = np.array(obj, dtype=float)
    return A, b, c, cones, cone_scs


class SDPBuilder:
    def __init__(self):
        self.nvars = 0
        self.obj = []
        self.psd = []    # (size, const_mat, {var: mat})
        self.ineq = []   # (const, {var: coef})
        self.eq = []     # (const, {var: coef})

    def var(self, obj=0.0):
        i = self.nvars
        self.nvars += 1
        self.obj.append(float(obj))
        return i

    def vars(self, n, obj=0.0):
        return [self.var(obj) for _ in range(n)]

    def add_psd(self, size, const_mat, lin_mats):
        # lin_mats values may be dense ndarrays or scipy sparse matrices;
        # sparse is REQUIRED for large blocks (a dense n x n array per
        # variable OOMs: see CD-SDP1 d=10).
        self.psd.append((size, const_mat, dict(lin_mats)))

    def add_ineq(self, const, lin):
        self.ineq.append((float(const), dict(lin)))

    def add_eq(self, const, lin):
        self.eq.append((float(const), dict(lin)))

    def solve(self, verbose=False, max_iter=None, tol_gap_abs=None,
              tol_gap_rel=None, tol_feas=None):
        A, b, c, cones, _ = _assemble(self.nvars, self.obj, self.psd, self.ineq, self.eq)
        settings = clarabel.DefaultSettings()
        settings.verbose = verbose
        if max_iter is not None:
            settings.max_iter = max_iter
        if tol_gap_abs is not None:
            settings.tol_gap_abs = tol_gap_abs
        if tol_gap_rel is not None:
            settings.tol_gap_rel = tol_gap_rel
        if tol_feas is not None:
            settings.tol_feas = tol_feas
        P0 = sp.csc_matrix((self.nvars, self.nvars))
        sol = clarabel.DefaultSolver(P0, c, A, b, cones, settings).solve()
        x = np.asarray(sol.x, dtype=float) if sol.x is not None else None
        return {"solver": "clarabel", "status": str(sol.status),
                "x": x, "obj": float(c @ x) if x is not None else None,
                "solve_time": getattr(sol, "solve_time", None)}

    def solve_scs(self, eps=1e-8, max_iters=20000):
        import scs
        A, b, c, _, cone_scs = _assemble(self.nvars, self.obj, self.psd, self.ineq, self.eq)
        data = {"A": A, "b": b, "c": c}
        sol = scs.solve(data, cone_scs, eps_abs=eps, eps_rel=eps,
                        eps_infeas=eps, max_iters=max_iters, verbose=False)
        x = np.asarray(sol["x"], dtype=float) if sol.get("x") is not None else None
        return {"solver": "scs", "status": str(sol.get("info", {}).get("status")),
                "x": x, "obj": float(c @ x) if x is not None else None}
