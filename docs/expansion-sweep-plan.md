# Expansion sweep plan — the ~300-problem pool, first expanded cycle

Design only. Nothing here is authorised; execution waits on a fresh operator
decision, as with every prior phase. Standing rules inherited unchanged:
piecemeal S-class batches, ~10–20% of the weekly agent allotment per week,
$0 external spend target, pre-registered rubrics, no unscored cycle updates
beliefs, no Left to Solve interaction, human fidelity gate never automated,
CONFIRMED PEAKING overrides everything.

Pool: `pool/pool.jsonl` (300 entries; schema and caveats in
`pool/README.md`). Incumbents K1–K5 / R1–R5 keep their existing paths,
scores, and queues — the expansion wraps around them, it does not restart
them.

## 1. What "sweep" means at pool scale

Weeks 1–4 swept 5 problems deeply enough to calibrate evaluators. The
expanded cycle sweeps *breadth-first at G0 only*: for each swept entry,
one S-class batch produces (a) intake confirmation (statement pointer
verified; per-file formalisation status confirmed by lookup), (b) the
entry's finite shadow or evaluator smoke test under a pre-registered
rubric, and (c) a scored reading (q, w) in the entry's results log.
Nothing in the expanded cycle authorises G1 on a pool entry; promotion
out of the pool into bench/cluster status is a operator decision, exactly as
bench promotion was in Weeks 1–4.

## 2. Tier A first (28 entries)

Tier A entries need no evaluator construction, so they sweep first, in
three batches at the Weeks 1–4 cadence (~5–6 S batches/week at the
standing cap):

| batch | contents | entries |
|---|---|---|
| EA-1 | Incumbent-adjacent formalised targets: K2/K3/K5 statement-side checks (already calibrated — intake confirmation only), ERD-01, ERD-31, FIN-22, FIN-23 | 7 |
| EA-2 | Prime-pattern finite shadows: NT-03, NT-04, NT-05, NT-06, NT-07, NT-08, NT-09, NT-10, NT-14, NT-19 | 10 |
| EA-3 | Remaining finite shadows: NT-23, NT-28, NT-29, NT-30, NT-31, NT-39, NT-41, FIN-01, FIN-05, FIN-35, LV-07 | 11 |

Tier A total: **3 batches**. Note the deliberate grouping: EA-2 is one
shared evaluator (primality + pattern counting over ranges) swept across
ten entries — the evaluator-reuse metric (`docs/meta-metric-spec.md` §4)
is expected to move on exactly this kind of batch.

## 3. Tier B evaluator-construction queue (159 entries)

A Tier B entry cannot be swept until its evaluator exists and is
calibrated against a proved/known case (the W1–W4 pattern: every
evaluator earned trust on a control before it produced a reading).
Construction order is by

    priority = leap(difficulty) × cheapness(sweep_mode) + sector bonus

with leap = {D1: 2, D2: 3, D3: 4, D4: 2} (D3 conjectures carry the
branch-opening weight in this programme's own analysis; D4 is discounted
for unattainability), cheapness = 3.0 if the evaluator is already in-house,
2.5 if off-the-shelf/SAT/existing-programme, 2.0 if "buildable" per the
entry, 1.8 for generic search/computation, 1.5 otherwise; sector bonus
+0.5 when the entry carries a sector tag. [All PARAM —
the rule is transparent so the operator can re-weight it.]

Top of the queue (computed 2026-12-08 from pool.jsonl; incumbents K1/K4
score at the top by construction — their evaluators exist — and are
listed for completeness, not as new work):

| # | entry | why it ranks here |
|---|---|---|
| — | K1, K4 (incumbents) | evaluators in-house; continuation, not construction |
| 1 | ERD-27 Sid(5) flagship | in-house graphon evaluator; activates only on the K2 branch trigger |
| 2 | ERD-29 K_{5,5}\C_{10} | same evaluator; smallest open Sidorenko case |
| 3 | LV-08 / LV-10 Sidorenko frontier (classes / entropy methods) | same evaluator family |
| 4 | NT-20 Wieferich search | existing programmes; D3 |
| 5 | GT-33 KLS | sampling evaluator pattern; sector E |
| 6 | NT-35 Fermat primes | Pépin/factor search tooling exists |
| 7 | NT-40 Catalan–Dickson aliquot | existing factorisation programmes |
| 8 | GT-02 Hadwiger–Nelson | SAT method is published (de Grey pattern) |
| 9 | GT-15 Reconstruction | deck computation programmes exist |
| 10 | GT-26 Acyclic edge colouring | SAT colouring search |
| 11 | D1 false-name-proof attribution | finite enumeration; sector D+A |
| 12 | D4 certified attribution | small-model LOO oracle; sector D |
| 13 | E3 Koopman rates | spectral computation; sector E |
| 14 | F3 label-rot audit rate | sequential-detection simulator; sector F |
| 15 | FIN-18 cap numbers | ILP pattern close to K3's engine |
| 16 | PH-01 3D Ising bootstrap | SDPB is off-the-shelf; navigator setup is the build |
| 17 | R5 multiparameter persistence | GUDHI/RIVET-class tooling |

**First-cycle construction budget:** at the observed Weeks 1–4 rate
(evaluator build + calibration ≈ 1–2 S batches per entry, several entries
sharing one evaluator), the first expanded cycle funds roughly the top
**35–45 Tier B entries** — about 15–20 construction batches spread over
3–4 weeks at the standing cap. The remaining ~115 Tier B entries stay
queued, in published order, for later cycles.

## 4. Tier C (113 entries): desk-watch only

No batches. Tier C entries get the K2 branch-watch treatment: a status
re-check folded into the weekly compilation batch (one lookup pass over
the entries with live external movement — at build time: CS-05, CS-06,
LV-02, LV-03, ERD-28, NT-22), and a standing rule that a Tier C entry
whose status changes externally (a claimed proof, a disproof, a new
formalisation that creates a gate) is re-triaged — it can move to Tier B
or A only by gaining an evaluator or a formalised statement, never by
enthusiasm.

## 5. Realistic first-cycle arithmetic (planning estimates, labelled as such)

| class | count | first expanded cycle |
|---|---|---|
| Tier A | 28 | **all 28 swept** (3 batches) |
| Tier B | 159 | **~35–45 swept** (evaluators built for the queue top); ~115–125 queued |
| Tier C | 113 | **0 swept**; watch-list, status re-checked weekly |
| Incumbents | (10, inside the counts above) | continuation per the operations-log queues |

**Realistically sweepable in the first expanded cycle: ≈ 65–75 of 300
entries** (28 Tier A + ~35–45 Tier B), over roughly 4–5 weeks at the
standing 10–20%-of-weekly-allotment cap, $0 external spend if the
Weeks 1–4 pattern holds (all computation local, seconds-to-minutes).
**Watch-list: ≈ 225–235 entries** (all of Tier C + unbuilt Tier B).

The binding constraint is not compute and not the allotment — it is
evaluator calibration throughput, the same constraint Weeks 1–4 priced.
Any proposal to "sweep all 300 at once" fails on exactly this: an
uncalibrated evaluator produces readings the programme's own detector
history (three control catches, `docs/meta-metric-spec.md` §2) shows
cannot be trusted.

## 6. What the expanded cycle produces

Per swept entry: an intake record, a calibrated-evaluator artefact (Tier
B) or finite-shadow dataset (Tier A), one scored G0 reading, and a
beliefs update under the existing Beta machinery (pool entries start at
the Phase 2 default prior for their difficulty class until the operator sets
pool-specific priors — a Phase-2-style decision, flagged here, not made
here). Per cycle: a signal map over the swept set in the Weeks 1–4
format, the meta-metric review (`docs/meta-metric-spec.md`), and a
promotion shortlist (pool → bench, bench → cluster) for the operator's
decision. The K2 branch trigger and the K3 human fidelity gate outrank
all pool work, as before.
