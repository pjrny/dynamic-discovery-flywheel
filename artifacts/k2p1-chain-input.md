# K2-P1 — Chain-input data for H = K_{5,5}\C_{10} (G0-lite, W2-B3)

**Target** (from K2-P4's shortlist): the Möbius ladder K_{5,5}\C_{10} —
smallest open Sidorenko pattern (10 vertices, 15 edges), still open after
the family-161 event (it sits at Sid(5), the bottom of the open threshold
interval). Data in `artifacts/datasets/k2p1-graphon-scan.json`.

## Verified by computation/inspection this batch

- H is **3-regular** (all 10 degrees = 3) and has **no dominating vertex**
  (no vertex adjacent to all 5 opposite-side vertices) → the
  Conlon–Fox–Sudakov reflection route is dead at step 1, by inspection.
- Evaluator sanity: at the constant graphon W ≡ 0.4, t(H, W) = p^15 to
  machine precision (1.0737418240e-06 both ways).
- **Extremal-shape scan:** over 400 random symmetric 3-step graphons,
  R(W) = t(H,W) / t(K₂,W)^15 has **minimum 1.031** — no sampled graphon
  comes within the PEAKING-FLAG band (ε = 10⁻²) of the bound, and none
  pressures a counterexample. Control (C4, proved): min R = 1.0045 over
  the same protocol, i.e. the proved case's near-ties are *closer* than
  anything seen for H at this resolution.

## What this gives the chain search (the path's actual product)

The entropy/Hölder chain for H, if one exists, must explain an inequality
whose slack at coarse resolution is ≥ 3% everywhere sampled — there is no
near-tight non-constant shape for a chain to latch onto, unlike the
graphon that tied at 2×10⁻⁴ in the design's worked example (that was a
hypothetical). Combined with the atlas (SOS provably cannot certify this
H; not weakly norming), the obstruction map for P1 is: **every classical
first step is either dead by inspection (reflection, gluing), dead by
theorem (SOS, norms), or starved of a near-extremal shape (entropy)**.
A viable chain would have to start from a non-classical first step.

**Scoring:** clean signal reading + chain-input dataset → q = 0.5, w = 2
(G0). Reading for K2 compilation: FLAT (no flag; obstruction mapped).
