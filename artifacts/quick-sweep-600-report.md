# Quick Sweep — 600-entry evaluator-family sweep (Option A)

Executed 2026-12-09 under the operator's 2026-12-09 approval (Option A: evaluator-family
clusters). Design: cluster all 600 pool entries by the evaluator a G0 sweep would run
(Phase 1, `docs/cluster-map.md`, `pool/clusters.jsonl`), then per cluster: controls
first, one fixed small G0 budget per scorable entry, EBBI second looks (max-std +
Beta-quantile prune gamma=2.5% + random-injection safeguard), witness-first ordering,
q grades {0, 0.25, 0.5, 0.8, 1.0}, verdicts CONTINUE / PARK / KILL under the standing
thresholds. Incumbents (10) not re-swept; EC1-scored entries (65 verdicts as PRIOR)
stand under the no-redo rule. All hard stops held: $0 external spend, S-class only,
no G3, no Lean beyond lookups, no M6, no Left to Solve, K3 fidelity queue untouched.

## Headline

- **Coverage: 600/600 entries carry a verdict.** 349 newly scored at G0 (pool total
  scored is now 416/600); 174 DESK; 65 PRIOR; 10 INCUMBENT-SKIP; 2 DESK-REASSIGN? flags.
- **Zero non-FLAT readings, zero PEAKING FLAG/CONFIRMED, zero BLOCKED clusters.**
  Every control set passed before scoring (one SIM control and one SDP umbrella bug
  were caught and fixed pre-scoring — the controls doing their job). As in EC1, the
  sweep's yield is infrastructure + calibration + a triaged map, not signals.
- **Verdicts: CONTINUE 125 · PARK 191 · KILL 33 · DESK 174 · PRIOR 65 ·
  INCUMBENT-SKIP 10 · DESK-REASSIGN? 2.**
- q distribution (349 new): 0.5 x141, 0.25 x154, 0 x54. Second looks: 60 total.

## Per-cluster table

| Cluster | Size | Controls | Newly scored | q dist (0.5/0.25/0) | CONTINUE | PARK | KILL | Other verdicts | Cluster verdict |
|---|---|---|---|---|---|---|---|---|---|
| QS-SIEVE | 78 | PASS exact (pi(1e6)=78498, twins 1224, max gap 114; ec_sieve at 1e7) | 49 | 28/20/1 | 5 | 43 | 1 | PRIOR 29 | FLAT family-wide; one statement-fidelity correction (328) |
| QS-ENUM-A | 60 | PASS 4/4 exact | 48 | 22/24/2 | 22 | 24 | 2 | INCUMBENT-SKIP 1, PRIOR 11 | FLAT; evaluator matured through 11 pre-scoring fidelity fixes |
| QS-ENUM-B | 60 | PASS 6/6 exact | 60 | 17/28/15 | 17 | 28 | 15 | - | FLAT; 15 kills = no honest S-cost G0 as described |
| QS-OPT | 77 | PASS 4/4 (MILP vs brute force cross-checks) | 69 | 46/14/9 | 46 | 14 | 9 | PRIOR 8 | FLAT; solver stack (scipy/HiGHS + exact backtracking) now serves the family |
| QS-ALG | 55 | PASS 4/4 exact | 49 | 20/23/6 | 20 | 23 | 6 | INCUMBENT-SKIP 3, PRIOR 3 | FLAT; knot-Floer/Khovanov + Stark have no stdlib-exact gate |
| QS-SIM | 60 | PASS 4/4 (incl. variance-floor control; one control replaced pre-scoring) | 53 | 6/28/19 | 6 | 47 | 0 | PRIOR 7 | FLAT at G0 resolution; the family prices estimator variance, honestly |
| QS-SDP | 16 | PASS on exact shadows (no SDP solver locally) | 13 | 0/13/0 | 7 | 6 | 0 | PRIOR 3 | SCOPED-FLAT: no SDP solver on this machine; exact shadows tight (I3322 0.250 vs 0.250875) |
| QS-SMALL | 17 | PASS all 4 families | 8 | 2/4/2 | 2 | 6 | 0 | INCUMBENT-SKIP 5, PRIOR 4 | FLAT; all four mini-families calibrated |
| QS-DESK | 177 | n/a (desk pass) | 0 | 0/0/0 | 0 | 0 | 0 | INCUMBENT-SKIP 1, DESK 174, DESK-REASSIGN? 2 | Desk pass only; 2 entries misclassified (360, 398 -> ENUM) |

## The CONTINUE list (125) — the sweep's yield

CONTINUE here means: clean G0 with a named cheap next step, or a second-look survivor.
It is a queue for future authorised batches, not an authorisation. Full per-entry notes
are in `pool/qs-results/qs-*-verdicts.jsonl`.

316, 317, 320, 332, 349, 350, 352, 353, 356, 357, 358, 359, 361, 367, 368, 369, 371, 374, 375, 376, 381, 382, 385, 386, 388, 393, 394, 395, 396, 399, 400, 401, 406, 407, 408, 411, 414, 415, 420, 422, 423, 433, 434, 441, 442, 443, 444, 446, 447, 448, 450, 463, 480, 482, 484, 485, 490, 497, 507, 508, 518, 522, 524, 526, 532, 533, 537, 551, 552, 558, 559, 571, 577, 578, 599, AN-21, ERD-05, ERD-06, ERD-08, ERD-11, ERD-12, ERD-13, ERD-17, ERD-18, ERD-19, ERD-21, ERD-22, ERD-23, ERD-33, EX-03, EX-04, EX-05, EX-06, FIN-03, FIN-09, FIN-10, FIN-12, FIN-15, FIN-16, FIN-17, FIN-19, FIN-21, FIN-26, FIN-27, FIN-28, FIN-29, FIN-31, FIN-33, GT-22, GT-28, GT-31, GT-40, GT-41, GT-43, GT-46, GT-47, GT-49, LV-05, LV-06, NT-12, NT-32, NT-36, NT-47, NT-48, QI-05

## Corrections and catches

- **Entry 328 (SIEVE): STATEMENT-MISMATCH.** The pool paraphrase is not the Redmond–Sun
  conjecture; enumeration to 1e8 finds 6,947 exception triples to the paraphrase, i.e.
  the paraphrase is trivially false. Fidelity issue in the pool text, not a counterexample.
- **Entry 381 (OPT):** computed longest binary Z3-avoiding word = 28 (dual-checker
  verified in-script) vs 27 recalled — logged as correction-to-verify, not claimed.
- **GT-43 (SMALL):** volume-bound exceptions at n=3,5,9 are the known Spencer/Pelc
  pattern — recorded so they are not re-flagged as anomalies.
- **GT-48 (OPT):** target S(5)=160 already in the literature — entry is a records check,
  not an open target at that parameter.
- **SIM controls:** Wald-ASN control failed tolerance and was replaced by an exact
  lattice SPRT; a from-memory Cardy constant (0.6782) was wrong — the from-scratch
  value (0.8244/0.1756) is what the simulation agrees with; a Zielonka ordering bug was
  caught by control games (25/30 -> 30/30) before scoring.
- **ENUM-A:** 11 evaluator fidelity fixes during development (Ryser r-partite families,
  Gallai edge- vs vertex-decomposition, EMC constructions) — all fixed and re-verified
  before the scored run. **SDP:** one umbrella-construction bug caught by the theta(C5)
  control and fixed pre-scoring.
- **DESK flags:** entries 360 and 398 are misclassified — both describe concrete finite
  checks and belong in ENUM. `pool/clusters.jsonl` is left as the Phase 1 record; the
  flags stand in `pool/qs-results/qs-desk-verdicts.jsonl` for the next intake pass.

## Family-level pattern

All-FLAT at G0 across every computational family — consistent with EC1 (internal
non-FLAT rate stays 0). What breadth bought: (1) the evaluator base now covers 349
more entries, with reuse compounding (ec_sieve alone served SIEVE at 1e7 scale);
(2) the honest gaps are now named — SDP has no solver on this machine (16 entries
scoped at 0.25 until SDPB/a solver is a operator decision), knot Floer/Khovanov and Stark
have no stdlib-exact gate, and 33 entries' stated sweeps are not executable as
described (KILL = the description, not the problem, failed). (3) Prior calibration
gains outcome variance at last: the QS q distribution (141/154/54) is the first pool
batch where Brier skill is identifiable.

## Spend vs cap

External spend $0. 29 new cost-ledger rows, all class S, local python only
(stdlib + numpy/scipy where present; no installs). The sweep ran as one coordinated
session inside the standing 10–20% weekly-allotment framing; peak reserve untouched;
no spot increase logged. Ledgers: `pool/results.jsonl` (349 new rows),
`state/cost-ledger.csv` (29 new rows), beliefs regenerated by `harness/pool_updater.py`.
