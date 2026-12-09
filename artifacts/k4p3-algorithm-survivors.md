# K4-P3 — Candidate algorithm survivors table (G0, W2-B4)

**Method:** M4-shape candidates (standard paging heuristics, proposed
unchanged) fed into the K4-P1 exact evaluator: ratio vs exhaustive DP
optimum on **all** request sequences over 3 pages, len ≤ 7 (3,279
sequences), k = 2. Data: `artifacts/datasets/k4-paging-week2.json`,
code `k4_eval.py`.

| Algorithm | Worst ratio (len ≤ 7) | Witness sequence | Verdict |
|---|---|---|---|
| LRU | 1.500 | 0,1,2,0,1,2 | SURVIVES (≤ k = 2) |
| FIFO | 1.500 | 0,1,2,0,1,2 | SURVIVES (≤ k = 2) |
| FWF (flush-when-full) | 1.500 | 0,1,2,0,1,0 | SURVIVES (≤ k = 2) |
| LIFO | **2.333** | 0,1,2,1,2,1,2 | **DIES** — exceeds k = 2 |

The evaluator's verdicts reproduce the classical theory exactly (LRU/FIFO/
FWF are k-competitive; LIFO is not competitive) — a second, independent
calibration of the K4 harness at the *algorithm* level, and the path's
deliverable: a survivors table with witnesses. Any future candidate
(potential-function variants included) enters through this same gate.

**Scoring:** deliverable landed → q = 0.5, w = 2 (G0). Reading: FLAT
(verdicts match known theory; a survivor *beating* the pack or a death of
a classical algorithm would have been the anomaly — neither occurred).
