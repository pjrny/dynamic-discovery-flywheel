# NB-5 — M7 pilot: e-graph rule synthesis over binomial-coefficient identities

**Batch:** NB-5 · **Date:** 2026-12-09 · **Cost class:** S · **External spend:** $0
**Script:** `harness/nb5_m7_pilot.py` (full run, 250.8 s wall) ·
**Analysis:** `harness/nb5_m7_analysis.py` (reads the pilot run's outputs only) ·
**Detail:** `state/nb-fragments/nb5-rules.json` (all 9,076 kept rules, all
false/unscored candidates) · **Ledger rows:**
`state/nb-fragments/nb5-results.jsonl`, `state/nb-fragments/nb5-cost.csv`

**Reading: FLAT · q = 0.5 · w = 2.** No PEAKING flag or confirmation, no
non-FLAT reading, no blocker. This is the first exercise of method M7
(e-graph rule synthesis, `methods/M7.md`): it works as specified — it
synthesises a large, exactly-verified rewrite library — and its yield is
calibration + infrastructure, as the NB design expected. Nothing here is
new mathematics, and nothing is promoted anywhere: no Lean output of any
kind (egg/Enumo/CCLemma have no Lean integration; the corpus's "locks
under Lean 4 nodes" claim is rejected per the M7 card), no G3, no M6,
no Left to Solve interaction.

## Family chosen, and why

**Pool anchor: EX-08** (OEIS conjectures, Tier B; Quick Sweep verdict PARK,
q = 0.25, "finite verification per selected OEIS entry (evaluator built at
intake)"). The concrete sub-family exercised is **binomial-coefficient
identities** — the generating-function identity family par excellence
(coefficients of (1+x)^n; OEIS A007318, Pascal's triangle). Reasons:

1. Exactly checkable in exact integer arithmetic (Python ints, no floats,
   no tolerances) — the "exact evaluator" is unambiguous.
2. Known-true and known-false controls exist, so meta-metric §2
   (controls first) can be honoured before any live candidate is trusted.
3. The term language is small enough for genuine Enumo-style enumeration +
   cvec (characteristic-vector) candidate generation at S cost.
4. It is the intake-style selection EX-08's sweep mode calls for, without
   re-scoring EX-08 itself (no-redo rule; EX-08 PARK stands). FIN-34 was
   QS-KILLed as "per-conjecture intake required, none selected" — this
   pilot is that intake pattern, executed for one concrete family.

**Conventions (stated, because they decide what counts as verified).**
Binomial coefficient under the generalised (polynomial-extension)
convention: C(a,b) = a(a−1)…(a−b+1)/b! for integer b ≥ 0 (an integer for
all integer a), 0 for b < 0. It agrees with the counting convention on
0 ≤ b ≤ a, and it makes Pascal's rule hold at n = 0 too (C(−1,0) = 1),
so no boundary artifact can masquerade as a false candidate. Term
language: variables n, k; constants 0–3; atoms 2^n, 2^k; ops +, −, *;
C(·,·); sums S_n(body) = Σ_{j=0}^{n} body(n,j,k) and S_k(body) =
Σ_{j=0}^{k} body(n,j,k). Base terms size ≤ 5, sum bodies size ≤ 5
(size = node count; binomial arguments capped at size 3).

**Verification tiers.** Every candidate pair is checked on a held-out
exact grid (n = 0..40, k = 0..n+1, 902 points). Pairs passing that are
additionally given the polynomial-identity proof where the structural
degree bound is finite (no 2^n/2^k atoms, no n-dependent binomial
second argument): agreement at D+1 points proves the identity for all
n at each k = 0..12 (**POLY** tier, 3,290 kept rules). Pairs where the
bound does not apply are **GRID**-verified (5,786 kept rules): exact on
the stated 902-point grid, no wider claim. A pair whose term exceeds
the overflow guard on the held-out grid is **UNSCORED** — never counted
as false (see Correction below).

## Controls first (meta-metric §2)

14/14 passed — the live phase ran only because all of these passed.

| Control | Expected | Got | Tier / detail |
|---|---|---|---|
| T1 Pascal: C(n,k) = C(n−1,k) + C(n−1,k−1) | ACCEPT | ACCEPT | POLY |
| T2 Symmetry: C(n,k) = C(n,n−k) | ACCEPT | ACCEPT | GRID (2nd arg depends on n) |
| T3 C(n,0) = 1 | ACCEPT | ACCEPT | POLY |
| T4 Hockey-stick: Σ_j C(j,k) = C(n+1,k+1) | ACCEPT | ACCEPT | POLY |
| T5 Binomial theorem: Σ_j C(n,j) = 2^n | ACCEPT | ACCEPT | GRID (2^n atom) |
| T6 Sum of squares: Σ_j C(n,j)² = C(2n,n) | ACCEPT | ACCEPT | GRID |
| T7 Absorption: k·C(n,k) = n·C(n−1,k−1) | ACCEPT | ACCEPT | POLY |
| F1 C(n,k) = C(n,k+1) | REJECT | REJECT | mismatch n=0,k=0 |
| F2 Σ_j C(n,j) = 2^k | REJECT | REJECT | mismatch n=0,k=1 |
| F3 C(n,k) = C(n+1,k) | REJECT | REJECT | mismatch n=0,k=1 |
| F4 Hockey-stick off-by-one: Σ_j C(j,k) = C(n,k+1) | REJECT | REJECT | mismatch n=0,k=0 |
| F5 Wrong absorption: k·C(n,k) = C(n,k−1) | REJECT | REJECT | mismatch n=0,k=1 |
| F6 C(n,k)² = C(2n,2k) | REJECT | REJECT | mismatch n=2,k=1 |
| S1 C(n,8) = 0 (cvec-collision stress) | REJECT | REJECT | mismatch n=8,k=0 |

S1 is the guard test: C(n,8) = 0 holds on the whole 44-point cvec grid
(n ≤ 7) and is false beyond it. The verifier rejects it at n = 8 — the
held-out grid, not the cvec grid, is what disposes of candidates.

## Live run (Enumo-style: enumerate → cvec → verify → minimise)

| Step | Count |
|---|---|
| Terms enumerated | 37,546 (9,808 base + 27,738 sum terms); 28 overflow-skipped at cvec stage |
| cvec groups (grid n = 0..7, k = 0..n+1, 44 points) | 11,143 total; 2,855 multi-term |
| Candidate pairs proposed | 27,470 (group cap 10 smallest terms/group dropped 16,811 terms; 11,835 distinct terms in pairs) |
| **Verified** | **27,183** |
| **False candidates (mismatch on held-out grid)** | **0** |
| Unscored (overflow guard) | 287 (1.04% of proposed) |
| **False-candidate rate** | **0 / 27,470 proposed = 0.0000; 0 / 27,183 scored = 0.0000** |
| Minimised rule set (spanning forest) | 9,076 kept (7,790 binomial-content, 1,286 algebraic); 18,107 dropped as transitivity-redundant |
| Kept-rule tiers | POLY 3,290 / GRID 5,786 |

**Detector-precision reading (meta-metric §2): precision 1.000 on scored
pairs (27,183/27,183), with 1.04% unscored.** Zero live pairs were
refuted by mismatch: in this language, any two terms agreeing on the
44-point cvec grid either genuinely agree on the 902-point held-out grid
or overflow the guard. The controls prove the verifier does reject false
identities (6/6 known-false + the S1 stress pair), so the 0 is a property
of this language + grid, not of a permissive verifier — the 44-point
grid overdetermines these functions (for fixed k, both sides are
polynomials in n of degree ≤ 12, so 8 points in n would already suffice
for most pairs).

## What the rule set actually contains (honest characterisation)

The 9,076 kept rules are overwhelmingly generated by a handful of seed
facts propagated through the term constructors — C(x,1) = x,
C(x,0) = 1, Σ_j 1 = n+1, the binomial theorem, symmetry — rather than
9,076 independent discoveries. Classification of kept rules by the
shared function's dependence on the cvec grid: constant 145, n-only
2,257, k-only 2,264, both 4,410. Rules involving a sum: 6,753.
Representative kept rules (all verified; full list in `nb5-rules.json`):

- `[GRID] 2^n = sum_{j=0}^{n} C(n, j)` — the binomial theorem (control T5, rediscovered)
- `[GRID] C(n, k) = C(n, (n - k))` — symmetry (control T2, rediscovered)
- `[POLY] n = C(n, 1)`, `[POLY] k = C(k, 1)`, `[POLY] (k * n) = C((k * n), 1)`
- `[POLY] sum_{j=0}^{n} 1 = (1 + n)`, `[POLY] sum_{j=0}^{k} 1 = (1 + k)`
- `[POLY] 1 = C(k, 0)`, `[POLY] 1 = C(0, 0)` — the C(·,0) = 1 family
- `[GRID] sum_{j=0}^{n} C(n, (j + j)) = sum_{j=0}^{n} C((n - 1), j)` — a genuine (if minor) sum identity

**Control recall (live rediscovery):** of the 7 known-true controls, 3
are expressible in the size-≤5 language (T2, T3, T5); 2 of those appear
literally in the minimised set (T2, T5). T3 (C(n,0) = 1) is verified by
the control run but was **not** rediscovered live: its cvec group (the
constant-1 function) holds more than 10 terms and the group cap kept
smaller ones — C(n,0) never entered a pair. The kept set still contains
`1 = C(k, 0)`, the same rule shape with k in place of n. The other 4
controls (T1, T4, T6, T7) are not expressible at size ≤ 5 (their
right-hand sides have size 7–11) — a language-coverage limitation,
recorded, not a method failure. Raising the size cap is a later
calibration decision, not taken here.

**Unscored 287:** pairs where a term exceeds the overflow guard on the
held-out grid — all of the shape C(2^n, 2^k) and its variants, where the
generalised binomial's falling product reaches ~10^2000-scale values.
Unscored, not verified, not false; listed in `nb5-rules.json` under
`unscored_list`.

## Correction (caught by the analysis pass, fixed by re-run)

The pilot's **first run** (MAXV = 10^400) bucketed 916 overflow pairs as
**false candidates** (reported rate 3.34%). That was wrong: overflow
means "could not evaluate", not "refuted". The script was corrected
(MAXV = 10^2000, which covers the language's worst values at n ≤ 40,
~10^1330, plus a separate UNSCORED bucket) and **re-run in full**; every
number in this artefact comes from the corrected re-run (250.8 s wall).
The first run's outputs were overwritten, not preserved — the artefact
reports the run of record only. A second, smaller correction: the
analysis script's first version swapped the n-only/k-only labels; fixed
before the numbers above were taken.

## Governance notes

- Family assumptions: none promoted, none used. ALG-family assumption
  promotion needs n = 10 scored entries at 100% consistency; this pilot
  scores one batch (NB-5) on a sub-family, not the family register.
- Predictor–actor scoring: no prediction was pre-registered for this
  pilot (first exercise of a new method); nothing to score.
- Verdict label: no pool entry was re-scored; EX-08 PARK stands. The
  "verified rule set" is method output (an evaluator-side rewrite
  library), not a verdict on any pool entry.
- Dwell: the language is saturated at this size — further gates at
  size ≤ 5 would re-derive the same forest. The next step, if
  authorised, is a size-cap increase (which re-opens T1/T4/T6/T7
  expressibility) or a second identity family, not more runs at size 5.
- Freeze rule: no PEAKING reading arose; nothing in this run is a
  signal inside 10⁻³ with non-triviality. The work ran to completion.

## Spend

$0 external. One agent session; local stdlib Python only (exact integer
arithmetic; the `math.comb` fast path where 0 ≤ b ≤ a, falling product
otherwise). Wall time 250.8 s for the pilot script, ~2.5 s for the
analysis script. Cost row in `state/nb-fragments/nb5-cost.csv`.
