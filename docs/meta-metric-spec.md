# Flywheel meta-metrics — the self-optimisation layer

The operator asked for a metric by which the flywheel optimises *itself*
across cycles: not "are we solving problems" but "are we getting better
at industrial dynamic orthogonal discovery." Four metrics, all computable
from the existing append-only logs (`problems/*/paths/*/results.jsonl`,
`state/signals.jsonl`, `state/cost-ledger.csv`, `state/beliefs.toml` and
its git history). Each metric: definition, what improving looks like,
the per-cycle review action it triggers, and its **Weeks 1–4 baseline**
(computed 2026-12-08 from the logs; hand-counted items are labelled).

## 1. Prior calibration (Brier score of path priors vs realised q)

- **Formula.** Over all scored gate events in the cycle,
  `Brier = mean over events of (prior_mean(path) − q)²`, where
  prior_mean is the path's Beta prior mean *before* the event (priors are
  pre-registered, so this is an honest forecast score). Report alongside
  the climatology Brier (forecast = cycle mean q for every event) and the
  skill score `1 − Brier/Brier_climatology`.
- **Improving.** Brier falling cycle over cycle *with outcome variance
  present*; skill score > 0 and rising (priors beat just predicting the
  average outcome).
- **Review action.** If skill ≤ 0 for a cycle, the Phase-2-style prior
  table is re-derived before the next cycle (priors are adding noise,
  not information). If outcome variance is ~0, fix the q-rubric first —
  calibration is unidentifiable and no prior work is meaningful until
  the rubric discriminates.
- **W1–4 baseline.** 26 scored events over 20 paths; **every realised
  q = 0.5** (the rubric's "deliverable landed / obstruction localised"
  bucket absorbed 26/26 events). Brier(priors) = **0.0365** unweighted,
  0.0301 weight-weighted — but climatology Brier = **0.0000**, so the
  skill score is **undefined**: the priors were never tested, because
  the outcomes never varied. Headline baseline finding: *q-outcome
  variance = 0 across the whole first batch.* The metric's first review
  action therefore fires immediately, before any expanded cycle: the
  q-rubric needs at least one discriminating grade between "nothing" and
  "localised obstruction" (e.g. q = 0.25 for a deliverable that lands
  but is purely a re-documentation, per several W1–4 artefacts' own
  self-descriptions) — a rubric change is a user-visible [PARAM]
  decision, proposed here, not enacted here.

## 2. Detector precision (false-flag rate on control cases)

- **Formula.** Per detector version, over all control/proved-case
  evaluations in the cycle: `false-flag rate (tier) = (control
  evaluations landing in tier) / (total control evaluations)`, reported
  separately for the FLAG and CONFIRMED tiers. CONFIRMED tier is the one
  that freezes portfolios, so its rate is the headline.
- **Improving.** CONFIRMED-tier rate stays at 0 while scan volume grows;
  FLAG-tier advisory rate falls or holds as detectors gain floors
  (variance floors, matched controls, non-triviality conditions).
- **Review action.** Any CONFIRMED-tier false flag on a control →
  detector is withdrawn and re-calibrated before further scanning on
  that problem (the W4-B2 pattern). A rising FLAG-tier rate with flat
  CONFIRMED rate triggers a floor review, not a shutdown.
- **W1–4 baseline (seed data: the programme's control catches).**
  Four documented catches where a control stopped a false reading
  before it became a claim: (i) B5 — the exact tensor evaluator caught
  two operator encoding errors en route to verifying Strassen rank-7;
  (ii) W2-B4 — the ALS build's Khatri–Rao bug caught against the B5
  calibration before any number was trusted; (iii) W3-B4 — the raw
  scan minimum R = 1.0008 crossed the FLAG band on a near-constant
  graphon and was caught by the proved-C4 control (variance floor);
  (iv) W4-B3 — co-evolution's apparent wins were a length artefact,
  caught by the matched-length control. Detector v2 verification
  (W4-B2): **CONFIRMED-tier false candidates 0/2000** on the holdout
  C4 control (rate **0.0**); FLAG-tier advisory leakage **1/2000**
  (rate **0.0005**), documented. Pre-v2, both scan episodes (W3, W4)
  produced a would-be FLAG that the non-triviality condition blocked
  before CONFIRMED — i.e. pre-v2 FLAG-tier would-be rate 2/2 scans,
  CONFIRMED 0/2. Baseline headline: **CONFIRMED false-flag rate 0.0
  across the batch; the cost was paid in FLAG-tier noise, which is
  what the floors are for.**

## 3. Signal yield per cost

- **Formula.** Per cycle: `yield = (scored gate events) / (ledger rows)`,
  with companion ratios `evidence coverage = evidence-touched paths /
  total paths` and `non-FLAT rate = non-FLAT problem-readings / total
  problem-readings` (split internal vs external-event readings — an
  external ORTHOGONAL is not the flywheel's yield). Ledger cost is in
  cost classes (all rows S to date; if M/L rows appear, weight by class
  midpoint USD from the Phase 2 cost model).
- **Improving.** Yield and coverage rising at flat cost; internal
  non-FLAT rate rising above zero *without* detector precision (§2)
  degrading — a non-FLAT rate bought by loosening detectors is
  negative progress and §2 vetoes it.
- **Review action.** Yield < 0.5 for a cycle → batches are producing
  unscored work; re-scope batch definitions. Coverage stalling with
  yield healthy → the queue is over-concentrated; widen before deepening.
- **W1–4 baseline.** 35 ledger rows (all class S, $0 external) produced
  **26 scored gate events → yield 0.74**; evidence coverage **20/25
  paths (0.80)**; 20 problem-week readings: FLAT 15, NO-SIGNAL-YET 2,
  ORTHOGONAL 3 — **all three ORTHOGONAL readings are the same external
  event** (family 161), so the **internal non-FLAT rate is 0/20
  problem-weeks** (0/17 excluding NO-SIGNAL-YET). Baseline headline:
  the first batch bought calibration and coverage, not signals; the
  expanded pool (300 entries, `docs/expansion-sweep-plan.md`) is
  precisely the bet that breadth raises the internal non-FLAT rate —
  this metric is where that bet gets settled.

## 4. Evaluator reuse rate

- **Formula.** Per cycle: `reuse rate = (distinct evaluators used by at
  least one path/problem other than their home path) / (distinct
  evaluators built)`, with the raw reuse-event count alongside (one
  evaluator serving one foreign path = one event). Counted from
  artefact cross-references; until the organiser automates it, this is
  a hand count at compilation time and is labelled as such.
- **Improving.** Rate rising toward ~0.7+ as the pool grows: evaluators
  are infrastructure, and the R1/R3 effect (a bench problem inheriting a
  cluster evaluator for free) is the cheapest capacity the programme
  has. The Tier A batch EA-2 in the expansion plan (one primality
  evaluator, ten entries) is designed to move this metric.
- **Review action.** Rate < 0.3 in an expanded cycle → evaluator
  construction is being duplicated; the Tier B queue order
  (`docs/expansion-sweep-plan.md` §3) gets a reuse term added to its
  priority rule before the next cycle.
- **W1–4 baseline (hand-counted from artefacts).** 9 distinct evaluators
  built (K1 rank/bounds, K1 rectangle-cover ILP, K2 step-graphon, K3
  sunflower enumeration/MILP, K4 DP optimum, K4 survivors protocol, K5
  exact tensor verifier, K5 ALS harness, K5 flattening computation).
  Cross-use events: K4 DP skeleton → R1 (W3-B3); K4 survivors protocol
  → R1 (W3-B3); K3 engine → R3 (W3-B3) and → K3-P1 G1 thresholds
  (cross-path); K2 graphon evaluator → K2-P1 scans and detector v2
  (cross-path); K5 calibration set → K5-P2 self-test catch (cross-path).
  **5 of 9 evaluators reused ≥ once → reuse rate 0.56; 6 reuse events.**

## Per-cycle review protocol

At each cycle close-out (the B4/B5-style compilation batch), the
compilation MUST report these four metrics next to the signal map, with
the baseline column carried forward. A metric whose review action fires
is recorded in `state/signals.jsonl` as a PORTFOLIO-level entry, like
the W1–4 NO-PEAKING compilations. No metric is a target in itself:
§2 (detector precision) vetoes §3 (yield), and §1 (calibration) vetoes
any prior-driven queue decision — the ordering is deliberate, and it is
the programme's answer to Goodhart's law inside its own flywheel.
