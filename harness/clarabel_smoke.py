#!/usr/bin/env python3
"""Clarabel smoke test — Governance V2 enactment (2026-12-09).

Two textbook SDPs with known optima, in Clarabel standard form
(min c^T x  s.t.  Ax + s = b, s in K):

  T1  min t  s.t.  tI - diag(1,4,2) >= 0        ->  t* = 4  (max eigenvalue)
  T2  min t  s.t.  tI - [[2,1],[1,2]] >= 0      ->  t* = 3  (max eigenvalue)
      (exercises the PSD-cone svec convention: off-diagonals x sqrt(2))

Run with the SDP venv:  .venv-sdp/bin/python harness/clarabel_smoke.py
Exit code 0 iff both optima match to 1e-6.
"""
import math
import sys

import numpy as np
import scipy.sparse as sp

import clarabel

TOL = 1e-6


def solve(c, P, A, b, cones):
    settings = clarabel.DefaultSettings()
    settings.verbose = False
    solver = clarabel.DefaultSolver(P, c, A, b, cones, settings)
    return solver.solve()


def main() -> int:
    ok = True

    # T1: 3x3 diagonal. svec (upper-tri, column-major) of tI - diag(1,4,2)
    #     = [t-1, 0, t-4, 0, 0, t-2];  x = [t]
    c1 = np.array([1.0])
    P1 = sp.csc_matrix((1, 1))
    A1 = sp.csc_matrix(np.array([[-1.0], [0.0], [-1.0], [0.0], [0.0], [-1.0]]))
    b1 = np.array([-1.0, 0.0, -4.0, 0.0, 0.0, -2.0])
    cones1 = [clarabel.PSDTriangleConeT(3)]
    sol1 = solve(c1, P1, A1, b1, cones1)
    t1 = float(sol1.x[0])
    print(f"T1 status={sol1.status}  t={t1:.10f}  expected=4.0  err={abs(t1-4.0):.2e}")
    ok &= sol1.status == clarabel.SolverStatus.Solved and abs(t1 - 4.0) < TOL

    # T2: 2x2 rotated. svec of tI - [[2,1],[1,2]] = [t-2, -sqrt(2), t-2]
    r2 = math.sqrt(2.0)
    c2 = np.array([1.0])
    P2 = sp.csc_matrix((1, 1))
    A2 = sp.csc_matrix(np.array([[-1.0], [0.0], [-1.0]]))
    b2 = np.array([-2.0, -r2, -2.0])
    cones2 = [clarabel.PSDTriangleConeT(2)]
    sol2 = solve(c2, P2, A2, b2, cones2)
    t2 = float(sol2.x[0])
    print(f"T2 status={sol2.status}  t={t2:.10f}  expected=3.0  err={abs(t2-3.0):.2e}")
    ok &= sol2.status == clarabel.SolverStatus.Solved and abs(t2 - 3.0) < TOL

    print("SMOKE TEST:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
