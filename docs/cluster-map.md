# Cluster map — Quick Sweep (Option A: evaluator-family clusters)

Built 2026-12-09 for the operator-approved Quick Sweep over all 600 pool entries.
Source: `pool/clusters.jsonl` (one line per entry: id, family, evaluator_status, evaluator_ref),
classified in six 100-entry slices from each entry's `sweep_mode` + `note`, reconciled against `pool/pool.jsonl`.

| Family | Size | exists-in-repo | buildable-S | desk-only | Existing evaluator in repo |
|---|---|---|---|---|---|
| DESK | 177 | 0 | 0 | 177 | — none (desk-watch by definition) |
| ENUM | 120 | 1 | 119 | 0 | artifacts/datasets/k3_compute.py (sunflower thresholds), ec_fin05_solver.py |
| SIEVE | 78 | 18 | 60 | 0 | artifacts/datasets/ec_sieve.py (EC1 sieve; 18 entries already map to it) |
| OPT | 77 | 1 | 76 | 0 | — none in repo (buildable-S: ILP/SAT via local python) |
| SIM | 60 | 0 | 60 | 0 | — partial: bench/R4 simulation code patterns; otherwise buildable-S |
| ALG | 55 | 5 | 50 | 0 | artifacts/datasets/k1p3_covers.py, ec_k5_transcription.py / k5_als2.py, bench_r1_r3_spots.py (R3 exact-rational) |
| SDP | 16 | 0 | 16 | 0 | — none in repo (SDPB absent, EC1 finding; buildable-S via local SDP where small) |
| DP | 5 | 2 | 3 | 0 | artifacts/datasets/k4_eval.py, bench_r1_r3_spots.py (R1 calibration DP) |
| GRAPHON | 5 | 5 | 0 | 0 | artifacts/datasets/k2_detector_fix_w4.py (step-graphon, detector v2) |
| QEC | 3 | 1 | 2 | 0 | bench/R4-qec-threshold |
| TDA | 1 | 1 | 0 | 0 | bench/R5-persistence |
| OTHER | 3 | 0 | 3 | 0 | — none |

## Families

- **DESK** (177; tiers A 0 / B 5 / C 172): Desk-watch / claim-verification only; no evaluator exists.
- **ENUM** (120; tiers A 18 / B 99 / C 3): Finite enumeration / extremal search on small discrete structures.
- **SIEVE** (78; tiers A 35 / B 43 / C 0): Number-theoretic range verification/search (primes, sequences, iteration records).
- **OPT** (77; tiers A 17 / B 58 / C 2): Exact solver formulations (ILP/MILP/SAT/LP).
- **SIM** (60; tiers A 0 / B 51 / C 9): Simulation & statistical evaluators (Monte Carlo, counting vs predicted constants).
- **ALG** (55; tiers A 13 / B 42 / C 0): Exact algebraic verification (rational certificates, tensor verifiers, group/class computations).
- **SDP** (16; tiers A 1 / B 15 / C 0): SDP / SDPB / flag-algebra feasibility.
- **DP** (5; tiers A 0 / B 5 / C 0): Exact DP / game-DP optimum evaluators.
- **GRAPHON** (5; tiers A 1 / B 4 / C 0): Step-graphon numeric evaluators.
- **QEC** (3; tiers A 1 / B 2 / C 0): Stabiliser / QEC simulation.
- **TDA** (1; tiers A 0 / B 1 / C 0): Persistence / TDA computation.
- **OTHER** (3; tiers A 0 / B 3 / C 0): No family fit (see clusters.jsonl evaluator_ref).

Notes: DESK ⇔ desk-only by construction (177). 34 entries map to an evaluator that already
exists in the repo; 389 need an S-cost evaluator build before scoring; the binding constraint
remains evaluator calibration throughput (controls before scoring), as in Weeks 1–4 / EC1.

## Completeness tags (2026-12-09)

Every family's negative results carry a verdict-completeness tag —
canonical definition: `docs/governance-v2-enacted.md` §9; machine-readable
defaults: `state/completeness-tags.jsonl`. Family defaults (per-entry
override at scoring time, certificate required):

| Family | Default tag rule |
|---|---|
| SIEVE | (i) EXHAUSTIVE-BY-BOUND for range-complete negatives; (iii) SAMPLED ONLY for heuristic-density entries |
| ENUM | (i) where enumeration covered the full finite space for the stated parameters; (iii) where the cap stopped the run |
| OPT | (i) where brute force enumerated the space or MILP closed with a certified dual bound; (iii) for heuristic runs |
| ALG | (ii) EXHAUSTIVE-BY-SIEVE for exact-decision negatives; (iii) where no exact gate exists |
| SIM | (iii) SAMPLED ONLY, permanently |
| SDP | (iii) as swept; future (i) only via a solver run closing with a certified dual bound |
| DESK | untagged (n/a) — no search executed |
| DP / GRAPHON / QEC / TDA / OTHER | (iii) default — not assigned in the source report; upgrade per entry only with a certificate |

The report's QS-SMALL batch (dual-checker-verified small computations,
e.g. entry 381) is not a cluster family here: its (ii) grade applies
per entry, inside the entry's host family, at scoring time. The tag is
wired into prune-value pricing (§3.4) and assumption promotion (§1.2)
per §9.3–9.4 of the enacted governance doc.
