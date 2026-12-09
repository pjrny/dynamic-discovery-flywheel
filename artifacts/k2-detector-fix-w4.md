# K2 scan-detector fix (W4-B2) — detector v2: variance floor + control frontier

**Owed by:** W3-B4 (`artifacts/swap-probes-w3.md`), which documented
that the Week 3 scan's raw minimum (R = 1.0008, near-constant argmin,
relative std ≈ 0.11) was the statistic's variance floor, not a
PEAKING FLAG — a classification made by hand, via the proved-case C4
control. This batch makes that classification mechanical, so no
future K2-P1/P2 scan reading needs a human to re-derive it.
Code: `artifacts/datasets/k2_detector_fix_w4.py`; output:
`artifacts/datasets/k2-detector-fix-w4.json`. Cost S, $0, ~5 s.

## Detector v2

A draw W is a **FLAG CANDIDATE** iff all three hold:

- **(a) Non-triviality (variance floor):** relstd(W) = std/mean of
  entries ≥ τ₀ = 0.15 **[PARAM]**. (Episode hit: 0.093–0.11 →
  excluded. Genuine Week 2 argmin: 0.276 → passes. Constant graphon:
  0 → excluded.)
- **(b) Control dominance:** R_H(W) < 1 + ½·(F_C4(bin) − 1), where
  F_C4(bin) is the proved-case C4 control's frontier minimum (min R
  over calibration draws in W's relstd bin). The draw must be more
  extremal than the proved case ever gets at its own spread, by a
  half-excess margin **[PARAM]** — this is the H-specificity test.
- **(c) Band:** R_H(W) ≤ 1 + ε, ε = 10⁻² (FLAG tier) / 10⁻³
  (CONFIRMED tier).

The detector always emits the full R-vs-relstd frontier table for H
and the control with any verdict.

**Rejected calibration (logged, not used):** "smallest τ with zero
control draws in the FLAG band at relstd ≥ τ" gives τ* = 0.35 — it
excludes the genuine Week 2 argmin (0.276). Reason: at k = 3 the
proved control reaches R ≈ 1.001–1.005 at *every* spread level, so
spread alone cannot certify H-specificity; the frontier comparison
(b) is the load-bearing condition, the floor (a) only removes the
trivial direction.

## Verification (all five checks run 2026-12-08)

| # | Test | v2 verdict | Required |
|---|------|-----------|----------|
| 1 | Constant graphon (R = 1 exact, relstd 0) | BELOW-FLOOR | below-floor ✓ |
| 2 | Reconstructed Week 3 episode hit (R = 1.0002, relstd 0.093, entries 0.65–0.89) | BELOW-FLOOR | below-floor, not a flag ✓ |
| 3 | Holdout C4 scan, fresh seed, n = 2000, calibration frontier | FLAG-band candidates 1/2000; **CONFIRMED-band 0** | control correctly classified ✓ (see note) |
| 4 | Week 2 argmin (R = 1.0306, relstd 0.276) | no flag (control-dominated) | non-trivial shape, not flagged ✓ |
| 5 | Fresh H scan, n = 2000 | **0 candidates, both bands** | — |

**Before/after on the same fresh H scan:** detector v1 (bare min-R)
reports raw min R = 1.0049 — inside the FLAG band, a would-be false
flag of exactly the Week 3 kind. Detector v2 reports zero candidates.
On the Week 3 episode itself, v1 said 1.0008 (flag); v2 says
BELOW-FLOOR — mechanically reproducing the hand classification.

**Note on check 3:** the single FLAG-band holdout candidate (1/2000)
is advisory-tier leakage at the frontier's edge: under the standing
rules a FLAG buys one micro-probe and nothing more, and the
CONFIRMED tier — the only tier that moves the portfolio — is clean
(0/2000 on control, and the calibration frontier minimum over
relstd ≥ 0.15 bins is 1.0011 > 1.001). Frontier minima are extreme
statistics; a zero-leakage guarantee at the FLAG tier is not claimed.

**Frontier observation (context, not a signal):** in the calibration
scans, H's min-R frontier sits *above* the C4 control's in every
populated bin at relstd ≥ 0.10 (e.g. bin [0.25, 0.30): H 1.0435 vs
C4 1.0031) — at k = 3 uniform sampling, H looks uniformly less
extremal than a proved case at matched spread. Consistent with every
prior FLAT reading on K2's own work; unscored.
