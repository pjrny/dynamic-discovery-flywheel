# Expanded Cycle 1 — signal map, meta-metrics, and cycle recap

Date: 2026-12-08 · Repo: local only · External spend: **$0**
Scope executed: Tier A complete; Tier B 42 of 159 via the
evaluator-construction queue; Tier C desk-watch only (by design);
incumbents K1/K5 touched, K2 watched, K3 untouched (human gate);
RT-2 control run; RT mutation run deferred to next cycle (user
decision). Hard stops held throughout: no G3, no Left to Solve
interaction, no M6.

## 1. Signal map — everything touched

**Non-FLAT readings: none at any flag tier.** No PEAKING FLAG, no
PEAKING CONFIRMED, no DAMPENING events this cycle. The one standing
ORTHOGONAL signal (K2 / family 161) is external and unchanged
(§4). Internal non-FLAT rate: **0 of 67 pool entries, 0 of 3
incumbent-path runs** — the W1–W4 baseline (0/20 problem-weeks)
extends. This cycle's yield was infrastructure, calibration, and
two external-status confirmations, not signals. Stated plainly so
nobody mistakes motion for discovery.

Per-batch one-line outcomes (artefacts in `artifacts/expanded-cycle1-*.md`):

- **EC-B0** — risk/reward layer enacted: q = 0.25 grade live, pool
  priors per the published queue rule, `state/gate-ledger.csv` and
  `harness/pool_updater.py` built; beliefs generated for all 300.
- **EA-1** — Erdős–Straus decomposed for all n ≤ 2000; Sidon table
  exact to n = 44 (F(44) = 8) after a formulation bug was caught by
  the brute-force control; ⟨2,3,3⟩ ALS frontier; ⟨4,4,4⟩ ALS stall
  localised. *(Corrected once — see §5.)*
- **EA-2** — shared sieve calibrated on π controls; Goldbach to
  10⁶; Hardy–Littlewood ratios 0.954–1.173 across five predictions;
  Polignac census reproduces the late-first-occurrence phenomenon.
- **EA-3** — abc top triple 1 + 4374 = 4375 (q = 1.5679); Grimm
  17,983 runs clean; Carmichael census clean; Paley-17 control;
  prime-gap records. *(Corrected once — FIN-05's colouring claim
  withdrawn, q 0.5 → 0.25; see §5.)*
- **EB-1** — ERD-29 detector-v2 rescan: zero flags, frontier above
  control in every bin; LV-08 proved-case extension floors at
  1.000154; ERD-27 skipped (trigger-gated).
- **EB-2** — Wieferich {1093, 3511} and Giuga {30, 858, 1722,
  66198} control sets reproduced exactly; aliquot census opens
  exactly on the Lehmer five; Sierpiński covering verified 36/36;
  Riesel covering completed in-harness ({17, 241} added) 72/72;
  untouchable shadow: odd values exactly {5}.
- **EB-3** — Frankl min frequency exactly 0.5 (exhaustive);
  Seymour 0 counterexamples in 79,808 orientations; all 201 trees
  ≤ 10 vertices graceful; lonely-runner worst optima exactly
  1/(k+1) at speeds (1,…,k), k = 2..5; 1-2-3 failures exactly the
  K2-component scope exclusion; Moser spindle verified exactly;
  reconstruction census clean for n ≥ 3.
- **EB-4** — Zarankiewicz table exact (z(6,6) = 16); cap(4) = 20
  with explicit set; cap(5)/cap(6) time-boxed incumbents 39/66;
  Sidon ILP ceiling found at n ≈ 44 (incumbents at 50–100 certified
  by explicit sets); ES(4) verified both directions; two SA witness
  searches failed (reported as search failures).
- **EB-5** — sybil-profitability census: 25% of Boolean 3-player
  games admit a profitable false-name split; influence-vs-LOO
  median error 1.34; CUSUM delays as measured (naive scaling claim
  withdrawn); EDMD spectrum exact; thin-shell width flat ≈ 0.89 to
  n = 40; own ℤ/2 persistence built, circle control passed.
- **EB-6** — seven entries scoped at q = 0.25 (SDPB absent ×3;
  external assets absent ×4 — no fabricated numbers); QI-04 MUB
  pair exact + annealing frontier 0.4871; R4 [[5,1,3]] simulation:
  burst noise defeats recovery 6–25× harder than iid.
- **EC-K5** — **Laderman rank-23 ⟨3,3,3⟩ transcription VERIFIED
  EXACT** (integer reconstruction error 0; durable seed saved);
  rank-22 probes clean negative (random 0.071, drop-one 0.192).
- **EC-K1** — P1 seed extended to n = 4 (ranks 16/15/15 = closed
  forms); P3 touch unscored: GT₄ cover 15 = rank, stays parked.
- **EC-RT2** — **route-novelty metric VALIDATED at proxy level**
  (distinct QR routes ≥ 0.600 pairwise; paraphrase 0.000).
- **EC-WATCH** — family-161 unchanged (new conditional H₇ candidate
  logged); Family 379 lower bound still unverified.

## 2. Meta-metrics for this cycle

- **Prior calibration (pool):** Tier A mean prior 0.352 vs mean
  realised q 0.390 (well calibrated). Tier B mean prior 0.219 vs
  realised 0.411 — the priors were discovery-flavoured while q
  grades deliverable landings; the gap is the cycle's main
  calibration finding (design fix in §6).
- **q distribution (67 pool scores):** 41 × 0.5, 26 × 0.25, none at
  0, 0.8, or 1.0. The 0.25 grade did real work (26 uses — without
  it, scoping and re-documentation would have been inflated to 0.5
  or zeroed). Incumbent paths: K5-P1 scored the cycle's only 0.8
  (the transcription: artefact + verified infrastructure).
- **Detector precision:** no PEAKING flags were raised, so the
  false-flag rate is vacuous (0 flags, 0 false). The operative
  detector story is **control catches: 11** — Sidon ILP formulation
  (brute-force control), Goldbach FFT aliasing (inspection + spot
  controls), untouchable σ-vs-aliquot definition (control set),
  Seymour quantifier (output absurdity), reconstruction canonical
  form (spurious collision, diagnosed), cap-ILP line bound (control
  assert), K5 ALS unfolding (exact-seed polish assertion), R4 code
  convention (self-check), persistence dimension filter + infinite
  bars (circle control, twice), NT-41 φ-slice (re-run discrepancy).
  Every catch fired *before* the affected number was scored, except
  the two artefact corrections in §5, which were caught by
  verified re-runs and corrected in the open.
- **Signal yield / cost:** 0 signals at $0 external spend; ~2 hours
  of local compute across the cycle (dominated by EA-3 Collatz
  re-runs and EB-4 ILP time boxes). Yield per the programme's own
  terms is infrastructure: 5 reusable evaluators extended or built
  (sieve, ILP family, ALS + exact tensor seeds, persistence,
  stabiliser sim) and one metric validated.
- **Evaluator reuse:** the shared sieve served 22 scored entries;
  the ILP family 5; the small-graph toolkit 10; ALS/tensor 4;
  graphon machinery 3. Reuse ratio ≈ 0.66 of scored entries ran on
  an evaluator that already existed or was shared within its batch.

## 3. Gate personality standings (70 gates: 67 pool + 3 incumbent)

| posture | gates | on target | mean declared | mean realised | bias |
|---|---|---|---|---|---|
| conservative | 19 | **19/19** | 0.184 | 0.250 | +0.066 |
| machiavellian | 23 | **22/23** | 0.396 | 0.467 | +0.072 |
| logical | 28 | 19/28 | 0.312 | 0.475 | **+0.163** |
| overexcited | 0 | — | — | — | never chosen |
| **all** | 70 | 60/70 | | | |

Readings: (1) **Logical-at-prior is systematically underconfident**
on this pool — 0-for-8 on Tier B before the posture-choice fix,
because the pool prior prices discovery while q pays for
deliverables. (2) Machiavellian, once chosen by true deliverable
expectation, is the best-calibrated aggressive posture; its single
miss is FIN-05, the cycle's only overconfidence event (declared
0.550, realised 0.25 after correction). (3) Conservative is exact
by construction on re-documentation grades — its 19/19 is real but
cheap. (4) Overexcited was never chosen: no gate this cycle had a
deliverable whose honest expectation sat 0.30 above its prior.
Repricing per the layer's rule: logical's posture weight goes DOWN
as a default (it is the "say the prior" posture and the prior is
mis-anchored for deliverables); machiavellian's goes UP for
standard finite shadows with controls. The structural fix (§6) is
better than either reprice.

## 4. Incumbents and escalation eligibility (recorded, not enacted)

Decision scores after this cycle: **K5-P1 0.505** (path mean 0.543 —
crossed into the promote band on the transcription), K2-P3 0.478,
K3-P1 0.462, K1-P1 0.338. K3-P1 was not touched (human fidelity
review is the operator's alone; nothing was queued *to* an agent).
**G3 eligibility: met by NO path.** The rule requires promote band
≥ 0.45 held through a full G2 cycle AND a PEAKING CONFIRMED (10⁻³)
trigger AND the operator's explicit go: no G2 cycle has run for any
path, no PEAKING CONFIRMED exists anywhere in the programme, and
no go has been given. **M6 eligibility: not met** (no host path has
completed a full gate cycle; no sandbox; no approval). ERD-27's
trigger (confirmed Sid(r) picture change + operator decision) did not
fire: the branch watch found the family-161 status unchanged and
one new *conditional* candidate (H₇, 17 vertices, hand-audited
Lemma 3.1 transfer only).

## 5. Corrections issued this cycle (both from pre-compaction runs)

- **EA-1 (commit 58b4754):** Sidon table and ALS figures from a
  pre-fix/stochastic run replaced by the full verified run (F(44) =
  8, not 10 — the first table was difference-counting impossible;
  the exact rank-30 ⟨3,3,4⟩ assembly claim withdrawn). q unchanged.
- **EA-3 (commit 3a2f889):** NT-30 run count, NT-41 census, FIN-35
  gap location corrected; **FIN-05 extremal-colouring claim
  withdrawn** (verified runs reach 1 violated AP of 3,885, never 0);
  q revised 0.5 → 0.25 in place in both logs, documented.
Root cause in both: an artefact written from a run whose script
version was later patched. Standing fix adopted mid-cycle: an
artefact's numbers must come from a full run of the committed
script, and any later patch re-runs before the numbers are trusted.

## 6. Queue state and recommendations for the next cycle

- **Tier B: 42 / 159 scored; 117 remain**, in the published queue
  order (`pool/queue-ec1.json` minus scored). The queue did not
  stall on quality — it stopped where this cycle's piecemeal budget
  honestly ended, after the six family batches. Next Tier B families
  in order: the remaining NT entries (NT-47 Mahler measure among
  them), GT-02-class leftovers are done; the D/E/F sector remainder
  and the second graphon slice follow.
- **Design fix (recommended, needs operator approval):** split the pool
  prior into two numbers — a *deliverable expectation* (what q will
  likely be if the gate runs) and a *discovery prior* (chance the
  reading is non-FLAT). Postures anchor to the deliverable
  expectation; fertility coupling keeps using the discovery prior.
  This removes the logical posture's structural underconfidence
  instead of repricing around it.
- **FIN-05** wants a SAT-class solver, not more local search;
  **ERD-16 / FIN-18** want symmetry-breaking ILP formulations or a
  dedicated cap-set searcher; both are evaluator upgrades, priced
  for next cycle if the operator wants them.
- **RT track:** control passed at proxy level; the mutation run
  and the formal-graph (Lean blueprint) lemma extraction are next
  cycle, per the standing operator decision.
- **K5-P1** is the programme's strongest path (0.505) with an exact
  rank-23 seed in hand; its live aim remains ℚ/ℝ rank-22 probes at
  G0/G1 grade only. Any G2 proposal is the operator's call, with the
  eligibility facts in §4 in front of him.
