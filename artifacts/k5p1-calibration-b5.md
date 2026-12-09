# K5-P1 — search calibration (B5, 2026-12-08)

B5's contingent branch: B1-B4 raised no SIGNAL-FLAG, so B5 ran its
default — reproduce one known small tensor rank. Calibration only;
nothing here is a discovery and none of it is scored as one.

## Exact evaluator
- Strassen's rank-7 decomposition of <2,2,2> verified with exact integer
  arithmetic: reconstruction equals the tensor, max abs error 0.
- Process note worth keeping: the evaluator REJECTED two hand encodings
  of the C-leg before the correct one passed (a missing -M2 term in
  c22, then a spurious M7 term in c22). The gate caught the operator's
  own errors — the cheapest possible demonstration of why the exact
  evaluator, not the proposer, is the trust anchor.

## Search leg (random-restart CP-ALS, numpy)
- W tensor, rank 3 (control): reproduced, relative error 3.8e-16.
- <2,2,2>, rank 7 (target): reproduced, relative error 1.9e-15
  (24 restarts x 1500 ALS iterations, best of restarts).
- Both at machine precision: the ALS harness can find known ranks at
  the smallest sizes. This calibrates the instrument; it says nothing
  yet about <3,3,3> (the B1 shortlist target), where ALS-class search
  is expected to be far weaker and the evaluator, not the search, will
  carry the trust.

## Reading
K5 moves from NO-SIGNAL-YET to FLAT: instruments calibrated on both the
evaluator and search legs, no anomaly observed, none claimed.
