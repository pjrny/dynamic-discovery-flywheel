# QS-SMALL — Quick Sweep Phase 2: small families combined (DP 5, GRAPHON 5, TDA 1, QEC 3, OTHER 3 = 17)

Script: `artifacts/datasets/qs_small.py` (stdlib only; patterns reused from
`k4_eval.py`, `k2_detector_fix_w4.py`, `ec_eb5.py`, `ec_eb6.py`) · Scores:
`pool/qs-results/qs-small.jsonl` · Verdicts: `pool/qs-results/qs-small-verdicts.jsonl`

**Pre-registered protocol (recorded before runs):** (1) evaluators = in-repo
assets first, new code stdlib-only in `qs_small.py`; OTHER entries run the
smallest honest exact check their `sweep_mode` describes or score q=0 with the
reason. (2) Controls first per family; a failed control BLOCKs its family only.
(3) G0, smallest meaningful parameters, ~15 s/entry cap, witness-first.
(4) EC1 scoring format, q rubric 0.5 full / 0.25 partial / 0 not executable,
prior_mean from `pool/beliefs.toml` else PRIORS in `harness/pool_updater.py`.
(5) EBBI second looks ≤20% of newly scored, max-uncertainty, Beta-quantile
prune γ=2.5%. Exclusions: incumbents K1–K5/R1–R5 → INCUMBENT-SKIP; entries in
`pool/results.jsonl` → PRIOR. $0, S-class, no G3, no Lean, no M6, no LtS.

## Controls (all PASS — no family BLOCKED)

| Family | Control | Result |
|---|---|---|
| DP | LRU/OPT ratio bound (k4_eval pattern, pages=3, k=2, all seqs len≤7) | worst ratio **1.500 ≤ 2** ✓ |
| GRAPHON | C4 proved-case frontier, detector v2 (k=3, 600 draws): frontier min at relstd≥0.15 must floor above CONFIRMED band 1.001; constant graphon R=1 at relstd 0 (below floor, not a signal) | min populated frontier **1.0043 > 1.001** ✓ (bins: 1.0092/1.0043/1.0066/1.0080/1.0240) |
| TDA | circle persistence (EC1 evaluator's own control; own GF(2) Rips reduction, 20 pts, cap 1.2) | exactly **1 infinite H1 bar** ✓ |
| QEC | [[5,1,3]] sanity from bench pattern: 15 single-qubit Paulis → distinct nonzero syndromes | **15/15** ✓ |

## Counts

17 entries: 5 INCUMBENT-SKIP (K2, K4, R1, R4, R5 — R4/R5 also in results.jsonl;
incumbent exclusion takes precedence), 4 PRIOR (B2, ERD-29, LV-08, LV-10),
**8 newly scored**. q distribution: 0.5 ×2, 0.25 ×4, 0 ×2. Verdicts on the 8:
CONTINUE ×2, PARK ×6. All 8 readings FLAT (non-FLAT list: **none** — no
peaking; nothing inside 1e-3 non-trivial with controls passing).

## Newly scored, per family

**DP** — ERD-21 (0.5, CONTINUE): exact Maker–Breaker triangle-game minimax —
K4: Breaker wins, agreeing with the Erdős–Selfridge criterion (Σ2^−|A| = 1/2 < 1);
K5: Maker wins, where the criterion is silent (Σ = 5/4). GT-43 (0.5, CONTINUE):
exact Ulam liar-game DP, e=1, n≤12: q = 3,5,5,6,6,6,6,7,7,7,7 for n=2…12.
410 (0.25, PARK): Held–Karp evaluator verified — L(K5) and L(K3,3) both
Hamiltonian as known; no 4-connected line-graph enumeration at G0.

**GRAPHON** — ERD-27 (0, PARK): not executed. The pool note and the EC1 EB-1
ruling gate this entry on the K2 branch trigger + a operator decision; neither has
fired, and the gate overrides the queue. Detector control passed regardless.

**QEC** — QI-06 (0.25, PARK): hashing-bound frontier for the depolarising
channel computed exactly (rate hits zero at p = 0.1893, the known value);
no degenerate-code construction at G0. 583 (0.25, PARK): GF(2) stabiliser
evaluator built and calibrated on known table entries ([[5,1,3]] exists;
[[4,1,3]] forbidden by the quantum Singleton bound, reproduced); no
bounds-only Grassl entry resolved at G0.

**OTHER** — GT-39 (0.25, PARK): Mahler volume product exact on known cases —
cube attains the conjectured minimum 4^n/n! (8 in 2D, the proved case; 32/3 in
3D), 2D ball π² ≈ 9.870 strictly above. NT-57 (0, PARK): not executable —
Vinogradov–Korobov explicit-estimate machinery is not buildable honestly as
an S-class stdlib check, and a records entry has no smaller exact shadow.

**TDA** — no non-incumbent entries (sole entry R5 is INCUMBENT-SKIP); control
run and passed so the family is not blocked.

## Corrections

- GT-43's first script draft asserted the volume bound is tight throughout;
  the DP itself refutes that — bound exceptions at **n = 3, 5, 9** (DP exceeds
  the bound by exactly 1), which is the known Spencer/Pelc exception pattern.
  Script note corrected and re-run before scoring; the exception pattern is
  the entry's real deliverable and is recorded in the verdict.
- No other corrections; no first-run numbers were scored and then revised.

## EBBI second looks (log)

Newly scored = 8 → ≤20% allows **1** second look (the ≥2-random-picks rule
cannot fit inside the cap: 2/8 = 25% > 20%, so no random picks this batch).
Max-uncertainty pick by prior Beta std: **583** (Beta(4,6), std 0.1477; next
GT-43 0.1382). Second look = independent implementation: brute force over all
105 Pauli errors of weight ≤2 — none commutes with all [[5,1,3]] generators,
confirming d≥3 by a code path independent of the syndrome count. Beta-quantile
prune γ=2.5%: prior 95% CI [0.137, 0.701], posterior Beta(4.5, 7.5) CI
[0.137, 0.652] — intervals overlap, **not pruned**; q=0.25 stands.

## Cost

S-class, $0 external. Wall time well under the per-entry cap throughout
(full script ≈0.2 s). Rows: `pool/qs-results/qs-small-cost.csv`.
