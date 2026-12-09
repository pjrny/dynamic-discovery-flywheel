# Program summary — Discovery Flywheel, Weeks 1–4 (first batch)

Compiled 2026-12-08 at batch close-out. Sources: `state/` logs,
weekly signal maps (`artifacts/signal-map-week{1,2,3,4}.md`), and the
artefacts cited per problem. Everything below is what the batch
*established* — readings, calibrations, localised obstructions —
not aspirations. No proofs were attempted (no G3), no Lean was
written beyond lookups, nothing was submitted anywhere, and no M6
path ran, per the standing constraints.

## What the batch established, per problem

**K1 — log-rank.** The small-case landscape is exactly as classical
theory says: for the six seed functions at n ≤ 3, exact rectangle
cover number equals rank (established twice, by ILP and by an
independent greedy method-swap — the reading is not a method
artefact). The spike detector is silent and K1-P3 is parked by
score (0.231). The batch's durable K1 output is negative-space:
the M2 (formalisation) leg has no infrastructure to stand on —
log-rank is absent from formal-conjectures — and that cliff is now
priced at G0 instead of discovered late.

**K2 — Sidorenko.** Two stories. Own work is FLAT and now
well-instrumented: evaluators calibrated on proved cases, a step
map for the tree case with the obstruction localised at the
analytic graphon/entropy layer (S5/S6), a failure atlas, and — as
of Week 4 — a *fixed* scan detector (v2: variance floor + proved-
case control frontier) that mechanically reproduces the hand
classification of Week 3's false-flag episode and is clean on
holdout controls. The second story is external and dominates the
problem: openai/math family 161's claimed counterexample. As of
2026-12-08 it is mechanically rechecked and its main statement is
faithful, but no specialist review, independent Lean rebuild, or
transitive axiom audit exists, and the host graph is existential.
Both branches are pre-mapped; the Sid(r)-threshold re-aim (Branch-S)
is pre-drafted and shelved. K2's aim does not move until external
settling evidence appears and the operator decides.

**K3 — sunflower (quantitative).** The batch's most productive
exact-computation leg: f(3,2) = 6, f(4,2) = 10, f(3,3) = 12 on [8]
and 14 on [9], all exact and independently re-verified (the [10]
case is an open computation, recorded as such, not a result).
Draft v2 of the quantitative statement showed the fidelity
questions are load-bearing (whether k = 1 is in scope forces
C ≥ 1 vs a finite-case floor of 0.816), and K3-P5's obstruction map
localised the constant's whole gap to the spread lemma's
petal-extraction step. Everything downstream of the statement —
K3-P4 above all — waits on one thing: a named human's fidelity
review. That gate has survived four weeks untouched and is the
programme's single largest unspent key.

**K4 — k-server.** The evaluator stack is calibrated end-to-end
(exact DP optimum; algorithm-level survivors table matching
classical theory: LIFO dies at 2.333, LRU/FIFO/FWF survive). Week
4's G1 closed the adversarial question at this scale: a
cycle-seeded co-evolutionary adversary, checked against a
matched-length control, finds **no** extremal structure beyond the
pure (k+1)-cycle for marking-class algorithms — K4-P2's mined
characterisation is now adversary-tested, and any G2 must change
the instance class (general metrics, larger k), not the search.
K4-P1 rose 0.384 → 0.407 on the G1.

**K5 — finite tensor rank (⟨3,3,3⟩).** Calibration is thorough:
exact verification machinery caught its own operator's encoding
errors in Week 1 and has been trustworthy since; a rank-26
block-Strassen construction is verified exactly. The negative
results are equally definite: plain ALS cannot reproduce rank 23
(best 1.5e-02), and three structured seed classes cannot either
(best 2.4e-02) — truncation seeding is the wrong shape, full stop.
Week 4's decision package then established that the prescribed
fix is cheap and available: 62,029 published rank-23 schemes sit
in a public MIT dataset, and a Laderman parse into the harness
was verified exact (error 0) as a feasibility check. Meanwhile
the field moved: rank over F₂ is now proved exactly 23
(Lean-checked), so the live aim for a seeded search is ℚ/ℝ
rank-22 probes from a transcribed 23-point.

**Bench (R1–R5).** Spot-checked, funnelled down to written action
lists, and spot-executed where correlations were STRONG: R1's
calibration game ran on K4's machinery (determinism is its binding
constraint; its A2 was amended to target the randomised game) and
R3's Shapley certificate verified exactly on 4,096/4,096 instances
on K3's enumeration engine. No promotion-worthy flags; the bench
stays dormant with its A2s priced and waiting on a operator decision.

## Standing gates (unchanged by the batch)

1. **K3 human fidelity review** — draft v2 sits in
   `reviews/fidelity/`; no human has reviewed it. It unlocks
   K3-P4 and closes K3-P1. Never automated, never waived.
2. **M6 lock** — all four M6 paths (the P5s) remain rule-locked;
   the unlock rule was not met in this batch by construction.
3. **K2 external watch** — the re-aim trigger is external settling
   evidence on family 161 plus a operator decision. Week 4's watch
   found the status unchanged; no internal work is owed.
4. **Deferred list** — G2/G3, Lean beyond lookups, tensor search
   at scale, the Rust organizer build, and **any Left to Solve
   interaction** all remain deferred, exactly as at scaffold.

## Cost picture (from `state/cost-ledger.csv`)

- **External spend: $0 across all four weeks.** Every function ran
  locally (Python/NumPy/SymPy/SciPy) or as an agent session; the
  only external calls were read-only lookups.
- **Effort:** 35 logged function rows (incl. this close-out), every
  one cost class **S**. The batch ran inside the 10–20%-of-weekly-
  allotment envelope throughout, in small per-batch sessions.
- **Spot increases: exactly two**, both logged with reasons —
  W2-B2 (~+1–2% of weekly allotment: K3 exact-threshold solver
  runs, ~45 min wall-clock including one capped [10] run) and
  W3-B4 (~+1%: the authorised K2-P1 micro-probe with its evaluator
  cross-check). Weeks 1 and 4 used none.
- **Peak reserve:** never spent — no PEAKING FLAG survived its
  detector in any week (Week 3's candidate was the variance floor,
  now mechanically excluded by detector v2).

## Next-cycle options (Week 5+) — costed menu, nothing authorised

| # | Option | Cost | Gate / trigger |
|---|--------|------|----------------|
| 1 | **K5 transcription** (one scheme from the public dataset, exact in-harness verification, seeded ALS/flip-graph surface for P1+P2) | S, one batch, $0 | User decision; memo at `artifacts/k5p1-transcribe-or-park-memo-w4.md` recommends it |
| 2 | **K3 human fidelity review** of draft v2 | Human time (≤ the queue item), $0 agent budget | Needs a *named human*; unlocks K3-P4, closes K3-P1 |
| 3 | **K2 Branch-S instantiation** (Sid(r) threshold path set, pre-drafted) | M when triggered | External settling evidence on family 161 **and** operator decision; do not pre-run |
| 4 | **K2-P3 re-scope** (purely finite tree proof feeding the existing encoding) | M | User decision (from W2-B1) |
| 5 | **Bench A2 promotions**: R1 randomised-game exact table; R3 class-boundary extension | S–M each | User promotion decision; both ride existing machinery |
| 6 | **K4-P1 G2** on a changed instance class (general metrics and/or larger k) | M | Requires lifting the G2 deferral — separate user authorisation |
| 7 | **K2 branch watch, recurring** (one lookup pass per cycle) | S per pass | User decision; Week 4's pass found no change |
| 8 | **M6 unlock** | Not costed | Unlock rule unmet; stays locked until a host path completes the required gate cycle — not a Week 5 candidate |
| 9 | **GitHub publishing** (private working repository) | $0, operator-side minutes | Operator creates the empty repo and pushes from a local clone |

The batch ends with two paths in the promote band (K2-P3 0.478,
K3-P1 0.462), both waiting on decisions rather than evidence —
which is the honest summary of the whole four weeks: the
instruments are calibrated, the obstructions are localised, the
detectors are fixed, and the remaining gates are human ones.
