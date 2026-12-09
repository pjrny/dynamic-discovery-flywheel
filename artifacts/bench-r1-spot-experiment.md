# R1-A1 — calibration spot experiment (W3-B3, bench — unscored)

**Protocol:** K4-P3's survivors shape, transplanted unchanged: named
candidate strategies fed into an exact adversarial evaluator (full game
tree, exact rational arithmetic), worst case reported. Game: binary
outcomes, forecaster announces p from the grid {0, ¼, ½, ¾, 1},
adversary replies y ∈ {0,1} adaptively; calibration error
Cal = (1/T)·Σ_bins |Σ_{t∈bin}(p_t − y_t)|. Code:
`artifacts/datasets/bench_r1_r3_spots.py`. Cost S, $0 external.

## Survivors table (exact worst-case Cal)

| Candidate | T=6 | T=8 | T=10 | Verdict |
|---|---|---|---|---|
| const ½ | 0.500 | 0.500 | 0.500 | survives (trivially) |
| hedged frequency (snap-to-grid, shrink one step toward ½) | 0.542 | 0.531 | 0.550 | survives — best adaptive |
| empirical frequency (FTL) | 0.625 | 0.625 | 0.625 | **dies** — worse than const |
| last outcome | 0.917 | 0.938 | 0.950 | **dies catastrophically** (the LIFO of this table) |

**Exact deterministic minimax** (backward induction, 3-bin grid
{0, ½, 1}, per-bin count/sum states): value = **exactly ½** at
T = 3, 4, 5, 6 — no deterministic strategy on the grid beats the
constant forecaster at these horizons.

## Reading

The transplant worked on the first attempt, and R1's native phenomenon
is already visible at T ≤ 10: **determinism is the binding
constraint.** FTL — the obvious candidate — is exploitable; hedging
recovers most but not all of the gap; the exact DP confirms no
deterministic strategy does better than ½. This is the small-T shadow
of the classical fact that calibration requires randomisation, and it
sharpens the funnel: **action A2 as originally written (deterministic
exact table) is a dead end by theorem, now confirmed computationally**
— the exact-value table that could touch the Ω(T^0.544)/O(T^0.663)
band must be built for the *randomised* game (mixed-strategy DP / LP
values) or for the known lower-bound adversary constructions. The
funnel doc's A2 is amended accordingly in the Week 3 compilation.

**Flag check:** calibration-grade, as expected — no promotion-worthy
reading. Bench stays dormant. Unscored (bench has no pre-registered
rubric; no belief update).
