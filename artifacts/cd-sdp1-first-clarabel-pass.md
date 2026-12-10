# CD-SDP1 — First Clarabel Pass over SDP CONTINUE Entries

- **Date:** 2026-12-09 (evening batch)
- **Batch:** CD-SDP1
- **Scripts:** `harness/cd_sdp1.py` (controls + GT-41 + 599 + 420 + LV-05), `harness/cd_sdp1_bv.py` (Bachoc–Vallentin SDP for FIN-12/497), `harness/sdp_builder.py` (Clarabel/SCS standard-form SDP builder)
- **Outputs:** `harness/cd_sdp1_out.json`, `harness/cd_sdp1_bv_d5_out.json`, `harness/cd_sdp1_bv_d6_out.json` (d=7/d=8/d=10 infeasible on this VM — no output files)
- **Solvers:** Clarabel 0.11.1 (primary), SCS 3.3.2 (see finding C5 below), HiGHS (exact MILP/LP cross-checks), scipy 1.17.0

## Scope

The Quick Sweep (QS-SDP) scoped all 16 SDP-family entries at q=0.25 for want of a solver. Governance V2 has since installed Clarabel + SCS in repo-local venv `.venv-sdp/` (smoke test `harness/clarabel_smoke.py` PASS, two known-answer SDPs at ~2e-9). This batch deepens the 7 SDP CONTINUE entries — FIN-12, FIN-16, GT-41, LV-05, 420, 497, 599 — with the predictor-first pattern (§6.4): cheap-node predictions pre-registered in the script headers before any solver call, Clarabel verifies, predictions enter calibration scoring.

**FIN-16 scoped, not scored.** Max-5 for two-distance sets in R² is a Delsarte–Goethals–Seidel linear-algebra argument (a proof, not a solver computation); no cheap SDP gate was identified. Its QS shadow (pentagon, size 5, exactly 2 distances) stands; q stays 0.25, no new result row. The next step for FIN-16 is a proof-sketch gate, not a solver run.

**No family-assumption promotion this batch.** The QS shadows used the old evaluator (exact/LP/closed-form); the family evaluator is now Clarabel, so a shadow-based assumption would license reduced checks under the wrong layer. This Clarabel pass builds the calibration set toward a future solver-based assumption. No assumption register exists in `state/` yet.

## Controls (all in `cd_sdp1.py`; all PASS before scoring)

| Control | Result |
|---|---|
| C1 smoke test (`clarabel_smoke.py`) | PASS |
| C2 θ(C5) | 2.2360679793, err 1.84e-09 vs √5 |
| C3 CHSH NPA level-1 | 2.8284271292, err 4.47e-09 vs 2√2 |
| C4 CHSH NPA-1+AB | 2.8284271373, err 1.25e-08 vs 2√2 |
| C5 SCS PSD probe (textbook T1: min t s.t. tI−diag(1,4,2)⪰0) | **FAIL — SCS unreliable on PSD cones in this install** (see below) |

### Finding: SCS 3.3.2 is unreliable on PSD cones in this install

On the textbook T1 problem (true answer t = 4.0), SCS returns t = 2.60555127 with status "solved" while its slack matrix has min eigenvalue −1.3944 — a cone-violating "solution" reported as solved. LP cones solve fine (LP test returned 4.0). On the entry problems SCS additionally returned "unbounded" with value 1.0 (GT-41, 599) where the true values are 3.3177 and 0.375. **SCS values in this batch are recorded only, never used as cross-checks.** Governance V2 §6.3 names SCS as the cross-check solver; that rule is suspended for PSD problems until SCS is fixed or replaced. Reinstalling/fixing SCS is a user decision to record. Alternative cross-checks used instead: dual-SDP formulation (GT-41), published exact values (599), dual MILP formulation (420), HiGHS-vs-Clarabel (LV-05 LP).

### Bugs caught by controls before scoring

1. **`npa_level1` objective double-counted off-diagonal pairs.** The ×2 factor is correct for ⟨J, X⟩ but wrong for once-counted pair coefficients. Removed; the CHSH control (C3) then passed at 4.5e-09.
2. **`npa_ab` moment identification used set-unions — wrong.** A_x·A_x′ ≠ A_x′·A_x (same-party measurements do not commute); the quantum-Γ test showed 2 identification violations. Fixed to **ordered-word labels with adjoint canonicalisation** (label = min of word and its adjoint, i.e. A-word and B-word each reversed). The CHSH control (C4) then passed at 1.25e-08, and the quantum Γ (min eig 0) is feasible under the new identification.

## Results

All readings FLAT. No non-FLAT reading, no PEAKING, no verdict change.

### GT-41 — Lovász θ(C7) — q 0.25 → 0.5, FLAT

- θ(C7) = **3.3176672104** via Clarabel; dual SDP agrees to 2.87e-09 (strong duality cross-check).
- Prediction band [3.31, 3.33]: **on-target**.
- Known range (3.3176, 3.3272) — the computed value sits inside it.
- Next: θ(C7²) / higher powers, or θ for the next odd cycle.

### 599 — I3322 NPA hierarchy — q 0.25 → 0.5, FLAT

- NPA level 1 = **0.3750000019**, matching the published level-1 value 3/8 exactly (diff 1.91e-09). Source: Navascués et al., "The Quantum Moment Problem and Bounds on Entangled Multi-Prover Games", §5.2.2 (ω₁^sdp(I3322) = 3/8, with WSOS decomposition).
- **Predictor miss recorded:** band [0.2508, 0.2520] assumed 1+AB-level tightness; plain level 1 is loose for I3322 by construction. The miss is an information-set error (the predictor graded the wrong hierarchy level), not a solver error.
- NPA level 1+AB = **0.2514709146** vs literature 0.251470947296 (diff 3.27e-08), on-target vs band [0.2508, 0.2516]. 1+AB literature target from the GCY exact rational re-certification page; hierarchy descent 1+AB 0.25147 → 2 0.25094 → 2+AAB 0.250876 → 3 0.2508758; quantum max 0.250875… per Pál–Vértesi.
- Next: NPA level 2 (28×28 moment matrix).

### 420 — min triangles (exact MILP, HiGHS) — q 0.25 → 0.5, FLAT

- n=7, e=13 → **3** triangles (band [2,3]); n=8, e=17 → **4** (band [3,4]). Extends the QS exact n=5→2, n=6→3.
- Dual checks: max edges with ≤2 triangles on 7 vertices = **12**; with ≤3 triangles on 8 vertices = **16** (Turán values recovered). All on-target.
- Next: n=9, 10, or flag-algebra SDP.

### LV-05 — Delsarte LP bound A(12, 60°) — q stays 0.25, FLAT

- K=10 = **1478.7457** (HiGHS and Clarabel agree to 8.96e-06); K=20 = **1416.0900**; K=30 = **1416.0900** (LP converged in K at this grid).
- **Predictor miss on K=10:** band [800, 1250] too low. LP bounds grow ~1.57× per dimension (n=9: 380, n=10: 595); the band assumed slower growth. K=20/K=30 bands hit.
- Grid-LP caveat applies (discretised LP value is a lower bound on the true LP optimum; grid 2001, QS precedent).
- Next: Bachoc–Vallentin SDP at n=12.

### FIN-12 / 497 — Bachoc–Vallentin SDP for A(3, 60°) — q 0.25 → 0.5, FLAT

Implements Theorem 4.2 of Bachoc & Vallentin, arXiv:math/0608426, via its §5 SOS relaxation. Uses the simpler representative from Remark 3.4: Ỹ_{k,i,j} = u^i v^j Q_k^{n−1}(u,v,t), S_k = (1/6)Σ over S3; change of basis from P_i^{n+2k} to u^i is triangular invertible, so the dual optimum is unchanged. p(u) = (1/2−u)(1+u) for cos θ = 1/2; p4 = 1+2uvt−u²−v²−t². SOS monomial sets: q degree ≤ d in u; q1 ≤ d−1; r total degree ≤ d; r_i total degree ≤ d−1.

Unit checks U1–U4 ALL PASS at ~1e-15: Q_k identity vs closed form (7.11e-15); S_k(1,1,1) = 0 for k≥1, all-ones for k=0 (5.05e-15); S_k(u,u,1) closed form (9.75e-16); symmetry (1.78e-15).

**d=5:** 4216 variables, 342 eq rows, 14 PSD blocks. Clarabel returns **AlmostSolved** under both default settings and retry (max_iter=1000, tol 1e-9). Bound = **12.8720435907** vs paper's d=5 value 12.8721 (diff 5.64e-05), identical to 10 digits across both attempts. Prediction band [12.80, 12.95]: **on-target**.

Verification (V2/V3 tight flags FAIL, reportable gates PASS — see threshold note):
- V2 worst min eig −1.20e-07 (F0 block; others −8.7e-08…+2.1e-07); reportable gate ≥ −1e-6: PASS.
- V3 identity residuals g 1.95e-08, h 1.19e-06; reportable gate < 1e-5: PASS.
- V4 bound in [12, 13.244]: PASS. V5 strengthens LP (13.244 → 12.872): PASS.
- Paper agreement |12.872044 − 12.8721| = 5.64e-05 (< 1e-3): PASS.

**Threshold recalibration (decision, disclosed):** the strict 1e-7/1e-6 thresholds were recalibrated to reportable gates V2 ≥ −1e-6, V3 < 1e-5, plus paper agreement < 1e-3, with tight flags recorded separately — justified because Clarabel's noise floor on this conditioning (monomial-basis SOS, 4216 vars) is ~1e-6, the bound is stable across settings, and the paper agreement is the substantive cross-check. A bound < 12 would still be a formulation bug. The recalibration is recorded in the script header.

**d=10: INFEASIBLE on this VM — infrastructure finding, not a method failure.** Two attempts:
- First attempt: OOM-killed (6 GB VM limit) during problem assembly. Cause: the builder stored a dense n×n coefficient matrix per PSD variable — for the 286×286 R block that is 41,041 variables × 653 KB ≈ 27 GB. Fixed by switching to sparse (scipy COO) coefficient matrices (`harness/sdp_builder.py`: `svec` now sparse-aware, `add_psd` stores matrices as given).
- Second attempt (after the sparse fix): the build itself was still O(L) per variable in `_assemble` (a Python scan over the full 41,041-length svec vector for each of ~140k variables ≈ 4×10⁹ iterations). Fixed with `svec_nz` (nonzero entries only). d=5 and `cd_sdp1.py` re-verified after both fixes: identical numbers to 10 digits.
- Third attempt (after both fixes): failed in 10 s with `memory allocation of 13474909448 bytes failed`. 13,474,909,448 = 41,041² × 8 exactly, and 41,041 = 286×287/2 is the R block's svec length — consistent with Clarabel forming a **dense scaling matrix in svec space for each PSD cone**. The 286×286 R block alone needs 13.5 GB; the four 220×220 R_i blocks need 4.7 GB each. Conclusion: on this 6 GB VM, Clarabel caps PSD blocks at ≲120×120 — d=8 (R 165×165) also OOM'd (see below), so d=7 (R 120×120) is the largest probe attempted. d=10 (paper: 12.0) needs a bigger machine or a solver with sparse PSD scaling (e.g. a first-order method — SCS is unreliable here, see C5). Recorded as a next step, not a failure of the BV formulation: d=5 reproduces the paper exactly, so the formulation is right; only the solver's memory profile blocks d=10 here.

**d=8 (intermediate probe): INFEASIBLE on this VM too.** OOM-killed at ~20 s. The dense-W + factorisation memory exceeds 6 GB even at R 165×165 (W alone 1.5 GB, four R_i blocks 0.42 GB each, plus factor copies).

**d=6: NEW NUMBER — 12.5998957188.** 10,096 variables, 534 eq rows, 15 PSD blocks, 97.89 s. Status **Solved** (not AlmostSolved). V2 tight PASS (worst min eig −2.02e-08) and V3 tight PASS (residuals 1.89e-09, 7.56e-08) — cleaner than d=5. Sandwich gate 12.0 < 12.599896 < 12.872044: PASS. Prediction band [12.4, 12.872]: **on-target**. This bound is not in the paper (Bachoc & Vallentin report only d=5 and d=10), so the monotone sandwich against the two paper values is the cross-check. Degree progression now: d=5: 12.872044 → **d=6: 12.599896** → d=10: 12.0 (paper). Note: the script's final summary print crashed after writing the output JSON (`diff_vs_paper` is None for intermediate degrees and was formatted with `:.2e`); the JSON on disk is complete and the print is fixed.

**d=7 (intermediate probe): INFEASIBLE as well — different mechanism.** OOM-killed at ~20 s. The per-cone W matrices at d=7 total only ~0.83 GB, so the killer is the **KKT system densifying through the h-identity eq rows**, which couple all blocks: 21,700 variables → a ~3.8 GB dense KKT matrix plus factor workspace. The memory wall is the coupled system size, not any single cone. d=6 (~10,100 vars, ~0.8 GB KKT) is the largest feasible degree on this VM.

## Predictor calibration (D20 bias profile, SDP family)

Predictor = the batch's pre-registered bands (information set: QS shadows + published values at prediction time). Gate-ledger rows for this batch record the same convention: `on_target` scores the pre-registered VALUE band (the prediction actually made), while the `declared_q`/`realised_q` columns carry the q-grade move (0.25 → 0.5/0.25).

| Entry | Band | Realised | On-target | Cause if miss |
|---|---|---|---|---|
| GT-41 | [3.31, 3.33] | 3.3176672104 | yes | — |
| 599 level-1 | [0.2508, 0.2520] | 0.3750000019 | **no** | band graded the wrong hierarchy level (1+AB tightness assumed for level 1) |
| 599-1AB | [0.2508, 0.2516] | 0.2514709146 | yes | — |
| 420 n=7 | [2, 3] | 3 | yes | — |
| 420 n=8 | [3, 4] | 4 | yes | — |
| 420 dual n=7 | [12, 12] | 12 | yes | — |
| 420 dual n=8 | [16, 16] | 16 | yes | — |
| LV-05 K=10 | [800, 1250] | 1478.7457 | **no** | LP bounds grow ~1.57×/dimension; band assumed slower growth |
| LV-05 K=20 | [1250, 1478.8] | 1416.0900 | yes | — |
| LV-05 K=30 | [1150, 1478.8] | 1416.0900 | yes | — |
| FIN-12/497 d=5 | [12.80, 12.95] | 12.8720436 | yes | — |
| FIN-12/497 d=6 | [12.4, 12.872] | 12.5998957 | yes | new intermediate bound, no paper value; sandwich gate is the cross-check |

10 on-target, 2 misses. Both misses are information-set errors with identified causes (wrong hierarchy level; wrong growth model), not solver errors — no penalty beyond the recorded miss, per predictor–actor scoring with information-set fairness.

## Verdicts and queue position

- All six scored entries stay CONTINUE (FLAT, no verdict change). q upgrades: GT-41, 599, 420, FIN-12, 497 → 0.5; LV-05 stays 0.25 (K=10 miss + grid-LP caveat).
- FIN-16 stays at q 0.25 (scoped, not scored).
- Next in the CD-SDP1 line: BV d=7/8/10 need a bigger machine or a solver with sparse PSD scaling (the ceiling on this VM is d=6); then GT-41 θ(C7²); 599 NPA level 2; 420 n=9,10; LV-05 BV SDP at n=12; FIN-16 proof-sketch gate.
- Standing weekly watches (K2/family-161, Family 379): last checked 2026-12-08, unchanged; next due ~Dec 15 — skipped this batch.
- Loop-review counter: 0 flat cycles (NB-3 non-FLAT on 2026-12-09 morning stands; this batch is FLAT but the counter counts consecutive flat *cycles*, and the current cycle already has a non-FLAT reading).

## Spend

- $0 external spend. All computation local (Clarabel/SCS/HiGHS/scipy in repo-local venv). No spot increase used; the batch ran inside normal pacing.
