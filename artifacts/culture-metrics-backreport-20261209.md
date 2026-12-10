# Culture metrics — BACK-REPORT (2026-12-09)

Baseline computation of the §6 culture metrics (`docs/meta-metric-spec.md`
§6, approved 2026-12-09) over the programme's full recorded history, so
the first Monday recap (2026-12-14) starts from a series instead of a
single point. Report-only, per §6: nothing here changes any score,
posterior, priority, or threshold. Read-only inputs; no ledger or state
file was modified.

**Periodisation** (the repo's own, per the internal operations log and the artefacts):
Weeks 1–4 (2026-12-08, path-level batches B1–W4-B5) · Expanded Cycle 1
(2026-12-08, batches EA-1–EB-6 + EC-K1/EC-K5) · Quick Sweep (2026-12-09,
batches QS-*) · NB run (2026-12-09, batches NB-1–NB-5) · CD-SDP1
(2026-12-09 evening). All five periods fall inside two calendar days;
"cycle" below means these programme periods, not calendar weeks.

## 1. §6.2 Generational calibration trend

Per §1's formula over each period's prior-scored gate events
(`prior_mean` declared before the event vs realised `q`):
Brier = mean (prior − q)²; climatology = same with the period mean q
as every forecast; skill = 1 − Brier/climatology.

| period | n events | mean prior | mean realised q | Brier | climatology | skill |
|---|---|---|---|---|---|---|
| Weeks 1–4 | 26 | — (see note) | 0.500 | 0.0365 | 0.0000 | unidentifiable |
| Expanded Cycle 1 | 67 | 0.269 | 0.403 | 0.0407 | 0.0148 | −1.74 |
| Quick Sweep | 349 | 0.242 | 0.312 | 0.0364 | 0.0310 | −0.17 |
| NB run (NB-1 predictors only) | 10 | 0.21–0.29 (range) | 0.400 | 0.0340 | 0.0150 | −1.27 |
| CD-SDP1 | 6 | 0.275 | 0.458 | 0.0475 | 0.0087 | −4.47 |

Notes. Weeks 1–4 row is §1's own published computation (26 scored
events, every realised q = 0.5, so climatology is 0 and skill is
undefined — recorded as unidentifiable per §6.2, not interpolated).
The NB row is NB-1's artefact-reported predictor calibration over its
10 second looks — a different population (second-look declarations
anchored on QS posteriors), shown for completeness and excluded from
the trend reading. CD-SDP1's n = 6 makes its skill figure fragile
(climatology is small because its q's cluster); it is one batch, not
a cycle. Per-batch EC1/QS detail is in the compilation script output
underlying this report; no sub-batch with q-variance 0 is assigned a
skill.

**Per-posture calibration** (`state/gate-ledger.csv`, declared vs
realised q; bias = mean realised − mean declared, the repo's own
sign convention — positive = underconfident). The gate ledger covers
EC1 and CD-SDP1 only; Weeks 1–4 and QS postures are not in it (QS
rows in `pool/results.jsonl` are overwhelmingly one posture and are
not a posture-calibration source).

| period | posture | gates | on target | mean declared | mean realised | bias | Brier |
|---|---|---|---|---|---|---|---|
| EC1 | conservative | 19 | 19/19 | 0.184 | 0.250 | +0.066 | 0.0088 |
| EC1 | logical | 28 | 19/28 | 0.312 | 0.475 | +0.163 | 0.0410 |
| EC1 | machiavellian | 23 | 22/23 | 0.396 | 0.467 | +0.072 | 0.0199 |
| EC1 | overexcited | 0 | — | — | — | — | — |
| CD-SDP1 | logical | 6 | 4/6 | 0.250 | 0.458 | +0.208 | 0.0521 |
| all ledger | conservative | 19 | 19/19 | 0.184 | 0.250 | +0.066 | 0.0088 |
| all ledger | logical | 34 | 23/34 | 0.301 | 0.472 | +0.171 | 0.0429 |
| all ledger | machiavellian | 23 | 22/23 | 0.396 | 0.467 | +0.072 | 0.0199 |

(The EC1 rows reproduce `artifacts/signal-map-expanded-cycle1.md` §3
exactly — an independent cross-check of this compilation.)

**Direction: flat, with a stable bias.** Across the three full
periods Brier sits in a narrow band (0.0365 / 0.0407 / 0.0364) — no
period is measurably better calibrated than the first. Skill is
negative wherever it is identifiable (−1.74, −0.17), i.e. priors have
not yet beaten predicting the period's average outcome, though QS is
closest to zero. The one feature present in *every* period is
systematic under-prediction: mean prior < mean realised q throughout
(EC1 0.269 vs 0.403; QS 0.242 vs 0.312; NB-1 declarations 0.21–0.29
vs 0.40 realised; CD-SDP1 0.275 vs 0.458), and the logical posture's
underconfidence (+0.163 in EC1) recurs in CD-SDP1 (+0.208, n = 6).
Three comparable full periods is too few to call a trend in either
direction; the honest reading is **no established improvement yet,
and a persistent, quantified under-prediction bias**.

## 2. §6.3 Sharing measure (cross-family evaluator reuse)

§4's event definition (an evaluator serving a path/problem other
than its home path), endpoints' families from `pool/clusters.jsonl`.
§4-style event compilation exists in full only for Weeks 1–4; later
periods are compiled from artefact cross-references (the same source
§4 uses) and are labelled partial where endpoints are not enumerated.

| period | reuse events (compiled) | cross-family | fraction | compilation |
|---|---|---|---|---|
| Weeks 1–4 | 6 | 1 | 0.167 | full (§4 enumeration) |
| Expanded Cycle 1 | — | — | — | not event-compiled (see note) |
| Quick Sweep | 6 | 0 | 0.000 | partial (artefact cross-references) |
| NB run | 0 recorded | — | — | no foreign-service events recorded |
| CD-SDP1 | 0 recorded | — | — | single-family batch; none recorded |

Weeks 1–4 events (§4): K4 DP skeleton (DP) → R1 (DP); K4 survivors
protocol (DP) → R1 (DP); K3 engine (ENUM) → R3 (ALG) — the period's
one cross-family event; K3 engine → K3-P1 (same problem); K2 graphon
evaluator → K2-P1/detector v2 (same problem); K5 calibration set →
K5-P2 (same problem). Total across all periods with a compilation:
**1 of 12 counted events is cross-family (0.083)**.

EC1 note: the cycle's own signal map reports shared-evaluator
*service counts*, not §4 events — shared sieve served 22 scored
entries, ILP family 5, small-graph toolkit 10, ALS/tensor 4, graphon
machinery 3 (44 entry-services; the artefact's reuse ratio ≈ 0.66 of
scored entries ran on an existing or batch-shared evaluator). The
served entries' families are not enumerated per evaluator, so no
honest cross-family fraction exists for EC1: shown as —.

QS counted events (artefact cross-references): EC1's `ec_sieve`
reused for entries 313, 314 and as NT-32 cross-check (3 events,
SIEVE → SIEVE); `k3_compute` patterns → the QS-ENUM-A and QS-ENUM-B
evaluators (2, ENUM → ENUM); `ec_k5_transcription` patterns → the
QS-ALG evaluator (1, ALG → ALG). All six are same-family. Not
counted, because per-entry endpoints are not enumerated: QS-SMALL's
script reuses patterns from `k4_eval.py` (DP), `k2_detector_fix_w4.py`
(GRAPHON) and EC1 EB scripts while serving DP/GRAPHON/TDA/QEC/OTHER
entries — cross-family pattern flow exists there but cannot be
honestly event-counted from the artefacts. NB note: NB-1's second
looks and NB-2's arbitration used each entry's own existing
evaluator (home service, not a §4 event); NB-3 used K3's own engine
on K3. CD-SDP1's Clarabel builder was built for and served only the
SDP batch.

## 3. §6.1 Honest-retirement rate (counts only)

Verdict events from `pool/qs-results/*-verdicts.jsonl` (Quick Sweep)
and the verdict records of the other periods. Pre-V2 verdicts use the
label KILL; per governance D17 the historical KILL entries stand as
the retirement-class verdicts of their period (ledgers untouched).

| period | RETIRED/KILL verdicts | all verdicts | share |
|---|---|---|---|
| Weeks 1–4 | 0 | 0 (no verdicts issued) | — |
| Expanded Cycle 1 | 0 | 0 (q grades only, no verdicts) | — |
| Quick Sweep | 33 | 600 | 0.055 |
| — of which non-DESK files | 33 | 423 | 0.078 |
| NB run | 0 | 0 (NB-1 artefact: "No RETIRED verdicts issued") | — |
| CD-SDP1 | 0 | 0 (all readings FLAT, no verdict change) | — |

Quick Sweep per-file KILL counts: ENUM-B 15, OPT 9, ALG 6, ENUM-A 2,
SIEVE 1; SDP/SIM/SMALL/DESK 0. All 33 are from the single sweep
period — retirement so far is a one-period phenomenon, concentrated
in ENUM-B and OPT (24 of 33).

**Prune-value TOTAL: NOT INSTRUMENTED for every historical period**
(per §6.1: no ledger records a prune-value amount per verdict; the
total is never back-estimated).

## 4. §6.4 Ostracism fairness

Factual position only. No assumption register exists in `state/`
(NB-1's artefact records the same check on 2026-12-09: `state/`
holds beliefs, cost-ledger, gate-ledger, signals only). On record to
date: assumption promotions 0, assumption revocations 0,
reinstatements 0, RETIRED verdicts reopened under the D17
resurrection rule 0. There is no rate to report — the recap line
until the first promotion is "no register yet", exactly as §6.4
prescribes.

## 5. §6.5 Burn-down comparison

The labelled population is empty: no batch has yet run under the
Friday burn-down rule (the 2026-12-09 budget directive), and §6.5
forbids retrospective labelling. First eligible batches are expected
Friday 2026-12-11. No table.

## What the baseline says

1. Calibration is not yet improving in any established sense: Brier
   is flat across the three full periods (0.036–0.041) and skill is
   ≤ 0 wherever identifiable — but the failure mode is consistent
   and quantified (systematic under-prediction of realised q in
   every period), which is a more useful baseline than noise.
2. The logical posture is the calibration problem in miniature:
   worst Brier of the three used postures (0.0410–0.0429), the
   largest underconfidence bias (+0.163 EC1, +0.208 in CD-SDP1's
   small sample), while conservative is 19/19 on-target with the
   lowest Brier (0.0088) and machiavellian sits between.
3. Sharing is real but stays home: reuse is heavy inside families
   (EC1 ≈ 0.66 of scored entries on shared evaluators; the QS
   batches each ran one shared evaluator), yet only 1 of the 12
   honestly countable reuse events crosses a family boundary
   (K3's ENUM engine serving R3/ALG in Weeks 1–4).
4. Retirement is concentrated, not yet a culture: all 33
   retirement-class verdicts sit in the one Quick Sweep period
   (5.5% of its verdicts; 7.8% excluding DESK triage), two-thirds
   of them in ENUM-B and OPT; no other period has issued one.
5. Two of the five §6 items have no history to trend — ostracism
   fairness (no register, no events) and burn-down (no labelled
   batches) — so the culture series genuinely starts at the
   2026-12-14 recap for those two, and at this baseline for the
   other three.

## Methods note

- §6.2 pool/path events: `pool/results.jsonl` rows (fields
  `prior_mean`, `q`, `batch`) grouped EC1 = batches EA-*/EB-*,
  QS = QS-*, CD-SDP1 = CD-SDP1; Weeks 1–4 from
  `problems/*/paths/*/results.jsonl` (26 scored rows, all q = 0.5)
  with the Brier figure taken from `docs/meta-metric-spec.md` §1's
  published computation over the same rows. NB-1 figures quoted
  from `artifacts/nb1-ebbi-ab.md` (its in-script predictor scoring).
  Brier/climatology/skill per §1's formula, computed by script.
- §6.2 postures: `state/gate-ledger.csv` (`posture`, `declared_q`,
  `realised_q`, `on_target`), grouped by batch prefix; bias sign
  flipped to the repo convention (realised − declared) and
  cross-checked against `artifacts/signal-map-expanded-cycle1.md` §3.
- §6.3: §4's event list in `docs/meta-metric-spec.md` §4 (Weeks
  1–4); artefact cross-reference statements in
  `artifacts/quick-sweep-*.md` (QS) and the EC1/QS/NB/CD artefacts
  named in the text; endpoint families joined from
  `pool/clusters.jsonl` (`id` → `family`: K3 ENUM, R3 ALG, K4 DP,
  R1 DP, K2 GRAPHON, K5 ALG; entries 313/314/NT-32 SIEVE).
- §6.1: counts by `verdict` field over all nine
  `pool/qs-results/*-verdicts.jsonl` files (600 rows); other
  periods' verdict absence verified against `pool/results.jsonl`
  readings and the NB/CD artefacts' own statements.
- §6.4: directory listing of `state/` plus the NB-1 artefact's
  register check; §6.5: absence of any "burn-down" marker in
  operations-log batch entries and `state/cost-ledger.csv` to date.
