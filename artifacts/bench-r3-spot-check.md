# R3-A1 — Data Shapley certificate spot check (W3-B3, bench — unscored)

**Protocol:** K3-P2's engine shape, predicate swapped: enumerate a
family of set systems exactly, test a property predicate on every
instance. Here: N = 4 data points, sets A_i drawn from a fixed
8-member family of subsets of a 5-element universe — all **4,096**
instances enumerated. Utility = coverage, v(S) = |∪_{i∈S} A_i|.
Predicate: the additive-certificate identity — exact Shapley values
(24-permutation enumeration) equal the sum of per-element coverage
games' Shapley values, in exact rational arithmetic (`Fraction`
throughout; the check is an equality of rationals, not a tolerance).
Code: `artifacts/datasets/bench_r1_r3_spots.py`. Cost S, $0 external.

## Result

**Certificate verified exactly on 4,096 / 4,096 instances** (and the
efficiency identity Σφᵢ = v(N) on all of them). No failures, no
near-misses — equalities of rationals do not have near-misses.

**Predicate discrimination (structural control):** the certificate
form exists only inside the coverage class — a non-monotone utility
(e.g. parity, v(S) = |S| mod 2) admits no per-element coverage
decomposition at all, since every coverage game is monotone. The
predicate therefore separates classes by construction; A2's job (in
the funnel doc) is to find where it *stops* separating cleanly
(weighted coverage, coverage-plus-threshold hybrids).

## Reading

This is the dichotomy's easy side behaving exactly as the dichotomy
predicts — the expected result, at spot scale, with the K3 engine
unmodified in shape. The transfer the W2 spot check predicted is
real: same enumeration skeleton, different predicate, exact verdicts.
The dichotomy's hard side (classes where no polynomial certificate
exists) is untouched — that is the proof target, and it stays a
promotion-gated item.

**Flag check:** calibration-grade; no promotion-worthy reading.
Bench stays dormant. Unscored (no pre-registered bench rubric; no
belief update).
