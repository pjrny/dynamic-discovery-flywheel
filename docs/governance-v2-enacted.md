# Governance Layer v2 — ENACTED operating rules

**Enacted 2026-12-09** under the operator's approval of the full
Governance V2 design (D1–D18) plus amendments D19–D20. Design
rationale: `docs/governance-solver-design.md` (the "design doc"
below). This file is the operating layer: the rules the loop and
its batches actually run under. Where this file and the design doc
disagree on a number, this file governs; where this file is silent,
the design doc's reasoning is the reference.

Everything in the standing rules is unchanged unless a section here
says otherwise: hard stops (no G3, no Lean beyond lookups, no M6,
no Left to Solve interaction, K3 fidelity review is the operator's
alone), the weekly cap (10–20% of the weekly allotment), $0 external
spend, the q-rubric and thresholds, the gate ladder, the NB-1…NB-5
queue and its order, the wildcard trigger, the PEAKING CONFIRMED
freeze rule, beliefs generated from logs and never hand-edited.

---

## 1. Family-pattern universal assumptions

1.1 **What.** A family assumption is a named, mechanically checkable
predicate over an evaluator family's scored outcomes (design doc
§B.1.1) — a statement about this programme's evaluator behaviour on
that family, never about the underlying mathematics.

1.2 **Promotion.** When a family's first **n = 10** scored entries
(in published queue order) satisfy the predicate with **100%
consistency**, the predicate is promoted to a family assumption and
recorded in the assumption register (append-only state, gate-ledger
pattern). Downstream work in that family may rely on it: a
predicted-conforming entry receives the reduced check
(witness/shadow leg, ≈ 0.25 of a full G0) instead of the full check.
Batches inherit assumptions from the register; they do not
re-derive them.

1.3 **Policing — SPRT + posterior.** Each live assumption carries a
Beta(1,1)-prior posterior on its violation rate θ and an SPRT
running against H₀: θ ≤ **p₀ = 0.02** vs H₁: θ ≥ **p₁ = 0.15**,
**α = 0.05, β = 0.10** (log-likelihood increments: clean −0.142,
violation +2.01; confirm at LLR ≤ −2.25, revoke at LLR ≥ +2.89).

- **Revocation: two violations revoke** an assumption, from any
  realistic SPRT position. **Deterministic-predicate exception**
  (ALG-class families, whose checks are exact): **one violation
  revokes immediately** and triggers an evaluator audit — an exact
  check failing is a falsification (a bug), not a sample from θ.
- **Certification target:** ~**60 cumulative clean checks** exclude
  θ ≥ 5% at 95% confidence (rule of three). A fresh assumption is
  weak evidence (promotion at 10/10 gives a 95% upper bound on θ of
  ≈ 0.24) and is reported as such until spot-checks accumulate.
- **Spot-check rate ρ** is derived per family (design doc §B.1.3):
  ≈ 0.20–0.25 while cumulative clean checks < 60, decaying to a
  **floor of 0.03** once the 95%/5% exclusion is reached. SIM-class
  statistical predicates use p₁ = 0.20. Worked per-family rates are
  in design doc §B.1.3 and are part of this rule.
- **Small families get no assumptions:** families with fewer than
  ~30 members (SDP 16; GRAPHON, DP, QEC, TDA, OTHER as constituted)
  cannot accumulate even one SPRT decision inside the family —
  per-entry checks stay, permanently, until the family grows.
  DESK is excluded by construction (no evaluator → no checkable
  predicate).
- **Assumptions are never absolute.** ρ never reaches zero; any
  assumption is revocable at any time; a true outlier is a violation
  to be caught and scored, not an impossibility to be filtered.
  EBBI's random-injection safeguard applies at this layer too.

## 2. Predictor–actor scoring

2.1 **Pairing.** Scored work is issued in pairs (design doc §B.2).
The predictor node pre-registers, before execution, a pattern
prediction ("entry X conforms to family assumption A", with a
declared probability) or a routing prediction (a probability
distribution over methods/gates M1–M5, M7 and the gate ladder).
The actor (evaluator, solver, batch) executes unchanged; the
outcome scores the prediction.

2.2 **Scoring.** Proper scoring rules — Brier for probabilities,
log-loss for routing distributions — reported beside path-prior
calibration (meta-metric §1 machinery; commensurate by construction).

2.3 **Information-set fairness.** A prediction is scored **only
against its declared information set** — the inputs logged at
declaration time (entry record, family statistics, register state).
A node is **not** penalised for a failure caused by a falsified
premise not detectable from its inputs (precedent: entry 328, whose
pool text was not the Redmond–Sun conjecture — the correction lands
on the pool text, not the predictor). A node **is** accountable for
what its inputs contained and for its own artefacts (precedent:
FIN-05, EC1 — the run's own artefact failed to reproduce; penalised,
already in the ledger). This rule ratifies existing practice.

## 3. Reward currency and metrics

3.1 **Currency.** Continuation priority — the existing gate-ledger
currency. An on-target predictor earns a bonus slot and priority
reuse; systematic miscalibration is repriced at cycle close by the
existing rule (mean signed error beyond ±0.10 shifts offsets). No
new token, no parallel economy.

3.2 **Secondary metric — reusability** (meta-metric §4). Adopted as
a secondary reward metric under two guards: a reuse event counts
only if the reusing run produced a scored event with **q ≥ 0.25**,
**and** detector precision (meta-metric §2) did not degrade that
cycle. The §2 precision veto and the §1 calibration veto (the
meta-metric spec's anti-Goodhart ordering) extend over every metric
in this section.

3.3 **Tie-break only — cluster-coherence.** Adopted **only** as a
secondary tie-break, under both guards: (1) coherence counts
**predicted outcomes only** — a predicted exception that occurs
raises coherence, an unpredicted one lowers it, conformity without
prediction earns nothing; (2) a fixed ε of routings are deliberately
off-pattern (EBBI random-injection extended to routing) and their
outcomes never count against the router. Coherence never overrides
detector precision or calibration, and is reported, never targeted.

3.4 **Prune-value (D19).** An evidenced RETIRED verdict (see §5)
earns governance reward equal to the **expected compute it saves**
by pruning the branch early, estimated from the entry's family cost
profile (the downstream gates and re-checks the branch would
otherwise have consumed, at the family's realised per-gate cost).
Kills are **first-class discoveries**, scored under the same
proper-scoring/calibration rules as all other predictions (§2): an
early, evidenced, correctly-confident kill declaration earns in the
same currency as an on-target CONTINUE prediction. Rationale, in
force as a rule of interpretation: a reward economy that pays only
for positive results manufactures positive results; evidenced
pruning is output. A verdict later resurrected under §5.3 is **not
clawed back** if it was evidenced at declaration time (§2.3) — the
prune saved real compute while it stood.

3.5 **Bias profiles (D20 — small version only).** Cycle compilation
maintains the **prediction matrix** (rows = gate postures /
predictor nodes, columns = evaluator families, entries = declared
estimate vs realised q) and derives from it per-node-per-family
**bias directions** and **prediction-drift** tracking. This is
bookkeeping over ledger data, reported beside the gate-personality
standings. **Boundary: no embedding, geometric, or learned-structure
analysis of this matrix until the scored-event count reaches the
high hundreds** — at current volumes (~70/cycle) such machinery
manufactures patterns (overfitting), which is the failure mode
§3.4 exists to counter. The boundary is a sample-size rule, to be
revisited when the data can afford it.

## 4. Top layer, dwell, and cluster membership

4.1 **The six hard parameters — the complete hard set.** Everything
else in the system is learned or calibrated (design doc §B.4 names
where each learned quantity lives).

1. Weekly budget cap — 10–20% of the weekly allotment, piecemeal,
   breadth-first.
2. $0 external spend.
3. Hard stops — no G3, no Lean beyond lookups, no M6, no Left to
   Solve interaction, K3 fidelity review is the operator's alone.
4. Freeze rule — a PEAKING CONFIRMED overrides everything.
5. Spot-check confidence floor — family assumptions held at ≥ 95%
   confidence against their p* (SPRT α = 0.05 is an error ceiling,
   not a tunable; ρ may decay, the confidence target may not).
6. Assumption-promotion threshold — n = 10 at 100% consistency.

4.2 **Dwell / move rule.** A path or entry is dwelled on while its
posterior is *moving*. Move off when any of: (a) the **EBBI prune**
fires (Beta-quantile non-overlap at γ = 2.5%, random-injection
safeguard in force); (b) **stagnation** — two consecutive gates with
|Δ decision score| < δ (δ = 0.02 initial, calibrated thereafter)
*and* posterior std below the family median (further gates buy
neither movement nor information); or (c) **tries exhausted**
(3 per cycle, standing rule). High posterior std alone justifies
staying — uncertainty is information value. The wildcard trigger
remains the anti-stagnation escape in the other direction.

4.3 **Cluster membership is a scored, revisable decision.**
Membership is a prediction under §2 and is scored when an entry's
behaviour confirms or contradicts it. **Reassignment rule:** an
entry whose first scored run required a different family's
evaluator, or whose outcome violates its family's assumption in a
way attributable to misclassification rather than to the family, is
re-clustered at cycle close with the reason logged (precedent:
entries 360, 398, DESK→ENUM, Quick Sweep). A correct reassignment
is a *success* for the classifying node under §2.3, not an error.

## 5. Verdict label: RETIRED (replaces KILL)

5.1 **Label change.** From enactment (2026-12-09) onward, **new
verdicts use RETIRED instead of KILL**. The operator found KILL too
final: a retired entry is not deleted, not forgotten, and not
closed forever — its reason is always recorded, and §5.3 can
reopen it. The standing gloss is unchanged: RETIRED means *the
description, not the problem, failed* — the entry's stated sweep
was not executable as described.

5.2 **Historical ledgers are append-only and are NOT rewritten.**
Past KILL entries (the Quick Sweep's 33, and any earlier) stand as
written. **Historical KILL = RETIRED under the new label** — read
every pre-2026-12-09 KILL in the ledgers and reports as a RETIRED
verdict with its recorded reason, subject to the same resurrection
rule.

5.3 **Resurrection rule (D17).** A retired entry returns to **PARK**
(not CONTINUE) when (i) a sibling — same family, same evaluator, or
co-tagged — lands a CONTINUE-with-artefact or any non-FLAT reading,
**and** (ii) its retirement reason is re-examined against that
result. Where the reason was a non-executable description,
resurrection additionally requires a corrected sweep description
(the entry-328 lesson). A resurrected entry re-enters at G0 with
its prior reset to the family prior, is flagged RESURRECTED in the
ledger, and gets exactly one fresh gate before it can be retired
again.

## 6. SDP solver of record

6.1 **Install (executed 2026-12-09).** Clarabel **0.11.1**
(Apache-2.0, design decision D1) is installed in the repo-local
venv **`.venv-sdp/`** (created with `--system-site-packages`, so it
sees the system numpy 1.26.4 / scipy 1.11.4; the system Python is
PEP-668 externally managed, so the venv is the install route, not
`--break-system-packages`). `.venv-sdp/` is gitignored — it is
machine state, not source. Invoke as
`.venv-sdp/bin/python`. CVXPY is **not** installed (D3); NEOS is
**not** a loop dependency (D4 — manual, per-use, operator-approved
cross-checks only). Bootstrap-shaped entries (PH-01, PH-02, EX-07)
remain shadow-scoped at G0 even with the solver installed (D5).

6.2 **Smoke test — PASS (2026-12-09).** `harness/clarabel_smoke.py`
(two textbook SDPs with known optima, Clarabel standard form):

- T1: min t s.t. tI − diag(1,4,2) ⪰ 0 → t = 3.9999999973
  (expected 4.0, err 2.7e-09).
- T2: min t s.t. tI − [[2,1],[1,2]] ⪰ 0 → t = 2.9999999981
  (expected 3.0, err 1.9e-09); also pins the PSD-cone svec
  convention (off-diagonals × √2).

Both at interior-point tolerance, as expected of the solver class.
Re-run after any venv change: `.venv-sdp/bin/python
harness/clarabel_smoke.py` (exit 0 = pass).

6.3 **Second solver (D2).** SCS **3.3.2** (MIT) installed in the
same venv (it installed trivially alongside) and sanity-checked
(trivial LP: t = 4.0 to ~2e-8, first-order accuracy as expected).
Its role is only the independent second evaluator for d_H-style
disagreement cross-checks on SDP outcomes — never the solver of
record for a bound that must be certified tightly.

6.4 **Predictor pattern.** SDP work runs predictor-first (design
doc §A.4): the cheap node (existing shadow machinery) declares
predicted bound + tolerance band + declared information set
*before* any solver call; the solver verifies — all 16 entries in
the first solver pass (building the calibration set), spot-checked
under §1.3 discipline thereafter; prediction-vs-outcome rows enter
the gate ledger as predictor rows under §2. If the solver is ever
removed or the venv breaks, the family falls back to exact shadows
at q = 0.25 with no other change (design doc §A.3 fallback) — the
fallback is a designed state, not a failure.

## 7. Intake and loop review

(Stated in full in the internal operations log (not included in this export), which is where the loop reads its
orders; summarised here so the governance layer is complete in one
place.)

7.1 **Intake.** New conjecture batches join **at cycle boundaries
only**: cluster-assign → G0 mini-sweep → verdict → join the
rotation. The loop never restarts for intake; a batch that arrives
mid-cycle waits for the boundary.

7.2 **Loop-review trigger.** If **4 consecutive weekly cycles**
each show **zero non-FLAT readings AND zero verdict changes AND no
meta-metric improvement** (calibration, reuse, detector precision),
the loop **pauses new work** and files a loop-review report for the
operator's decision. The loop does not wind itself up or re-scope
itself; the review is the operator's call, like every escalation.

## 8. Governance bookkeeping

Cycle compilation and the Monday recap carry: the assumption
register status (promotions, SPRT states, revocations), predictor
standings (beside gate-personality standings), the bias-profile
table (§3.5), and the two secondary reward metrics under their
vetoes (§3.2–3.3) — and the governance layer's own overhead is
itself a cost row (D18). Expected economics (design doc §B.1.4,
Part C): repeat passes over assumed families cost ≈ 0.40
units/entry early, ≈ 0.29 mature, vs 1.0 naive; the layer is
net-negative in any cycle that re-passes ≥ ~10 big-family entries
under live assumptions, and ≈ break-even in its first cycle.

*End of enacted rules.*

---

## Addendum (2026-12-09) — §9. Verdict-completeness tags

Adopted under the operator's approval of recommendation #1 of the
Lean-landscape/abc forensic report
(an internal audit report, not included in this export;
Part 3). This section is the canonical definition; summaries
elsewhere (meta-metric spec, cluster map) cross-reference it and do
not restate it.

9.1 **The tag.** Every scored negative result carries a
**completeness tag** recording *what kind of nothing it is*, fixed
at scoring time by the evaluator that ran, with its certificate
recorded on the result row. Field: `completeness: bound | sieve |
sampled | n/a`.

- **(i) EXHAUSTIVE-BY-BOUND** (`bound`) — the search space is
  finite, a proven bound delimits it, and the executed cap met or
  exceeded the bound. The negative decides the stated finite claim
  completely. Solver-certified optimality (a dual bound) counts
  here. Certificate: the bound value and its source.
- **(ii) EXHAUSTIVE-BY-SIEVE** (`sieve`) — no enumeration of the
  whole space, but a set of local consistency checks *provably*
  covers it: every candidate fails some check, or the candidate
  set is cut down by an exact decision procedure (normal forms,
  exact rational/algebraic verification, dual-checker-complete
  enumeration). The negative is complete. Certificate: the
  obstruction set or decision-procedure reference.
- **(iii) SAMPLED ONLY** (`sampled`) — nothing found within cap;
  no completeness claim of either kind. The honest default: where
  a family rule or an evaluator cannot certify (i) or (ii), the
  tag is (iii).
- **DESK entries are untagged** (`n/a`) — no search was executed;
  DESK is an absence of evidence and the taxonomy says so rather
  than dressing it as (iii).

9.2 **Orthogonality.** The tag is orthogonal to the §5 verdict
labels: RETIRED is a statement-fidelity verdict (the description,
not the problem, failed) — a retired entry gets no tag, and a
tagged negative is not a retirement. The tag also sharpens FLAT:
"provably nothing there, within the stated finite claim" and "we
looked at some of it" no longer share one label.

9.3 **Wiring — prune-value (§3.4).** Prune-value is priced by
completeness grade. A (i)/(ii)-grade negative retires a branch for
good and earns the full §3.4 prune-value (expected compute saved).
A (iii)-grade negative only *rents* the retirement: it earns a
discounted prune-value, and any continuation decision resting on
it is provisional in price — the branch may be re-opened by later
evidence without that counting as a §5.3 resurrection.

9.4 **Wiring — assumption promotion (§1.2).** For any family
predicate that asserts search completeness, only (i)/(ii)-grade
outcomes count toward the n = 10 consistency run that promotes a
family assumption. (iii)-grade negatives are non-evidence for such
predicates and must not inflate the run. Predicates that do not
assert completeness are unaffected.

9.5 **Family defaults.** Per-family default tag rules (with
per-entry override at scoring time, certificate required) are
recorded in `state/completeness-tags.jsonl` and summarised in
`docs/cluster-map.md`. Defaults follow the forensic report's
assignment table: SIEVE/ENUM/OPT earn (i) where their stated
finite claim was fully covered, (iii) otherwise; ALG earns (ii)
for exact-decision negatives, (iii) where no exact gate exists;
SIM is (iii) permanently; SDP is (iii) as swept (a future (i)
requires a solver run closing with a certified dual bound); DESK
is untagged. Families the report did not assign (DP, GRAPHON,
QEC, TDA, OTHER) default to (iii) until an evaluator certifies
otherwise per entry.

---

## Addendum (2026-12-09) — §10. Margin recording

Adopted under the operator's approval of the record-only margin
recommendation of the FLAT-margin retrospective audit
(an internal audit report, not included in this export;
§5). The audit's question: the label says which side of the line a
reading fell on, and the §9 tag says how exhaustive the search
was — neither says *how close the reading came*. Where that third
fact exists, it is now recorded. Where it does not exist, nothing
is manufactured.

10.1 **Statistic-bearing evaluators record the margin.** Where a
reading derives from a continuous statistic compared against a
threshold — the ε-type families (tensor ALS relative error, SIM
ratios/deviations, SDP and OPT bound/objective values) — each
signals-ledger row records, alongside the label:

- `statistic` — the observed value, as computed by the run;
- `threshold` — the value it was compared against (the family's
  own declared trigger or rubric bound);
- `margin_orders` — the margin in orders of magnitude:
  log₁₀ distance between the statistic and the threshold.

The values are byproducts the runs already compute (the audit's
cost finding: where a margin exists it is free; recording is the
only cost). The statistic + threshold pair is always the record;
the margin is computed against the family's own threshold, never
against a programme-wide yardstick — there is no universal flag
statistic, and cross-rubric margins are not comparable (audit §1,
§2b: an ε-margin applied to a σ-rubric fabricates anomalies).

10.2 **Exact-match evaluators: margin is NOT APPLICABLE.** For
ENUM/SIEVE/ALG/DP-type evaluators — discrete pass/fail, exact
counts, exact agreement or exhaustive non-existence in range —
there is no graded distance to a threshold. The margin fields are
simply absent from those rows, and **the absence means exactness,
never missing data**: exact agreement is already the strongest
form of flat. No proxy statistic may be invented to fill the
field. For these families the §9 completeness tag carries the
evidential strength, as it already does.

10.3 **The deep-flat default is keyed to evaluator type only.**
An unmeasured FLAT from an exact evaluator may be treated as deep
flat — that is conservative and correct. A FLAT from a
statistic-bearing evaluator may **never** be assumed deep flat
because its ledger row lacks a margin: under §10.1 the margin is
mandatory there precisely because ledger absence has already
hidden a near-flag once (see §10.4). The default reads the
evaluator, not the ledger.

10.4 **Motivating case — FIN-22.** EC1's ALS run on FIN-22
(⟨2,3,3⟩, rank 15) reached relative error **2.11×10⁻³** against
the **10⁻³** exact-verification trigger — a margin of **0.32
orders**, the programme's one genuine near-flag FLAT. The number
survived only in the artefact prose and `datasets/ec-ea1.json`;
at ledger level (`state/signals.jsonl` carried no numeric fields
at all) FIN-22 was indistinguishable from the deepest
exact-agreement FLAT in the pool. §10.1 exists so that cannot
happen again. Companion caution, also from the audit: K5 ⟨3,3,3⟩
rank 24 at 1.4×10⁻³ is **not** a near-flag — rank 24 is already
achieved (Laderman rank 23), so that proximity measures
instrument quality, not closeness to a discovery; margins are
read against what the target would mean, not merely against the
trigger line.

10.5 **Explicitly NOT adopted.** Margins are record-only
measurements. This addendum does not adopt:

- **No direction layer.** The audit counted the entries with ≥2
  comparable readings of a graded statistic: **zero**. The pairs
  that exist are either a different evaluator by design (NB-2),
  an evaluator change (QS-SDP → CD-SDP1), changed parameters
  (K5 EC1 → NB-3), or deterministic-exact, where the delta is
  zero by construction. There is nothing for a slope to attach
  to.
- **No confirmation-probe rule.** The genuine near-flag
  population in programme history is one (FIN-22); it was visible
  in its artefact and received the response it warranted. A probe
  rule firing on a population of one is governance decoration.
- **No margin-based scoring.** A margin changes no score, no
  posterior, no prune-value price, no assumption count, and no
  queue priority. It is recorded so that future compilations can
  *see* closeness; any use beyond recording is a separate user
  decision. Revisit if a second genuine near-flag reading ever
  appears.
