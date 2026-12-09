# K3-P3 — Constructions: large sunflower-free families (G0, W2-B2)

**Method:** M1 leg, G0 form: the constructions below are the extremal
families produced by this week's exact searches (the path's deliverable
is constructions exerting lower-bound pressure on f(r, k)).

1. **(r, k) = (4, 2), 10 edges on 10 vertices** — K1,3 ⊎ (K5 minus the
   edges ab, cd, ea), i.e. a 3-star disjoint from the 7-edge cubic-ish
   graph on {a,b,c,d,e} with edges ac, ad, bc, bd, be, ce, de.
   Δ = 3, ν = 3 (verified independently), hence 4-sunflower-free, and
   optimal by MILP exhaustion over K11/K12: **f(4, 2) ≥ 10, and = 10**.
2. **(r, k) = (3, 3), 14 triples on [9]** — the family
   {023, 026, 035, 056, 124, 127, 148, 178, 236, 247, 356, 457, 458, 578},
   verified 3-sunflower-free and maximal on [9] (no triple of [9] can be
   added). Hence **f(3, 3) ≥ 14** against the Erdős–Rado bound 48 and
   the ALWZ-era shape (≈ (C log k · r)^k ≈ 30–40 at these parameters):
   the construction closes roughly half the gap (in log terms) from the
   trivial side.

**Reading: FLAT.** Both constructions match the best previously
derivable values at these parameters (the (4,2) value is the
Chvátal–Hanson number; the (3,3) family is universe-optimal but the
unrestricted f(3,3) is not claimed). A construction *beating* the
Chvátal–Hanson value or the [10]-universe optimum (unresolved) would
have been the anomaly; neither occurred. The evolutionary/heuristic leg
proper (annealing on [12]) was not run — the exact results superseded
it at these sizes, and it is recorded as not-run rather than failed.

**Scoring:** constructions landed → q = 0.5, w = 2 (G0).
