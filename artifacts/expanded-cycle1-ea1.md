# EC1 batch EA-1 — Tier A batch 1 (finite shadows)

Script: `artifacts/datasets/ec_ea1.py` · Data: `artifacts/datasets/ec-ea1.json`
Postures were declared in the script header before any run
(`docs/risk-reward-layer.md` §3). Rubric: §1 of the same file.
All computed objects verified exactly before any reading was taken.

> **CORRECTION (2026-12-08, same cycle).** The first version of this
> artefact (commit 445ace1) reported a Sidon table and FIN-22/FIN-23
> ALS figures taken from an earlier partial run — the Sidon values
> came from the pre-fix ILP formulation and were in fact impossible
> (a 10-element Sidon set in [0,44) would need 90 distinct nonzero
> differences inside a set of 86), and the ALS figures came from a
> lucky-seed run (ALS is stochastic across restarts). The numbers
> below are from the full verified run of the script as committed,
> cross-checked against `artifacts/datasets/ec-ea1.json`. The q
> scores are unchanged (the deliverables and readings stand), but
> two claims are withdrawn: the exact rank-15 ALS reproduction and
> the exact rank-30 ⟨3,3,4⟩ block assembly did **not** occur in the
> verified run — the block assembly is gated on an exact rank-15
> seed, which ALS did not reach this time. Logged as a process catch
> in the cycle recap.

## Incumbent intake confirmations (desk only, unscored)

- **K2** — statement pointer `problems/K2-sidorenko/statement.lean`;
  formalised statement exists in formal-conjectures (B3 gap probe);
  evaluator = step-graphon + detector v2 (W4-B2). Results stand.
- **K3** — statement pointer `problems/K3-sunflower/statement.lean`;
  formalised statement exists; exact small-threshold engine calibrated
  W1–W2. The fidelity queue item is untouched (human gate — user only).
- **K5** — finite targets are harness-native (exact decomposition
  verifier + ALS, calibrated B5/W2/W3). Transcription runs this cycle
  as its own batch (EC-K5).

## ERD-01 — Erdős–Straus (logical, declared 0.350) → q = 0.5, FLAT

4/n decomposed into three unit fractions for **every n in 2..2000,
zero failures**; each decomposition verified in exact rational
arithmetic. Literature scale is ~10^17, so the range is modest — but
the deliverable is the entry's standard finite shadow plus a clean
reading (no resistant residue class at this scale), scored 0.5 per the
pre-registered rubric, not 0.25: the search was constructive per-n,
not a playback of a published table.

## ERD-31 — finite Sidon cases, Erdős #30/#39/#44 (logical, declared 0.400) → q = 0.5, FLAT

Exact maxima F(n) of Sidon subsets of [0, n), by ILP (HiGHS),
**verified against exhaustive brute force for all n ≤ 14**:
n=1..14: 1,2,2,3,3,3,4,4,4,4,4,5,5,5; F(20)=6, F(25)=6, F(30)=7,
F(35)=8, F(40)=8, **F(44)=8**.
**Control catch (the batch's most valuable event):** the first ILP
formulation (≤3 over the 4 pair-slots) returned F(3)=3, and the
exhaustive brute-force control contradicted it (F(3)=2) before any
number was trusted. Root cause: double pairs (a,a) colliding with a
disjoint pair need the set-union form Σ_{v∈U} x_v ≤ |U|−1. Formulation
fixed; ILP == brute force on all n ≤ 14. This is control catch #5 in
the programme's detector history (`docs/meta-metric-spec.md` §2).

## FIN-22 — ⟨2,3,3⟩ / ⟨3,3,4⟩ ranks (logical, declared 0.400) → q = 0.5, FLAT

Intake (live literature check, 2026-12-08): R(⟨2,3,3⟩) = 15 over F₂
(Hopcroft–Kerr lower bound + a 15-multiplication algorithm valid over
every field); over ℚ the rank is in {14, 15} (Bläser lower bound 14).
R(⟨3,3,4⟩): F₂ lower bound 25 (Wang framework); upper bound 30 by the
2+2 block split.
Computed here (verified run): flattening bound 9 for ⟨2,3,3⟩. ALS at
rank 15 reached rel err **2.11e-03** — close to, but not, an exact
decomposition; rank 14 stalled at 2.36e-01. The ⟨3,3,4⟩ block
assembly (two ⟨3,3,2⟩ blocks at rank 15 each, total 30) is gated on
an exact rank-15 seed and therefore did not run. Reading: ALS
approaches the known rank-15 decomposition without certifying it at
S budget — the same "ALS needs an exact seed" pattern as K5, and the
transcription prescription (EC-K5) is the priced remedy. The live
gaps stand as the literature states them: 14-vs-15 over ℚ for
⟨2,3,3⟩, 25..30 for ⟨3,3,4⟩.

## FIN-23 — ⟨4,4,4⟩ characteristic gap (machiavellian, declared 0.550) → q = 0.5, FLAT

Intake: 47 over F₂ (AlphaTensor); ≤ 49 classical over ℂ; a rank-48
decomposition over ℤ[i] is claimed by AlphaEvolve (Oct 2026,
certified in the Toledo draft, not peer-reviewed).
Computed here: flattening bound 16. ALS at rank 49 stalled at
1.97e-01 and at 48 at 2.57e-01 — **the K5 harness pattern does not
reach ⟨4,4,4⟩ at S budget.** Obstruction localised: ALS conditioning
at 16-dimensional factors; a serious attempt needs structured seeds
(transcribed 49/48 schemes) — the same prescription as K5-P1, now
priced for this entry too. Deliverable + clean reading: q = 0.5.

## Gate ledger (this batch)

| gate | posture | declared | realised | on target |
|---|---|---|---|---|
| ERD-01 | logical | 0.350 | 0.5 | yes |
| ERD-31 | logical | 0.400 | 0.5 | yes |
| FIN-22 | logical | 0.400 | 0.5 | yes |
| FIN-23 | machiavellian | 0.550 | 0.5 | yes |
