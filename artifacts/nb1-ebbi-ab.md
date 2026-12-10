# NB-1 — EBBI matched-budget a/b (queue-ec1 positions 43–57)

Executed 2026-12-09 under the approved NB batch set
(`docs/nb-batch-design.md`). Script: `harness/nb1_ebbi_ab.py`
(full run; every number below is from that run's
`state/nb-fragments/nb1-summary.json`). All S class, $0 external spend.
No G3, no Lean beyond lookups, no M6, no Left to Solve, K3 fidelity
queue untouched. No git commit by this batch (parent merges).

## Tranche and PRIOR readings (not re-scored)

Queue-ec1.json positions 43–57, 15 Tier B entries. QS verdicts/q from
`pool/qs-results/*-verdicts.jsonl` stand as PRIOR under the no-redo rule:

| pos | entry | QS verdict | QS q | cluster |
|---|---|---|---|---|
| 43 | 487 | PARK | 0.25 | OPT |
| 44 | 495 | KILL (=RETIRED) | 0 | OPT |
| 45 | ERD-10 | PRIOR (EC1 EB-4) | 0.25 | OPT |
| 46 | EX-01 | PARK | 0.5 | SIEVE |
| 47 | NT-42 | PRIOR (EC1 EB-2) | 0.5 | SIEVE |
| 48 | NT-60 | PARK | 0.25 | SIEVE |
| 49 | QI-04 | PRIOR (EC1 EB-6) | 0.25 | ALG |
| 50 | 325 | PARK | 0.25 | SIEVE |
| 51 | 326 | PARK | 0.25 | SIEVE |
| 52 | 330 | PARK | 0.25 | SIEVE |
| 53 | 335 | PARK | 0 | SIM |
| 54 | 337 | PARK | 0.5 | SIEVE |
| 55 | 348 | PARK | 0.25 | SIEVE |
| 56 | 353 | CONTINUE | 0.5 | OPT |
| 57 | 358 | CONTINUE | 0.5 | ENUM |

495 and 335 (QS q = 0, "not honestly executable at S cost") are
INELIGIBLE for a second look under either arm — there is no honest
computation to spend the unit on. They are the prune pool.

## Design (pre-registered in the script, before any execution)

- Budget: 8 second-look units per arm. A second look = one bounded
  exact computation at the next scale up from the QS G0 (or QS second
  look), using the entry's existing exact evaluator or a cheap exact
  shadow. The 6 entries both arms select share one computation, run
  once, cost attributed to both arms' budgets (matched budget = same
  spend per arm, not double spend).
- Posteriors: Beta prior from `harness/pool_updater.py` PRIORS (Tier B
  D2 (2.5, 7.5), D3 (2, 8)), updated with the QS q at w = 2.
  Post-EBBI-update posterior means/stds: EX-01, NT-42 Beta(3.5, 8.5),
  mean 0.2917, std 0.1261 (highest); 487, ERD-10, NT-60, QI-04, 337,
  353, 358 Beta(3, 9), mean 0.2500, std 0.1201; 325, 326, 330, 348
  Beta(2.5, 9.5), mean 0.2083, std 0.1126; 495 Beta(2.5, 9.5) std
  0.1126; 335 Beta(2, 10), mean 0.1667, std 0.1034.
- Predictor declarations (logical posture, band 0.25): predicted q =
  posterior mean after the QS update; information set = QS verdict + q
  + cluster + evaluator status.
- Arm-level hypothesis (declared before execution): EBBI arm (B) total
  posterior-std reduction >= incumbent arm (A).
- Prune prediction (declared before execution): 0 prunes fire.
- q grades for second looks were pre-registered per entry in the
  script: 0.5 full deeper computation landed clean; 0.25 partial /
  range still truncated / re-documentation by construction (325, 326,
  NT-60, QI-04); ERD-10 0.5 iff the SA finds an 8-point witness,
  else 0.25.

## Allocation

- Best candidate: EX-01 (mean 0.2917); prune threshold = its 2.5%
  quantile 0.0835. Lowest eligible 97.5% quantile is 0.4672 — every
  entry clears the threshold, so **0 prunes fired** (same as QS-OPT's
  0 prunes). Consecutive prunes 0, so the EBBI random-injection
  safeguard did not trigger (armed, 0 injections).
- Arm A (incumbent queue rule, first 8 eligible in queue order):
  487, ERD-10, EX-01, NT-42, NT-60, QI-04, 325, 326.
- Arm B (EBBI max-std, ties by queue order): EX-01, NT-42, 487,
  ERD-10, NT-60, QI-04, 337, 353.
- Distinct second looks run: 10 (6 shared). Budget-excluded by BOTH
  arms: 330, 348, 358 (their QS next steps stay queued).

## Second-look results (all FLAT; no PEAKING, no non-FLAT reading)

| entry | arm | q | declared | result |
|---|---|---|---|---|
| 487 | AB | 0.5 | 0.2500 | 7x7 grid ILP: largest integral-distance, no-3-collinear subset = 4 (witness (3,2),(3,6),(6,2),(6,6)); grid-bounded shadow only |
| ERD-10 | AB | 0.5 | 0.2500 | SA (grid 12, 150k iters, seed 17) FOUND an 8-point no-convex-pentagon set, exactly verified: (8,4),(0,1),(2,6),(1,10),(9,0),(2,5),(10,10),(8,2). EC1's SA (grid 8, 60k) found none — the larger grid/iterations landed the known ES(5)>8 lower-bound witness |
| EX-01 | AB | 0.5 | 0.2917 | Euler bricks edges<=5000: 69 (smallest (44,117,240)); perfect cuboids 0. Control at <=2000 reproduces the QS 23 |
| NT-42 | AB | 0.5 | 0.2917 | Lehmer: no composite n<=1e7 with phi(n)\|(n-1). Control at 1e6 reproduces EC1's empty result |
| NT-60 | AB | 0.25 | 0.2500 | point search den<=120: y^2=x^3-2: 2 pts, y^2=x^3-x: 3 pts (torsion), y^2=x^3-2x: 5 pts; rank>=30 records still not S-executable |
| QI-04 | AB | 0.25 | 0.2500 | (I,F6) unbiased EXACTLY (all 36 \|overlap\|^2 = 1/6 in Q(zeta_6)); 3rd-basis annealing 6000 steps seed 11 best max overlap 0.4931 vs threshold 0.4082 (EC1 best 0.4871) |
| 325 | A | 0.25 | 0.2083 | unitary perfect <=1e6: {6,60,90,87360} (5th known ~1.5e23 out of range). Control at 2e5 reproduces QS set |
| 326 | A | 0.25 | 0.2083 | Erdos-Moser: no solutions m<=2000, k=2..20. Control at m<=500 reproduces None |
| 337 | B | 0.5 | 0.2500 | Linnik shadow q<=1000: max log p/log q = 1.8295 (q=5, a=4, p=19 — same small-modulus argmax as QS); 304,191 classes covered |
| 353 | B | 0.5 | 0.2500 | ex(6, K4^(3)) = 14 by exhaustive scan over 2^20 3-graphs (all 15 tetras checked); control ex(5)=7 reproduces QS. NB-2's independent ILP agrees at 14 |

On-target (logical, band 0.25): 10/10. Readings: all FLAT. The ERD-10
witness is a genuine landing (a computation EC1's SA failed, now
resolved at larger grid/iterations) but reads FLAT: it confirms the
known ES(5) > 8 lower bound; no conjecture is violated and no signal
band is crossed. 353's ex(6) = 14 matches the known exact value.

## The a/b verdict

| metric | arm A (incumbent) | arm B (EBBI) |
|---|---|---|
| scored events / budget unit | 8/8 = 1.0 | 8/8 = 1.0 |
| productive events (q>=0.25) / unit | 8/8 = 1.0 | 8/8 = 1.0 |
| mean realised q | 0.375 | 0.4375 |
| total posterior-std reduction | 0.0480 | 0.0416 |

- Raw yield and productive yield tie at 1.0 per unit in this tranche
  (every second look landed a scored event at q >= 0.25).
- **The arm-level hypothesis FAILED on this tranche**: info-gain(B)
  0.0416 < info-gain(A) 0.0480. Mechanism: the q = 0.25 outcomes on
  the lower-prior D3 entries (325, 326) concentrated their posteriors
  more (std reduction 0.0067 each) than the q = 0.5 outcomes on
  337/353 (0.0035 each). EBBI bought higher-mean-q events (0.4375 vs
  0.375) but less total std reduction. One tranche, small numbers —
  this is a single-tranche reading, not a verdict on EBBI; the
  difference is within the noise a second tranche could reverse.
- The prune never fired in either this tranche or QS-OPT: with these
  priors the Beta-quantile prune at gamma = 2.5% is inert on
  same-tier tranches (lowest q975 0.4672 vs threshold 0.0835). The
  prune's bite, if any, will come from wider prior spreads or the
  q = 0 pool, not from within-tranche variation.
- Predictor calibration: Brier 0.0340 vs climatology Brier 0.0150
  (climatology q 0.40) → skill −1.27. The declarations systematically
  under-predicted: realised second-look q's (mean 0.40) sit above the
  QS-anchored posterior means (0.21–0.29). Second looks land higher
  than first-pass G0 grades by construction (a deeper computation at
  next scale is a fuller deliverable); future second-look declarations
  should carry that offset instead of anchoring purely on the QS q.
  On-target rate 10/10 within the 0.25 band is the counterweight —
  the band, not the point, held.

## Governance V2 notes

- Assumption register: checked `state/` — **no assumption register
  exists yet** (beliefs.toml, cost-ledger.csv, gate-ledger.csv,
  signals.jsonl only). No family assumption is promoted here:
  promotion is a cycle-compilation decision, and this tranche is not
  any family's first 10 scored entries (families were scored
  pool-wide in the Quick Sweep). Candidate predicate observation only:
  all 10 second looks in this tranche returned FLAT (SIEVE 5/5,
  OPT 3/3, ALG 1/1, plus the ENUM QS G0 stands) — recorded, not
  promoted.
- Predictor–actor scoring: declarations above were made before
  execution (in-script), scored with Brier/log-loss-eligible
  machinery; information-set fairness applies (no predictor is
  penalised for the ERD-10 EC1 SA failure — that was a search
  limitation visible in the information set, not a falsified premise).
- No RETIRED verdicts issued (no entry's stated sweep failed here);
  495/335 stay at their QS verdicts.

## Corrections during the run

- NB-1's own `raw` serialisation stringified tuple values (NT-60
  `counts` became the string "(2, 3, 5)"); NB-2's comparison caught
  it. Fixed in `harness/nb1_ebbi_ab.py` (tuple added to the
  allow-list), NB-1 re-run in full: identical results (deterministic
  seeds; same q's, same statistics) — the numbers in this artefact
  are from the final full run.

## Cost

11 NB-1 ledger rows (`state/nb-fragments/nb1-cost.csv`): 1 allocation
row + 10 second-look rows, all class S, $0 external. Batch yield
(scored events / NB-1 ledger rows) = 10/11 = 0.91; per-arm yield 1.0
as tabulated above (allocation row is shared overhead).

## Files

- Script: `harness/nb1_ebbi_ab.py`
- Results: `state/nb-fragments/nb1-results.jsonl` (10 rows, gate G0,
  batch NB-1, arm field A/B/AB)
- Cost: `state/nb-fragments/nb1-cost.csv` (11 rows)
- Summary: `state/nb-fragments/nb1-summary.json` (allocations,
  posteriors, quantiles, prune decisions, per-arm yields, Brier)
- `state/results.jsonl`, `state/cost-ledger.csv`,
  `state/signals.jsonl`, `state/beliefs.toml`,
  `state/gate-ledger.csv` NOT edited (fragments only, for the parent
  to merge).
