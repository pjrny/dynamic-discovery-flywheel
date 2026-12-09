# Risk/reward layer + q = 0.25 enactment — Expanded Cycle 1 (EC1)

**Status: ENACTED 2026-12-08 by explicit operator decision** (the three
flagged decisions from the expansion design: q-rubric change, pool
priors, expanded cycle — all confirmed by the operator 2026-12-08, with the
risk/reward layer added by the operator in the same message). This file is
the spec; `state/gate-ledger.csv` is the append-only record.

## 1. The q = 0.25 grade (enacted)

The Weeks 1–4 q-rubric had a degenerate bucket: 26/26 scored events
landed at q = 0.5, so prior calibration was unidentifiable
(`docs/meta-metric-spec.md` §1). From EC1 onward the rubric has a
discriminating grade between 0 and 0.5:

- **q = 0.0** — nothing: no artefact, no usable reading.
- **q = 0.25** — a deliverable lands but is *purely a re-documentation*:
  a finite shadow computed at or below the literature scale that matches
  known values, or an evaluator scoping note with no reading yet.
- **q = 0.5** — the expected deliverable landed, OR a clean signal
  reading (either direction) with no artefact (addendum §3.1).
- **q = 0.8** — artefact + signal.
- **q = 1.0** — artefact + confirmed anomaly (CONFIRMED signal tier).

The grade applies to incumbent paths and pool entries alike, for events
scored from EC1 onward. Weeks 1–4 events are NOT rescored (their
readings stand as inputs, per the operator's no-redo instruction). Pool G0
events carry w = 2 (the standing G0 weight); micro-probes w = 1.

## 2. Pool priors [PARAM, set by best judgment per the operator's delegation]

Pool entries are scored individually (Beta posterior per entry) with a
slice-level fertility coupling (λ = 0.3, the standing value) across
entries sharing a harvest slice (NT, GT, FIN, ERD, …). Decision score =
0.7 · entry mean + 0.3 · slice fertility mean, as for incumbent paths.
Priors by (tier, difficulty) — Tier A priors are stronger because the
evaluator already exists, which is the dominant term in P(interesting
reading at G0):

| tier | D1 | D2 | D3 | D4 |
|---|---|---|---|---|
| A | Beta(4, 6) = 0.400 | Beta(3.5, 6.5) = 0.350 | Beta(3, 7) = 0.300 | Beta(2.5, 7.5) = 0.250 |
| B | Beta(3, 7) = 0.300 | Beta(2.5, 7.5) = 0.250 | Beta(2, 8) = 0.200 | Beta(1.5, 8.5) = 0.150 |
| C | Beta(1.5, 8.5) = 0.150 (desk-watch; unscored unless status moves) | | | |

Slice fertility prior: Beta(2, 8) = 0.200 for every slice.
Machinery: `harness/pool_updater.py` (replay script, same pattern as
`harness/belief_updater.py`); generated view: `pool/beliefs.toml` —
never hand-edit. Queue order for Tier B construction is the published
rule (`docs/expansion-sweep-plan.md` §3): leap × cheapness + sector
bonus, computed by the updater into `pool/queue-ec1.json`.

## 3. Risk/reward layer (user design, 2026-12-08 — kept LIGHT)

Every scored run (a "gate") declares, *before it runs*, a confidence
posture and a point estimate of its own realised q. Postures:

| posture | declared estimate | band (half-width) | character |
|---|---|---|---|
| conservative | prior mean − 0.10 | 0.35 | wide band, low call — hard to miss, earns little credit for accuracy |
| logical | prior mean | 0.25 | the middle-of-the-road call |
| machiavellian | prior mean + 0.15 | 0.20 | aggressive call, plays to win |
| overexcited | prior mean + 0.30 | 0.15 | pushes the reading higher on a hunch; narrow band |

(Declared estimates are clamped to [0, 1]. Posture is assigned per run
by the character of the work — re-verification runs are conservative,
standard finite-shadow sweeps logical, frontier/record attempts
machiavellian, counterexample/anomaly hunts overexcited — and is
recorded in the batch artefact *before* the run, never after.)

- **Tries.** Each gate gets at most **3 tries per cycle**, spendable
  across different conjectures. `tries_used` in the ledger counts a
  gate-identity's runs this cycle (gate-identity = entry/path id).
- **On target.** |realised q − declared| ≤ band.
- **Reward.** A gate landing on target earns a **bonus conjecture
  slot next cycle** (one extra pool entry pulled into its batch,
  recorded in the recap) and **priority reuse** (its evaluator/posture
  is first choice for similar work).
- **Repricing.** At cycle close, per-posture mean signed error
  (declared − realised) is computed from the ledger: a posture running
  systematically overconfident (mean error > +0.10) has its declared
  offsets shifted down next cycle; systematically underconfident
  (< −0.10) shifted up. The standings and any repricing are reported
  in the cycle recap. This is bookkeeping on top of the existing logs
  — the Beta machinery and thresholds are untouched.

Ledger: `state/gate-ledger.csv`, one row per scored run:
`date,batch,gate,posture,declared_q,band,realised_q,on_target,tries_used,reward,notes`.
RT-2 (reconstruction track) runs under its own rubric
(`artifacts/reconstruction-track-design.md` §3) and is excluded from
gate-ledger calibration — its scores are not commensurable with q.
Unscored desk work (branch watches, intake confirmations) gets no
ledger row.

## 4. Escalation eligibility (recorded for the recap — NOT enacted)

Per the operator's re-confirmation: escalation is piecemeal, batch by
batch, with weekly recaps, and only at high confidence.

- **G3** becomes *eligible for a operator decision* only when a path holds
  promote-band ≥ 0.45 through a full G2 cycle **and** a PEAKING
  CONFIRMED (ε = 10⁻³) trigger has fired **and** the operator gives an
  explicit go. G3 standing allocation remains 0%.
- **M6** requires a host path to complete a full gate cycle, a sandbox,
  and explicit operator approval.
- Neither is reachable in EC1 by design. **K3's human fidelity review
  always stops with the operator** — queue items only; no agent reviews,
  no agent escalates. **No Left to Solve interaction** of any kind.
