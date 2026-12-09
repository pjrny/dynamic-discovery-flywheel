# EC1 batch EB-5 — Tier B sector/sampling family (6 entries)

Script: `artifacts/datasets/ec_eb5.py` · Data: `artifacts/datasets/ec-eb5.json`
Postures declared in the script header before any run.

| entry | posture (declared) | result | q |
|---|---|---|---|
| D1 false-name-proof attribution | machiavellian (0.350) | exact Shapley census over all Boolean 3-player games with v(N) = 1: **16 of 64 distinct games (25%) admit a strictly profitable false-name split** by player 0 (split-share vs original share compared exactly over all permutations). Shapley attribution is sybil-vulnerable in a quarter of the smallest nontrivial game space — the sector-D frontier, measured. | 0.5 |
| D4 certified attribution | machiavellian (0.350) | exact LOO retraining vs first-order influence approximation (ridge, designed 10-point problem): **median relative error 1.34, worst 1.54** — at this scale the cheap influence estimate is not within a factor of 2 of the exact per-output attribution. The certification gap the entry names, measured on the smallest honest oracle. | 0.5 |
| F3 label rot / drift audit | logical (0.200) | CUSUM simulation (40 runs per drift): median detection delays 4.5 / 7.0 / 7.0 steps at drifts 0.25 / 0.5 / 1.0, threshold 5. **The naive 1/drift scaling does NOT appear** — the statistic enters the change point pre-elevated by the pre-change walk, so delay at this threshold is dominated by headroom, not drift size. (The batch's first JSON draft asserted the scaling anyway; corrected before scoring — the reading is what was measured.) | 0.5 |
| E3 Koopman learning | logical (0.200) | EDMD on a non-normal linear benchmark (eigenvalues 0.9, 0.7): best-match eigenvalue error **0.0 at dictionary degrees 1, 2, 3** — degree 1 is exact by construction (the control); richer dictionaries keep the true spectrum and add spurious eigenvalues around it, i.e. on linear benchmarks the learning difficulty lives in eigenvector conditioning, not eigenvalue location. | 0.5 |
| GT-33 KLS | logical (0.200) | thin-shell width of the isotropic cube (Monte Carlo, 40k samples): width × √n = **0.892, 0.899, 0.894, 0.893, 0.891** at n = 2, 5, 10, 20, 40 — flat in n, the O(1) thin-shell behaviour the post-2020 KLS picture predicts, at sampling resolution. | 0.5 |
| R5 persistence (bench) | machiavellian (0.350) | own ℤ/2 Rips persistence implemented from scratch (standard reduction, no GUDHI). **Circle control passed — after two reporting bugs were caught by it:** v1 filtered H1 by the wrong dimension (empty list), v2 reported only finite bars (the loop's bar is *infinite* under the 1.2 edge cap — it dies only at ~√3). Final: exactly **one infinite H1 bar**, born at edge 0.595, zero long finite H1 bars. The evaluator now exists in-house for the multiparameter programme. | 0.5 |

Gate ledger: 3/6 on target — the logical posture under-declared
three more Tier B landings (F3, E3, GT-33), completing the cycle's
cleanest calibration pattern (see the recap): on Tier B, logical is
0-for-8, machiavellian is calibrated, conservative is exact by
construction on re-documentation grades.
