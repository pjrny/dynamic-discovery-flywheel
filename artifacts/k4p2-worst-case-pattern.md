# K4-P2 — Worst-case pattern mining on the paging evaluator (G0, W2-B4)

**Method:** M5 mining of evaluator output (B2 calibration data regenerated
and extended: exhaustive len ≤ 9 for LRU). Data:
`artifacts/datasets/k4-paging-week2.json`.

## Findings

- LRU's worst ratio grows with sequence length exactly as the theory of
  the k+1-page cycle predicts: **1.5** (len ≤ 7) → **1.6** (len 8) →
  **1.6** (len 9), approaching k = 2 from below.
- The extremal sequences are the pure cycles through all k+1 = 3 pages:
  worst at len ≤ 7 is `0,1,2,0,1,2` (ratio 1.5); at len 8,
  `0,1,2,0,1,2,0,1` (1.6). 40% of the top-20 worst sequences are strict
  no-immediate-repeat all-3-pages sequences, and the argmax at every
  length checked is a rotation of the full cycle.

## Candidate characterisation (the path's deliverable)

> On the (pages = k+1, cache = k) paging instance, the worst-case ratio
> of every marking-class algorithm tested is attained by the full
> (k+1)-cycle, and the ratio approaches k only as the cycle repeats —
> finite-horizon worst cases are cycle prefixes.

This is the known extremal structure, recovered from the tables rather
than assumed — the mining pipeline works and the characterisation is now
an artefact K4-P1's G1 adversary can be seeded with (start from cycles,
not random sequences).

**Scoring:** expected deliverable (candidate characterisation) landed →
q = 0.5, w = 2 (G0). Reading: FLAT — the pattern is the classical one;
a non-cycle extremal family would have been the anomaly.
