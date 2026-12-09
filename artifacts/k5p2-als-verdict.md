# K5-P2 — ALS method-selection verdict on ⟨3,3,3⟩ (G0, W2-B4)

**Method:** M3 leg, G0 form: plain ALS (alternating least squares) as the
stand-in for neural/RL tensor search, asked the calibration question —
*can it even reproduce the known rank-23 decomposition of ⟨3,3,3⟩?*

## Gate discipline (an evaluator catch, logged honestly)

The first ALS implementation this batch produced relative error ≈ 0.99
at every rank — a Khatri–Rao index-ordering bug, caught because the
numbers were implausible against the B5 calibration, not by inspection.
The corrected implementation was required to pass the B5 self-test
before any ⟨3,3,3⟩ number was trusted: W rank 3 → rel err 2.1e-16,
⟨2,2,2⟩ rank 7 → 1.8e-15. **Passed.** (Second time in two weeks an exact
gate caught an operator-side error before it became a reading — cf. B5.)

## Results (corrected ALS, ⟨3,3,3⟩, ‖T‖-relative residuals)

| Target rank | Restarts × sweeps | Best rel err | Verdict |
|---|---|---|---|
| 24 | 60 × 400 | 1.4e-03 | approaches, does not converge |
| 23 (known achievable) | 80 × 400 | 1.5e-02 | **does not reproduce** |
| 22 (below best known) | 40 × 400 | 3.9e-02 | does not reach (expected) |

Residuals are monotone in rank, as they must be, but plain ALS stalls
around 1e-2 at the known-achievable rank 23: at this scale it is
sample-inefficient to the point of uselessness as a *discovery*
instrument without structured initialisation (the known rank-23
decompositions come from structured constructions, not generic
optimisation). 

**Method-selection verdict (the deliverable):** for the ⟨3,3,3⟩ target,
K5-P1's evolutionary leg with structured seeds outranks the M3/ALS leg;
P2 should not be funded at G1 in plain-ALS form. Any future M3 attempt
needs a warm-start mechanism (e.g. initialisation from the rank-24
near-miss factors) to be worth its gate.

**Scoring:** deliverable (decompositions attempted + method-selection
verdict) landed → q = 0.5, w = 2 (G0). Reading: FLAT — a reproduced
rank-23 would have been calibration-grade good news; a rank-22
decomposition would have been PEAKING (checked: none, best 22-residual
is 3.9e-02, nowhere near a decomposition).
