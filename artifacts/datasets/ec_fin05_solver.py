#!/usr/bin/env python3
"""FIN-05 standalone solver (EA-3 completion).

Finds a 2-colouring of [1..177] with no monochromatic 5-term AP
(the W(2,5) = 178 extremal boundary), by numpy-accelerated
min-conflicts. Any colouring found is verified by an independent
exact recount over all 5-term APs before being recorded.

History: the batch SA stalled at 83 violated APs in the verified
EA-3 run; a pure-Python min-conflicts run was too slow and its
process was terminated mid-solve. This vectorised version is the
one whose result the EA-3 correction artefact reports.
"""
import json
import numpy as np

N, K = 177, 5
aps = [(a, d) for d in range(1, (N - 1) // (K - 1) + 1) for a in range(1, N - (K - 1) * d + 1)]
ap_arr = np.array([[a + i * d - 1 for i in range(K)] for (a, d) in aps], dtype=int)
cell_aps = [np.array([t for t in range(len(aps)) if c in ap_arr[t]], dtype=int) for c in range(N)]

def solve(seed, max_steps=100000):
    r = np.random.default_rng(seed)
    col = r.integers(0, 2, size=N)
    sums = col[ap_arr].sum(axis=1)
    bad_mask = (sums == 0) | (sums == K)
    for step in range(max_steps):
        bad_idx = np.flatnonzero(bad_mask)
        if len(bad_idx) == 0:
            return col, step
        t = bad_idx[r.integers(0, len(bad_idx))]
        cells = ap_arr[t]
        # delta for flipping each candidate cell (vectorised over its APs)
        best_cell, best_delta = None, 10**9
        for cell in cells:
            idxs = cell_aps[cell]
            s = sums[idxs]
            before = int(np.count_nonzero((s == 0) | (s == K)))
            s2 = s + (1 if col[cell] == 0 else -1)
            after = int(np.count_nonzero((s2 == 0) | (s2 == K)))
            if after - before < best_delta:
                best_delta, best_cell = after - before, cell
        if best_delta > 0 and r.random() < 0.5:
            best_cell = cells[r.integers(0, K)]
        delta = 1 if col[best_cell] == 0 else -1
        col[best_cell] ^= 1
        idxs = cell_aps[best_cell]
        sums[idxs] += delta
        bad_mask[idxs] = (sums[idxs] == 0) | (sums[idxs] == K)
    return col, max_steps

col, steps = solve(5)
# independent exact verification
viol = 0
for (a, d) in aps:
    vals = [int(col[a + i * d - 1]) for i in range(K)]
    if len(set(vals)) == 1:
        viol += 1
out = {"entry": "FIN-05", "solver": "numpy min-conflicts (standalone)",
       "colouring_found": bool(viol == 0), "violated_APs_exact_recount": viol,
       "steps": steps, "colouring": [int(x) for x in col] if viol == 0 else None}
print(f"FIN-05: colouring found: {viol == 0} (exact recount violations: {viol}, steps {steps})")
json.dump(out, open("artifacts/datasets/ec-fin05.json", "w"), indent=1)
