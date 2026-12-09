# Bench spot checks R1–R5 (W2-B5) — correlation pass only, no deep attempts

**Protocol (operator instruction, Week 2):** for each dormant reserve, one
cheap spot check — does it share machinery, evaluators, or datasets with
any active K-path, and does any Week 1/Week 2 signal correlate with it?
Strong correlations are FLAGGED for the operator, not pursued. Reserves remain
dormant; no promotion trigger has fired (no kills in Week 1 or 2).

| Bench | Backs up | Shared machinery / evaluator / dataset | Signal correlation (Wk 1–2) | Strength |
|---|---|---|---|---|
| R1 calibration exponent | K4 | **Yes — evaluator pattern identical:** Foster–Vohra/SPR is a finite-horizon minimax game against an adversary, solvable by the same exact DP skeleton as K4-P1's paging optimum; K4-P3's survivors-table protocol (candidates vs exact adversarial optimum) is R1's native experiment shape | K4's Week 2 outputs (cycle characterisation, survivors table) are calibration-shaped results: worst cases attained by extremal adversary sequences, measured against an exact optimum — the same reading R1 would produce | **STRONG — flagged** |
| R2 nonlinear ICA | K1 | Methodology only: K1-P1/P3 produce exact small-case tables of an algebraic invariant (rank, rectangle cover) vs a behavioural cost; R2's restricted-class identifiability is decided by the same *kind* of exact algebraic check on small cases. No shared code or data | K1's FLAT reading (cover = rank at n≤3, no separation at small size) is the same phenomenon R2 prices: at small/restricted sizes the invariant determines the object; separation, if any, lives at scale | MODERATE |
| R3 Data Shapley dichotomy | K3 | **Yes — harness reuse:** exact enumeration + MILP over set families with a forbidden-configuration property is precisely K3-P2's engine (Week 2: f(4,2) = 10 exact, f(3,3) maxima on [8]/[9] exact); R3's finite-class checks are the same computation with a different property predicate | K3's Week 2 thresholds are the kind of finite exact values R3's dichotomy would be tested against at small N | **STRONG — flagged** |
| R4 QEC threshold (small instances) | K5 | Pattern only: exact small-instance verification + stochastic search (Stim-class simulation ↔ K5's exact verifier + ALS restarts). No shared code or datasets | K5-P2's Week 2 verdict (generic stochastic search stalls without structured seeds) is the same failure shape R4's decoder search should expect; a cautionary correlation, not a capability transfer | WEAK–MODERATE |
| R5 persistence invariants | K2 | Conceptual only: t_H densities are invariants of a structured object; R5 asks which invariant systems are complete for multiparameter modules. No shared machinery | Week 2's K2 status event turned on encoding/invariant choice (finite homCount vs graphon statement changed both truth-status visibility and tractability, cf. K2-P3 step map S2/S6) — the phenomenon R5 studies, at one remove | WEAK–MODERATE |

**Flags for the operator (not pursued):** R1 and R3 have strong, concrete
correlations with active harnesses (K4's minimax DP evaluator; K3's
set-family MILP engine). If either K4 or K3 ever parks/kills, its reserve
can be spot-checked at near-zero marginal cost because the instruments
already exist and are calibrated. No action taken; bench stays dormant
per the promotion rules.
