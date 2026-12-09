# Bench funnel-down R1–R5 (W3-B3) — spot checks funneled to concrete actions

**Operator instruction (Week 3):** funnel Week 2's bench spot checks down
to what we *would do* for each reserve — specific actions, costs, and
the active machinery each rides on. Execute only the two cheap
STRONG-correlation actions (R1, R3); R2/R4/R5 remain written lists.
Bench items stay bench: nothing here promotes anything; readings that
look promotion-worthy are flagged, and promotion remains a user
decision (phase2-design §2.5 triggers unchanged).

## R1 — calibration exponent (backs up K4) — STRONG

*Rides on: K4-P3's survivors protocol (candidates vs exact adversarial
optimum) + K4-P1's DP skeleton pattern.*

- **A1 — EXECUTED this batch** (`artifacts/bench-r1-spot-experiment.md`):
  candidate forecasters vs exact worst-case adversary on the
  finite-horizon calibration game, T = 6–12, 5-point grid. Cost S.
- **A2 — exact minimax table:** backward induction over per-bin
  (count, outcome-sum) states, 3-bin grid, T ≤ 8; first exact values to
  set against the Ω(T^0.544) / O(T^0.663) exponent band. Cost S–M
  (state growth is the cliff). Same DP skeleton as A1's adversary.
- **A3 — SPR at scale (promotion-gated):** randomised SPR-style
  forecaster + Monte-Carlo worst-case estimation at T ~ 10²–10³.
  Cost M. Spot value only; no proof content.
- **Promotion trigger:** K4 parks/kills, or operator decision.

## R2 — nonlinear ICA, restricted classes (backs up K1) — MODERATE

*Rides on: K1-P1/P3's exact small-case methodology only (no shared
code or data). NOT executed.*

- **A1 — small-case identifiability algebra:** 2-source mixtures with
  polynomial nonlinearities; identifiability decided by Jacobian-rank /
  resultant computations (sympy) on the restricted class. Cost S.
- **A2 — decided-class gap table:** catalogue which restricted classes
  (sparse mixing, non-Gaussian independent components, …) have decided
  identifiability, in the same table format as K1's rank-vs-bounds
  seed dataset. Cost S, desk work.
- **Promotion trigger:** K1 parks/kills, or operator decision.

## R3 — certified Data Shapley dichotomy (backs up K3) — STRONG

*Rides on: K3-P2's enumeration-over-set-families engine (same shape:
enumerate a family, test a property predicate exactly) and its MILP.*

- **A1 — EXECUTED this batch** (`artifacts/bench-r3-spot-check.md`):
  coverage-class certificate check — exact Shapley values vs the
  additive per-element certificate, verified in exact rational
  arithmetic on all 4,096 enumerated instances. Cost S.
- **A2 — find the class boundary:** extend the predicate swap to
  weighted coverage (rational weights), then coverage-plus-one-
  threshold-term hybrids; locate the smallest class where the
  certificate form breaks. Cost S–M, same engine.
- **A3 — MILP certificate feasibility:** encode "an additive
  certificate exists" as a feasibility problem over the enumerated
  lattice at N = 5. Cost M, rides K3-P2's MILP directly.
- **Promotion trigger:** the sunflower remainder collapses into
  constant-chasing (R3's own problem.md condition), or operator decision.

## R4 — correlated-noise QEC threshold (backs up K5) — WEAK–MODERATE

*Rides on: no code — only K5's calibration protocol pattern (exact
small-instance verification before any search number is trusted).
NOT executed.*

- **A1 — simulator calibration:** Stim-class simulation reproducing
  one published small-code threshold point, B5-style (calibrate the
  instrument before reading anything from it). Cost S–M.
- **A2 — correlated-noise spot instance:** small surface code,
  two-parameter correlated error model, MWPM decoder baseline;
  record the failure-shape table. Pre-registered expectation (from
  K5-P2's verdict): generic search stalls without structured seeds.
  Cost M.
- **Promotion trigger:** K5 targets prove catalogue-absent or search
  saturates, or operator decision.

## R5 — persistence invariant trade-offs (backs up K2) — WEAK–MODERATE

*Rides on: nothing mechanical — the exact-enumeration pattern and
K2's invariant-choice question, conceptually. NOT executed.*

- **A1 — tiny-module invariant computation:** 2-parameter persistence
  modules with ≤ 3 generators; rank invariant + Hilbert series
  computed exactly over a small enumerated family. Cost S–M.
- **A2 — incompleteness table:** pairs of non-isomorphic modules in
  the family with identical invariants — the R5 analogue of K5-P4's
  flattening-blindness dataset ("where the cheap invariant cannot
  see"). Cost S.
- **Promotion trigger:** operator decision only — R5's own problem.md
  prices it as the most expensive promotion on the bench (a
  programme, not a single statement).

## Execution outcomes (this batch)

- **R1-A1 and R3-A1 executed** — see their artefacts. Both ran at
  S cost, $0 external, on the first attempt, which is itself the
  funnel-down finding: the STRONG ratings were justified — the
  instruments transferred without modification of shape.
- **Promotion-worthy flags:** none. Both readings are calibration-
  grade (the machinery works; the open questions are untouched).
  R3-A1's exact-certificate pass on 4,096/4,096 instances is the
  expected easy-side result, not an anomaly. Bench stays dormant.
