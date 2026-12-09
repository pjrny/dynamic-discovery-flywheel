# Governance Layer v2 + lightweight SDP solving — DESIGN

**Status: APPROVED AND ENACTED 2026-12-09.** The operator approved the
full design (D1–D18) plus amendments D19–D20 on 2026-12-09. The
enacted operating rules live in `docs/governance-v2-enacted.md`; the
solver is installed and smoke-tested (recorded there). This file
remains the design rationale of record. (Original status, when
written: DESIGN ONLY — nothing enacted.) It extends the existing machinery — the q-rubric and pool
priors (`docs/risk-reward-layer.md`), the gate-personality ledger
(`state/gate-ledger.csv`), the meta-metric spec and its anti-Goodhart
ordering (`docs/meta-metric-spec.md`), the NB components
(`docs/nb-batch-design.md`), and the Quick Sweep's family map
(`docs/cluster-map.md`, `artifacts/quick-sweep-600-report.md`) — and
replaces none of it. Every numbered decision at the end is the operator's
to approve / edit / skip individually.

Sources for Part A were checked against primary project documentation
(SCS docs at cvxgrp.org, Clarabel.rs / CRAN reference for Clarabel
0.11.x, embotech/JuMP solver tables for ECOS, cvxpy.org install and
solver pages for CVXPY, neos-server.org solver and FAQ pages for NEOS)
on 2026-12-09 — not blog claims.

---

# Part A — Lightweight SDP solving for the SDP family

## A.0 What the family actually needs

The SDP family is 16 entries (`pool/clusters.jsonl`). Their shapes,
from the pool records:

| Shape class | Entries | Scale |
|---|---|---|
| Flag-algebra / finite extremal SDPs | GT-30, GT-44 | small dense SDPs; matrix sizes in the tens |
| Lovász theta / independence bounds | GT-41 (powers of C₇) | tiny |
| Delsarte / Schrijver coding bounds | 420, 421, 497 | small–moderate |
| Kissing-number / sphere-packing LP–SDP bounds | FIN-12, FIN-13 | moderate LP/SDP |
| SDP bounds + configuration search | FIN-16, LV-05 | small–moderate |
| NPA hierarchy (I3322) | 599 | small at low hierarchy levels |
| SDP relaxations, Werner-state entanglement cost | 598 | small copy numbers |
| Self-testing robustness SDP | QI-09 | small, per-protocol |
| Conformal-bootstrap feasibility | PH-01, PH-02, EX-07 | **SDPB-shaped**: at full scale these are large, high-derivative-order feasibility problems |

So 13 of 16 entries are small (PSD blocks at most ~100×100, constraint
counts at most ~10⁴) — ordinary conic-solver territory. The 3 bootstrap
entries are the exception: at G0 they were shadow-scoped, and **any**
double-precision solver keeps them shadow-scoped at G0; full-scale
bootstrap is what SDPB exists for, and SDPB (arbitrary precision, MPI,
a platform build, not a package) is exactly the heavy install the operator
declined. The QS shadows were already tight (I3322: shadow 0.250 vs
0.250875 exact), so for most of the family a solver's job is
*certification* of the shadow values, not discovery of new ones.

Current VM: Python 3.12, numpy/scipy present (OPT already runs
scipy/HiGHS), no cvxpy, no installs to date. Machine is small
(4 cores, ~8 GB RAM) — install weight and runtime footprint are real
constraints, per the operator's direction.

## A.1 Options, verified

| Option | Licence | Install weight | Bindings | Accuracy class | Warm start | SDP fit |
|---|---|---|---|---|---|---|
| **Clarabel** (Oxford Control, Clarabel.rs) | Apache-2.0 | One prebuilt wheel (MBs); no compiler, no system packages | Python (pip `clarabel`), Rust native, Julia, R | **Interior-point** (primal-dual, homogeneous embedding); default tolerances 1e-8; chordal decomposition for SDPs on by default | No classical warm start (interior-point); supports *data updates* on a built model, but chordal decomposition — which SDPs usually trigger — blocks them | Full PSD cone; the small dense SDPs above are its home territory |
| **SCS** (cvxgrp) | MIT | One wheel (C core); also ships as a CVXPY dependency | Python (pip `scs`), C, Julia, R | **First-order ADMM**; default tolerance 1e-4; 1e-6 achievable slowly, 1e-8 not realistic | **Yes** — warm-start flag + `scs_update` for b/c changes; factorisation caching | Full PSD cone; fine at G0 tolerances, weak where a bound must be certified tightly |
| **ECOS** (embotech) | **GPLv3** | One wheel, but see fit | Python, C, Julia, R | Interior-point | No | **Disqualified: ECOS solves SOCPs only — it has no PSD cone** (JuMP solver table: ECOS SDP column empty; embotech docs describe an SOCP solver). It could only touch SDP fragments reducible to SOC, which is none of the 16 as stated. Also dropped as a CVXPY dependency in CVXPY 1.6, and maintenance is dormant |
| **CVXPY** (front-end, not a solver) | Apache-2.0 | Heaviest of the lightweight set: pulls its own compiled extension **plus** Clarabel + SCS + OSQP + HiGHS wheels | Python only | Whatever the backend gives; default conic backend is Clarabel (since CVXPY 1.5) | Passes through to backend where supported | Excellent modelling ergonomics (flag algebras and NPA are painful to hand-assemble); but it is surface area, not capability — everything it would call is installable directly |
| **MOSEK** | Commercial (free academic licence exists, licence-file managed) | Full platform install | many | Interior-point, high accuracy | Yes | Fails the operator's lightweight test on licence friction and install weight alone; **not evaluated further** |
| **Hosted: NEOS Server** (SDPA, SDPLR, SDPT3, SeDuMi, CSDP, MOSEK hosted at ASU) | Free academic service | Zero local install | XML-RPC / email / web submission in SDPA or SeDuMi format | Real solvers, up to arbitrary precision (SDPA-GMP/QD) | n/a | **Not credible as a loop dependency** — see A.2 |

## A.2 Hosted services — the honest verdict

NEOS is the only credible hosted SDP service found, and it is real:
free, programmatically submittable (XML-RPC), with genuine SDP solvers.
It still fails as something the loop may *depend on*:

- It is a best-effort academic queue: no SLA, no rate guarantee;
  the short-priority queue caps at **5 minutes CPU**, general limits
  are 8 h / 3 GB, and queue latency is unbounded.
- Jobs are effectively public research artefacts (job numbers and
  result listings are retrievable; the service is designed for open
  academic use), so unpublished programme state would leave the machine.
- A cron-driven loop that blocks on an external queue it cannot
  time-bound breaks the programme's budget accounting (cost rows are
  local and S-class by construction).

**Verdict: no hosted SDP service is credible as a programmatic
dependency for this programme.** NEOS is reasonable as a *manual,
per-use, operator-approved* cross-check on a single entry (e.g. one
arbitrary-precision SDPA-GMP confirmation), and is designed into the
decision list as exactly that and nothing more.

## A.3 Recommendation

**Install Clarabel only** (`pip install clarabel`, Apache-2.0, one
wheel, Rust core — thematically and practically the lightest
interior-point option), called **directly through its Python API**,
not through CVXPY. Rationale:

- Interior-point accuracy (1e-8 defaults) is what turns the SDP
  family's q = 0.25 shadow readings into certified readings; SCS's
  1e-4 first-order accuracy would leave the tight shadows (I3322-class)
  uncertified at exactly the digits that matter.
- One wheel, no compiler, no licence friction, no platform. If it is
  ever removed, the family falls back to shadows with no other change.
- CVXPY is deliberately *not* recommended now: it installs both
  candidate solvers plus more, to buy modelling ergonomics the
  programme doesn't yet need at 16 hand-assembled entries. Revisit if
  the family grows past ~50 entries or an NPA/flag-algebra generator
  is built.
- **SCS is the optional second install** (MIT, warm-startable) — not
  for accuracy but as the *independent second evaluator* for the
  d_H-style disagreement detector (NB-2 pattern) on SDP outcomes:
  two solvers of different algorithm classes disagreeing on a bound is
  a scored detector reading; agreeing is a cheap cross-certification.
  This is a separate decision (D2) from the primary install.

**Fallback if the operator declines any install:** the status quo is
already designed — exact shadows at q = 0.25, family verdict stays
SCOPED-FLAT, and the predictor layer of §A.4 still runs (shadows
predict; nothing verifies; the calibration set stays empty and the
design says so). No other part of this document depends on a solver
existing, except that B-layer predictor scoring for SDP entries has
nothing to score against.

## A.4 The predictor pattern (solver as verifier, not oracle)

Whether or not a solver is installed, SDP work runs predictor-first:

1. **Predict.** The cheap node — the existing shadow machinery
   (exact small cases, LP relaxations via scipy/HiGHS, known theta /
   Delsarte values) — declares, *before any solver call*: predicted
   feasibility/bound value, a tolerance band, and its declared
   information set (see §B.2). This is the gate-ledger posture habit
   applied to a number instead of a q grade.
2. **Verify a sample.** The solver runs on a sample of predictions:
   in the first solver pass, all 16 entries (16 is small; this builds
   the calibration set). Afterwards, verification is spot-checked
   under the same SPRT discipline as §B.1 — the solver is the
   expensive control, and controls are sampled, not universal.
3. **Score.** Prediction vs solver outcome enters the gate ledger as
   predictor rows (§B.2 scoring): |predicted − realised| within band
   = on target. A systematic shadow bias (e.g. shadows consistently
   0.001 optimistic on NPA entries) is a *finding about the shadow
   evaluator*, repriced at cycle close like a posture.

---

# Part B — Governance Layer v2

Design inputs are the operator's 2026-12-09 directions: family patterns
promoted to assumptions held by the parent layer; assumptions
spot-checked at a statistically sized rate rather than re-verified
universally; predictor–actor node pairs scored for calibration;
governance metrics beyond the flat signal classes; very few hard
parameters at the top; nothing that limits discovery.

## B.1 Family-pattern universal assumptions

### B.1.1 What an assumption is

A **family assumption** is a *named, mechanically checkable predicate*
over a family's G0 outcomes — e.g. "every ENUM entry's G0 outcome is
PARK at q = 0.25 with no control anomaly" — never a vibe and never a
claim about the underlying mathematics. It is a statement about *this
programme's evaluator behaviour on this family*, which is the only
kind of universal the sweep actually observed.

**Promotion rule.** When a family's first **n = 10** scored entries
(in published queue order) satisfy the predicate with **100%
consistency**, the predicate is promoted to a family assumption and
recorded in an **assumption register** (a new append-only state file,
same pattern as the gate ledger). Downstream work in that family may
then *rely* on the assumption: a predicted-conforming entry receives
the reduced check (witness/shadow leg, ≈ 0.25 of a full G0) instead
of the full check. The assumption is carried by the parent layer —
batches inherit it; they do not re-derive it.

### B.1.2 How an assumption is policed: acceptance sampling + SPRT + posterior

Three standard tools, each doing the job it is for:

- **Bayesian posterior on the violation rate θ.** Prior Beta(1, 1).
  Promotion at 10/10 clean gives Beta(1, 11): mean θ ≈ 0.083, 95%
  upper credible bound ≈ **0.24**. This must be stated plainly in the
  register: *a fresh assumption is weak evidence.* n = 10 at 100% is
  the operator's promotion trigger, not a certification — certification
  is what spot-checks accumulate.
- **Rule of three** for the certification target: after m consecutive
  clean independent checks, the 95% upper bound on θ is ≈ 3/m.
  Excluding θ ≥ 5% at 95% confidence needs **m ≈ 60** clean checks;
  θ ≥ 10% needs 30; θ ≥ 2% needs 150.
- **SPRT** (sequential probability ratio test) for the running
  decision, so a broken assumption is caught in a handful of checks
  and a healthy one is confirmed without fixing a sample size in
  advance. Test H₀: θ ≤ p₀ = 0.02 (healthy) vs H₁: θ ≥ p₁ = 0.15
  (broken), α = 0.05, β = 0.10. Log-likelihood increments: clean
  check −0.142, violation +2.01. Boundaries: confirm at LLR ≤ −2.25
  (≈ **16–20 consecutive clean checks**), revoke at LLR ≥ +2.89
  (**two violations revoke**, from any realistic position; one
  violation costs ~30 subsequent clean checks to re-confirm).
  Expected decision sample: ~20 checks if healthy, ~13 if broken.

**Spot-check rate ρ** is *derived per family*, not fixed: it is set
so the family accumulates checks at the pace its size and exposure
require, and it **decays as the posterior matures** — ρ ≈ 0.20–0.25
while cumulative clean checks < 60, decaying toward a **floor of
0.03** once the 95%/5% exclusion is reached. The floor is never zero:
assumptions are spot-checked forever, just cheaply. (This is the
operator's "test ~3 of 100" intuition with its honest statistics: 3 clean
checks exclude only θ ≥ ~63% — a smoke alarm, not a certification.
3% is the right *mature* rate; it is not the right *starting* rate.)

**Cost asymmetry** sets the target p*: a check costs 1 G0 unit; a
missed violation exposes every downstream entry that relied on the
assumption to re-scoring (tens of units in a big family) — an
asymmetry of ≥ 20:1, which is what justifies the 60-check / 5%
target for families ≥ 50 members.

### B.1.3 Worked numbers for the real families

| Family | Size | After promotion (n=10) | Spot-check ρ (early → mature) | Checks per pass | Verdict |
|---|---|---|---|---|---|
| ENUM | 120 | 110 relying | 0.20 → 0.03 | ~22 | Full assumption economics; 95%/5% exclusion in ~3 passes |
| SIEVE | 78 | 68 relying | 0.25 → 0.03 | ~17 | Same |
| OPT | 77 | 67 relying | 0.25 → 0.03 | ~17 | Same |
| SIM | 60 | 50 relying | 0.25 → 0.03 | ~13 | Same, but predicates are statistical: p₁ relaxed to 0.20 (estimator behaviour has soft violations) |
| ALG | 55 | 45 relying | 0.15 → 0.03 | ~7 | **Deterministic-predicate exception:** ALG checks are exact; a violation is a falsification (evaluator bug), not a sample from θ. SPRT degenerates — **one violation revokes immediately** and triggers an evaluator audit |
| SDP | 16 | 6 relying | — | — | **No assumption.** Six relying entries cannot accumulate even one SPRT decision (~16–20 checks) inside the family; per-entry checks stay. Assumptions don't pay below ~30 members |
| GRAPHON 5, DP 5, QEC 3, TDA 1, OTHER 3 | ≤5 | — | — | — | Below n = 10 by construction: promotion impossible, per-entry forever |
| DESK | 177 | — | — | — | **Excluded.** No evaluator → no checkable predicate. A "desk pattern" would be a claim-count, which is precisely the Chain-Theory failure mode the NB design already rejected |

### B.1.4 Net cost effect — stated honestly

Assumptions save nothing on a family's *first* pass: the first pass
pays full price to earn the pattern. The saving is on **repeat
passes** (deepening cycles, re-verification after an evaluator
change, second looks) over big-family entries. Per relying entry,
expected cost = ρ·1 + (1−ρ)·0.25 (full check on spot-checks, reduced
witness/shadow check otherwise):

- early ρ = 0.20 → **0.40 units/entry ≈ 60% saving** on re-checks;
- mature ρ = 0.05 → **0.29 units/entry ≈ 71% saving**.

Against the QS baseline (328 newly scored entries in the five big
families), one full repeat pass costs ~328 units naively vs ~131
under early-stage assumptions — ~197 G0 units avoided, before
counting control-set inheritance (a batch in an assumed family
inherits the family's control pass instead of re-running it; QS ran
9 cluster batches, each with its own control set). The saving is
real but conditional: **if the programme never re-passes a family,
assumptions save nothing** — they are an investment that pays on
repetition, which the rolling-pool design (problems deepen rather
than being consumed) does generate.

## B.2 Predictor–actor node pairs

### B.2.1 The pairing

Generalising §A.4 and the gate postures: work is issued in **pairs**.

- The **predictor node** declares, before execution, one of:
  (i) a *pattern prediction* — "entry X conforms to family assumption
  A" with a declared probability; or (ii) a *routing prediction* — a
  probability distribution over methods/gates (M1–M5, M7, gate
  ladder) for a cluster member. Declarations are pre-registered in
  the ledger, exactly as postures already are.
- The **actor node** (an evaluator, a solver, a batch) executes; the
  outcome scores the prediction. Nothing about execution changes —
  the pairing is a scoring layer over work that already happens.

### B.2.2 Scoring: calibration against the declared information set

Predictions are scored with proper scoring rules (Brier for
probabilities, log-loss for routing distributions) — the same
machinery as meta-metric §1, so predictor calibration is commensurate
with path-prior calibration and reported beside it.

The accountability rule is the operator's, formalised: **a prediction is
scored against its declared information set** — the inputs logged at
declaration time (entry record, family statistics, register state).

- A node is **not** penalised for a failure caused by a falsified
  premise that was not detectable from its inputs. *Worked example —
  entry 328:* the pool paraphrase was not the Redmond–Sun conjecture;
  its falsity was only detectable by running the enumeration. The
  pool text was the predictor's input, and a node is accountable for
  inconsistencies *detectable from* its inputs, not for the truth of
  its inputs. No penalty; the correction lands on the pool text.
- A node **is** accountable for what its inputs contained and for
  its own artefacts. *Worked example — FIN-05 (EC1):* the
  machiavellian gate declared 0.55; the run's own extremal-colouring
  artefact did not reproduce and the claim was withdrawn. The failure
  was inside the run's control → penalised, and the ledger already
  records it as the cycle's only overconfidence miss. The rule
  ratifies existing practice; it does not invent it.

### B.2.3 Reward currency

Continuation priority — the **same currency** the gate personalities
already earn: an on-target predictor earns a bonus slot and priority
reuse (its routing/pattern calls are first choice for similar work);
systematic miscalibration is repriced at cycle close by the existing
rule (mean signed error beyond ±0.10 shifts offsets). No new token,
no parallel economy.

### B.2.4 Reward metrics beyond FLAT / DAMPENING / PEAKING

The signal classes grade *problems*; they are too coarse to reward
*nodes*. Two candidate governance metrics, each with its Goodhart
analysis, both subordinate to the meta-metric spec's existing
anti-Goodhart ordering (§2 detector precision vetoes §3 yield; §1
calibration vetoes prior-driven queue decisions — both vetoes extend
to everything below):

**(a) Evaluator/method reusability** — already meta-metric §4
(baseline 0.56, EC1 0.66, QS compounding: the EC1 sieve alone served
SIEVE at 1e7 scale).
*Goodhart failure mode:* reuse counts foreign use, not useful use —
a node rewarded on raw reuse would push one mediocre evaluator
everywhere and inflate the count. *Guards:* a reuse event counts
toward reward only if the reusing run produced a scored event with
**q ≥ 0.25** (it did real work) **and** detector precision (§2) did
not degrade in that cycle (the §2 veto). *Verdict:* **adopt as a
secondary reward metric** — it is already measured, the guards are
cheap, and it prices the programme's cheapest capacity.

**(b) Cluster-coherence** — the degree to which a routed result
increases its family's pattern consistency (the family's posterior
on its assumption predicates, §B.1).
*Goodhart failure mode:* severe if naively defined — coherence is
maximised by routing everything to the family default and never
testing an exception; it pays for conformity and taxes exploration.
It would have *penalised* the sweep's two correct DESK→ENUM
reassignments (entries 360, 398), which reduced DESK coherence and
were right. *Guards:* (1) coherence counts **predicted outcomes
only** — a predicted exception that occurs *raises* coherence, an
unpredicted one lowers it; conformity without prediction earns
nothing. (2) EBBI's random-injection safeguard is extended to
routing: a fixed ε of routings are deliberately off-pattern, and
their outcomes never count against the router. *Verdict:* **adopt
only as a secondary tie-break metric** under both guards; it never
overrides detector precision or calibration, and it is reported,
not targeted (the spec's standing rule: no metric is a target in
itself).

## B.3 Gate output types

What the programme's gates currently emit, per scored run:

- a **q grade** on the 5-point ordinal scale {0, 0.25, 0.5, 0.8, 1.0};
- a **signal class** (FLAT / DAMPENING / PEAKING FLAG / PEAKING
  CONFIRMED / ORTHOGONAL / NO-SIGNAL-YET);
- a **verdict** (CONTINUE / PARK / KILL / DESK / PRIOR);
- a **posture declaration** (the risk/reward layer's pre-registered
  estimate and band).

Assessment of alternatives:

- **Binary (pass/fail) is rejected by the programme's own history:**
  Weeks 1–4 showed even a coarse scale degenerates — 26/26 events at
  q = 0.5 made Brier skill *undefined*; the enacted 0.25 grade exists
  precisely because the rubric needed *more* discrimination, not
  less. A binary gate cannot be calibrated, and uncalibratable gates
  cannot earn continuation under §B.2.
- **More truth grades are also rejected, for now:** calibration is
  per-grade statistics. QS volumes (141 / 154 / 54 across the three
  used grades) are the first batch where Brier skill is identifiable
  at all; a 9-point scale would leave most grades with < 10 samples
  per cycle and per-grade calibration meaningless. Five points is
  what the evidence volume can afford.
- **Multi-way outputs belong in routing, not in truth.** The operator's
  multi-state (qutrit-style) intuition is sound about *direction*:
  a gate's consequence is not yes/no but a choice among methods,
  gates, and families. That multi-directionality is already partly
  present — the signal classes are a 6-state output, and each state
  triggers a qualitatively different action (freeze, micro-probe,
  continue, re-aim). The design completes it on the routing side:
  **the gate keeps its scalar q (the calibratable truth value) and
  additionally emits a routing distribution** over methods/gates,
  scored by log-loss when the routed outcome lands (§B.2). Where
  multi-state genuinely helps: action selection (signal classes,
  routing). Where it only multiplies burden: the truth value.

**Recommendation: graded q (unchanged) + signal class (unchanged) +
routing distribution (new, scored). No new truth grades.**

## B.4 The top layer: very few hard parameters

The operator wants the top of the system to carry almost no hard
parameters, with everything below closed-loop and self-propagating.
Proposed hard set — **six**, each already in force except #5/#6,
which are new with this design:

1. **Weekly budget cap** — 10–20% of the weekly allotment,
   piecemeal, breadth-first (standing rule 4).
2. **$0 external spend.**
3. **Hard stops** — no G3, no Lean beyond lookups, no M6, no Left
   to Solve interaction, K3 fidelity review is the operator's alone.
4. **Freeze rule** — a PEAKING CONFIRMED overrides everything.
5. **Spot-check confidence floor** — family assumptions are held at
   ≥ 95% confidence against their p* (SPRT α = 0.05 is a ceiling on
   error, not a tunable; ρ may decay but the *confidence target*
   may not).
6. **Assumption-promotion threshold** — n = 10 at 100% consistency.
   (The operator's number; changing it is a operator decision, which is
   what makes it a top-layer parameter rather than a learned one.)

**Everything else is learned or calibrated**, and the design names
where: spot-check rates ρ (derived from posterior + asymmetry,
§B.1), posture offsets (repriced per cycle, risk-reward layer §3),
EBBI γ and allocation (NB-1's a/b is measuring exactly this),
routing distributions (§B.2), dwell thresholds (below), slice
fertility λ and pool priors (risk-reward layer §2 machinery).

**Cost guardrails** are the cap (#1) plus the ledger: every batch is
cost-rowed, and governance bookkeeping is itself a cost row
(Part C), so the layer cannot hide its own overhead.

**Dwell time — when the system stays vs moves.** A path/entry is
dwelled on while its posterior is *moving*; it is moved off when any
of: (a) the **EBBI prune** fires (Beta-quantile non-overlap at
γ = 2.5%, with the random-injection safeguard); (b) **stagnation** —
two consecutive gates with |Δ decision score| < δ (δ = 0.02 initial,
calibrated thereafter) *and* posterior std below the family median,
i.e. further gates are buying neither movement nor information; or
(c) **tries exhausted** (3 per cycle, standing rule). High posterior
std alone justifies staying: uncertainty is information value, and
the prune — not impatience — is what ends a dwell. The wildcard
trigger remains the anti-stagnation escape in the other direction.

**Cluster membership is a scored decision.** Membership is a
prediction like any other (§B.2): it is scored when an entry's
behaviour confirms or contradicts it. **Reassignment rule:** an
entry whose first scored run required a different family's
evaluator, or whose outcome violates its family's assumption in a
way attributable to misclassification rather than to the family, is
re-clustered at cycle close with the reason logged. Precedent
already in the record: entries 360 and 398, flagged DESK→ENUM by
the sweep. A correct reassignment is a *success* for the classifying
node under the declared-information-set rule, not an error.

## B.5 The non-limiting principle

Every mechanism above is required to state how it avoids limiting
discovery; the pattern is uniform: **nothing is trusted absolutely,
nothing is deleted, every shortcut is sampled against reality.**

- Assumptions are spot-checked forever (ρ floor 0.03), revocable by
  SPRT at any time, and scoped to evaluator behaviour — they never
  assert anything about the mathematics, so a true outlier is a
  *violation to be caught*, not an impossibility to be filtered.
  EBBI's random-injection safeguard applies at every layer,
  including routing (§B.2.4b).
- Predictor rewards pay for *calibration*, not for agreement with
  the parent layer: a node that correctly predicts an exception
  out-earns a node that correctly predicts conformity (§B.2.4b,
  guard 1).
- **Retired entries keep their reasons and can resurrect.** The QS
  report already records the principle — "KILL = the description,
  not the problem, failed" (the 33 kills are entries whose *stated
  sweep* was not executable as described). The **resurrection
  rule** (label-independent — it works identically whether the operator
  keeps the KILL label or renames it, which remains the operator's open
  decision): a retired entry returns to **PARK** (not CONTINUE) when
  (i) a sibling — same family, same evaluator, or co-tagged —
  lands a CONTINUE-with-artefact or any non-FLAT reading, **and**
  (ii) its retirement reason is re-examined against that result;
  where the reason was a non-executable description, resurrection
  additionally requires a corrected sweep description (the
  entry-328 lesson). A resurrected entry re-enters at G0 with its
  prior reset to the family prior, flagged RESURRECTED in the
  ledger, and gets exactly one fresh gate before it can be retired
  again.

---

# Part C — Cost and integration

## C.1 What the governance layer itself costs

Bookkeeping follows the gate-ledger pattern (append-only files +
a replay script in the `harness/` style), so the running cost is a
compilation-step addition, not a new process:

| Item | Cost |
|---|---|
| Setup (if approved): Clarabel harness + controls for SDP; assumption register + SPRT/replay extension; predictor columns in the gate ledger | ~1 S batch, one-off |
| Per cycle: predictor declarations | ≈ 0 marginal — the posture mechanism already pre-registers a declaration per gate; this adds fields to an existing habit |
| Per cycle: spot-checks | **Inside** the sweep budget, not on top: they *replace* full checks (0.40 units/entry vs 1.0, §B.1.4) |
| Per cycle: register/SPRT/repricing computation at compilation | ~0.1–0.3 S-equivalents (≈ 1–3% of a QS-scale cycle's 29 S rows) |
| Savings: repeat passes over big families | ~60% of re-check cost early, ~71% mature (§B.1.4); control-set inheritance on top |

**Net arithmetic:** the layer is net-negative (saves more than it
costs) in any cycle that re-passes ≥ ~10 big-family entries under
live assumptions. The first cycle after approval is ≈ break-even
(setup + register earning its patterns). If the programme stopped
re-passing families entirely, governance would be ~1–3% overhead
buying calibration quality only — stated so the operator can weigh it.

## C.2 What changes in the loop if approved

1. The SDP family gets one solver batch (harness + controls first,
   per standing rule), then its 13 small entries are re-run at
   solver grade instead of shadow grade; the 3 bootstrap entries
   stay shadow-scoped (D5).
2. Batch declarations gain predictor fields (pattern/routing
   predictions + information-set log) alongside the existing posture
   declaration.
3. Cycle compilation gains three recap sections: assumption
   register status (promotions, SPRT states, revocations), predictor
   standings (alongside gate-personality standings), and the two
   secondary reward metrics under their vetoes.
4. Repeat passes over assumed families run in assumption mode
   (reduced checks + spot-checks) instead of full re-checks.

## C.3 What stays identical

Hard stops (no G3, no Lean beyond lookups, no M6, no Left to Solve,
K3 fidelity = user) · the weekly cap and $0 spend · the q-rubric and
thresholds · the gate ladder · the NB-1…NB-5 queue and its order ·
the wildcard trigger · the freeze rule · the artefact full-run rule
(every number from a full run of a committed script) · beliefs
generated from logs, never hand-edited.

## C.4 Decisions for the operator (approve / edit / skip, item by item)

**Ruling (2026-12-09): D1–D18 approved as written; D19–D20
(amendments, appended at the end of this section) approved with
them. Enacted in `docs/governance-v2-enacted.md`.**

**Solver (Part A)**
- **D1.** Install Clarabel (pip wheel, Apache-2.0) as the SDP solver
  of record, called directly, no CVXPY.
- **D2.** Also install SCS (MIT) as the independent second solver
  for disagreement-detector cross-checks on SDP outcomes.
- **D3.** Do not install CVXPY (revisit if the SDP family grows
  past ~50 entries or a generator is built).
- **D4.** NEOS: rejected as a loop dependency; permitted only as a
  manual, per-use, operator-approved cross-check on a single entry.
- **D5.** Bootstrap-shaped entries (PH-01, PH-02, EX-07) remain
  shadow-scoped at G0 even with a solver installed; full-scale
  SDPB-class work is a separate future decision.

**Governance (Part B)**
- **D6.** Family assumptions: promote at n = 10 scored entries,
  100% consistency, named checkable predicate required; register
  is append-only state.
- **D7.** Policing machinery: Beta posterior on violation rate +
  rule-of-three certification targets + SPRT (p₀ = 0.02, p₁ = 0.15,
  α = 0.05, β = 0.10); ALG exception — one violation of a
  deterministic predicate revokes immediately.
- **D8.** Spot-check rates derived per family (table §B.1.3),
  decaying 0.20–0.25 → floor 0.03 as the posterior matures; SDP
  and families < ~30 members get no assumptions.
- **D9.** Predictor–actor pairs on all scored work: pre-registered
  pattern/routing predictions, scored by proper scoring rules
  against the declared information set (entry-328 / FIN-05 rule).
- **D10.** Predictor rewards paid in the existing gate-ledger
  currency (bonus slot + priority reuse), repriced at cycle close
  by the existing ±0.10 rule.
- **D11.** Reusability adopted as a secondary reward metric, with
  the q ≥ 0.25 floor and the §2 detector-precision veto.
- **D12.** Cluster-coherence adopted as a secondary tie-break
  metric only, predicted-outcomes-only counting, ε off-pattern
  routing safeguard, never overriding precision or calibration.
- **D13.** Gate outputs: 5-point q and signal classes unchanged;
  add a scored routing distribution over methods; no new truth
  grades.
- **D14.** The six hard top-layer parameters of §B.4 are the
  complete hard set; everything else is learned/calibrated.
- **D15.** Dwell/move rule: stay while the posterior moves or is
  uncertain; move on EBBI prune, stagnation (2 gates, |Δ| < δ =
  0.02, low std), or tries exhausted.
- **D16.** Cluster membership is a scored prediction; reassignment
  at cycle close with logged reason (360/398 precedent), scored as
  classifier success when correct.
- **D17.** Resurrection rule for retired entries (§B.5):
  sibling-success trigger + reason re-examination (+ corrected
  description where the description was the failure); re-entry at
  PARK via one fresh G0 gate. Label-independent.
- **D18.** Governance bookkeeping (assumption register, predictor
  standings, SPRT status) added to cycle compilation and the
  Monday recap, itself carried as a cost row.

**Amendments (operator-approved 2026-12-09, with D1–D18)**

- **D19. Prune-value reward.** An evidenced KILL verdict — RETIRED
  under the label adopted at enactment (see
  `docs/governance-v2-enacted.md` §5) — earns governance reward
  equal to the **expected compute it saves** by pruning the branch
  early, estimated from the entry's family cost profile (the
  downstream gates and re-checks the branch would otherwise have
  consumed, at the family's realised per-gate cost). Kills are
  **first-class discoveries**, scored under the same proper-scoring
  / calibration rules as every other prediction (D9/D10): a kill
  declared early, on evidence, at a declared confidence that the
  outcome confirms earns in the same currency as an on-target
  CONTINUE prediction. The point is incentive design: a reward
  economy that pays only for positive results manufactures positive
  results — the programme's version of p-hacking. Paying for
  evidenced pruning prices "this leads nowhere, and here is the
  proof" as output, and counterweights the pull to keep marginal
  branches alive or inflate CONTINUEs. A kill later resurrected
  under D17 is not clawed back if it was evidenced at declaration
  time (information-set fairness, §B.2.2) — the prune saved real
  compute while it stood.
- **D20. Node × family bias profiles (SMALL version only).**
  Maintain a **prediction matrix**: rows = gate postures / predictor
  nodes, columns = evaluator families, entries = declared estimate
  vs realised q, aggregated at cycle close into **per-node-per-family
  bias directions** (systematic over/under-confidence by family) and
  **prediction-drift tracking** (how a node's declared estimates move
  as evidence accumulates within and across cycles). This is
  bookkeeping and basic statistics over ledger data the programme
  already produces — a calibration table, not a model.
  **Explicit boundary:** no embedding-based, geometric, or
  learned-structure hunting over this matrix (no shape-matching,
  no SVD/latent-factor mining of node behaviour) until the scored-
  event count reaches the **high hundreds**. Reason, recorded so a
  future reader does not have to re-derive it: at current volumes
  (~70 scored events per cycle) the matrix is small and sparse, and
  structure-finding machinery on it would manufacture patterns
  whether or not any exist — overfitting theatre, and itself the
  p-hacking failure mode D19 exists to counter. The boundary is a
  sample-size rule, not a permanent prohibition: revisit when the data
  can afford it.

*End of design. Enacted 2026-12-09 — see
`docs/governance-v2-enacted.md` for the operating rules.*
