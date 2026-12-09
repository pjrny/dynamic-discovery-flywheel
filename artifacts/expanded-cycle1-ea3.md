# EC1 batch EA-3 — Tier A batch 3 (remaining finite shadows)

Script: `artifacts/datasets/ec_ea3.py` · Data: `artifacts/datasets/ec-ea3.json`
Postures declared in the script header before any run. All controls
passed before readings were taken: Reyssat abc quality 1.62991 ✓,
Fortunate numbers (3,5,7,13,23,17,19) ✓, Collatz max stopping time
(837799, 524) ✓, maximal prime gaps 114 / 154 ✓.

> **CORRECTION (EA-3-CORR, 2026-12-08, same cycle).** The first
> version of this artefact (commit 1152940) was written from a
> pre-compaction run whose script version differed from the one
> committed; a full verified re-run of the committed script changed
> four numbers, and one claim is withdrawn:
> - **NT-30:** composite runs checked = **17,983** (range ≤ 2·10⁵),
>   not 9,591. Failures 0 either way.
> - **NT-41:** the "exactly one preimage" count is **0**, not 0 with
>   a caveat — the delivered run's slice φ[2:] had made m = 1 look
>   unique (φ(1) = 1 excluded); with n = 1 included its multiplicity
>   is 2 and no value ≤ 10⁵ has a unique preimage in range. Values
>   not in the image: **79,746** (not 31,214).
> - **FIN-35:** the maximal gap 114 below 10⁶ sits at **492113**
>   (not 142303).
> - **FIN-05: the extremal colouring claim is WITHDRAWN.** The
>   verified runs do not reproduce it: the batch SA stalled at 83
>   violated APs; a standalone numpy min-conflicts solver
>   (`artifacts/datasets/ec_fin05_solver.py`) reached exactly **1
>   violated AP out of 3,885** on two seeds but never 0. The
>   colouring is not certified by this cycle. **q revised 0.5 →
>   0.25**, and the machiavellian gate (declared 0.550) becomes the
>   cycle's first overconfidence miss (off target). The FIN-05 lines
>   in `pool/results.jsonl` and `state/gate-ledger.csv` were edited
>   in place under this correction (documented here and in the
>   commit, rather than double-counted by an appended line).

| entry | posture (declared) | result | q |
|---|---|---|---|
| NT-23 abc | machiavellian (0.550) | Quality census over pairwise-coprime triples with c ≤ 5000 (rad via SPF sieve; pairwise coprimality makes rad(abc) = rad(a)rad(b)rad(c) exact). Top: **1 + 4374 = 4375, quality 1.5679** (4374 = 2·3⁷, 4375 = 5⁴·7, rad = 210). Computed table, not a playback. | 0.5 |
| NT-28 Lemoine | conservative (0.250) | every odd n in [7, 99999] is 2p + q with p, q prime — zero failures. Re-verification. | 0.25 |
| NT-29 Fortune | logical (0.350) | Fortunate numbers for the first seven primorials recomputed: (3,5,7,13,23,17,19), matching the known sequence exactly. Re-documentation grade. | 0.25 |
| NT-30 Grimm | logical (0.300) | all 17,983 maximal composite runs ≤ 2·10⁵ admit a distinct-prime-divisor assignment (Kuhn matching per run) — zero failures. | 0.5 |
| NT-31 Gilbreath | conservative (0.250) | first 8,000 primes, 4,000 iterated-difference rows: every row's first element is 1. Re-verification. | 0.25 |
| NT-39 Collatz | conservative (0.200) | every n ≤ 10⁶ reaches 1 (memoised stopping times; control (837799, 524) matched). Literature scale ~2⁶⁸ — re-documentation. | 0.25 |
| NT-41 Carmichael | logical (0.350) | totient preimage census, n ≤ 2·10⁶: **zero** values m ≤ 10⁵ have exactly one preimage in range (the conjecture's forbidden multiplicity); 79,746 values ≤ 10⁵ are not in φ's image at this range. Finite shadow — a unique preimage above 2·10⁶ would be missed; literature verification is far beyond this range. | 0.5 |
| FIN-01 Ramsey | conservative (0.300) | family control: the Paley-17 2-colouring of K₁₇ has **zero** monochromatic K₄ (certifies R(4,4) ≥ 18; known = 18). The entry's own target R(5,5) ∈ [43,48] is SAT-scale — desk status only at S cost. | 0.25 |
| FIN-05 van der Waerden | machiavellian (0.550) | **near-miss only (corrected):** local search reaches 1 violated AP out of 3,885 but does not certify an extremal colouring of [1..177] at this cycle's budget. W(2,7)/W(2,8) remain SAT-scale desk entries. | 0.25 |
| FIN-35 prime gaps | logical (0.400) | maximal gaps: 114 below 10⁶ (at 492113), 154 below 10⁷ (at 4652353) — controls match; full first-occurrence table for even gaps ≤ 154 in the data file. | 0.5 |
| LV-07 prime-gap watch | logical (0.400) | same computation as FIN-35 (one evaluator, two entries — reuse logged): values match the maintained prime-gap tables at this scale. | 0.5 |

Gate ledger: 10/11 on target after correction (FIN-05 the miss, overconfident direction). Tier A is now fully swept: 25 of 28
entries scored (the remaining 3 — K2-P3, K3-P1, K5-P1 — are incumbent
paths handled by their own batches this cycle).
