# Method-swap probes (W3-B4) — are the Week 1–2 readings method artefacts?

**Scope (operator-approved, small):** two active paths, one cheap G0-grade
probe each with a *different* dossier method, verdict per probe:
reading robust / reading method-dependent. Not a redo of Weeks 1–2.
Code: `artifacts/datasets/swap_probes_w3.py`. Cost S, $0 external.

## Probe 1 — K2-P1 (M3 native): M1 evolutionary minimisation swaps in for random sampling

*Justification (one line):* P1's Week 2 number (min R = 1.031) came
from uniform random sampling — the weakest possible minimiser — so a
directed search is the obvious second method. This probe doubles as
P1's authorised micro-probe (spot-increase rule).

**Evaluator cross-check first:** my independent evaluator reproduces
Week 2's argmin at R = 1.0306 (exact agreement) and matches a
brute-force enumeration of t_H to 13 digits on three matrices. The
instrument is not in question; what follows is about the *statistic*.

**Results.** Random scan, 2,000 symmetric 3-step graphons: min
R = **1.0008**. Evolutionary search (pop 24 × 80 gens, seeded with
Week 2's argmin): min R = 1.0306 at k=3 (never beat its seed), 1.0744
at k=4 (worse than its own random scan, 1.0272).

**Why the 1.0008 is NOT a PEAKING FLAG — the control decides.** The
flag criterion is a *non-trivial* object within 10⁻³ of the bound.
The 1.0008 argmin is a nearly constant graphon (entries 0.65–0.89,
mean 0.74, relative std ≈ 0.11): R → 1 as W → const, so a min over
2,000 draws selects the lowest-variance draw, not an extremal shape.
Decisive control: the **proved** case C4 under the identical scan
floors at the same level (min R = 1.0014 over 400 draws) — the
statistic's floor is H-independent, so H's 1.0008 carries no
H-specific information. Meanwhile the evolutionary search — which
explores structured shapes rather than variance — found **no**
non-trivial near-extremal shape, corroborating Week 2's obstruction
map. (Week 2's 1.031 argmin, relative std ≈ 0.24, is a genuinely
spread matrix; the two minima are different kinds of object.)

**Verdict: reading method-dependent in degree, robust in substance.**
The bare number 1.031 is an artefact of sample size and draw
distribution (2,000 draws → 1.0008, trivially). The substantive
reading — *no non-trivial near-extremal shape exists at this
resolution for a chain to latch onto* — survives the swap: directed
search confirms it. **Detector fix logged for P1/P2:** the scan
statistic must carry a variance floor (exclude near-constant draws,
or report the R-vs-relative-std frontier); without it, the min-R
statistic will manufacture false flags at larger sample sizes.
Evolutionary minimisation as implemented is a *worse* R-minimiser
than random sampling here — also logged, plainly.

**Scoring:** P1 micro-probe, clean signal reading (about the path's
own detector) → q = 0.5, w = 1. No PEAKING FLAG raised; no
peak-reserve spend; the flag band was crossed by a trivial-direction
object and the non-triviality condition is documented above.

## Probe 2 — K1-P3 (M3 native): M1 randomised greedy swaps in for exact ILP

*Justification (one line):* P3's cover numbers came from one exact
method (ILP); a stochastic heuristic from a different method family
is the cheapest independent check, and any cover it finds is an
exactly verifiable certificate.

**Results.** Randomised greedy set cover (800 restarts per instance,
weighted-greedy + exact certificate verification of every cover)
matched the ILP cover number χ on **all 12** (function, n) pairs —
EQ/IP/GT/DISJ/AND/OR at n = 2 and n = 3, including the tightest
cases (IP3 and GT3 at χ = 7). No cover below χ was found anywhere;
every greedy cover was verified cell-by-cell.

**Verdict: reading robust.** Two method families (exact ILP,
stochastic greedy) agree on every instance; the Week 2 reading
(cover = rank at n ≤ 3, spike detector silent) is not an ILP
artefact. Unscored by design (a robustness check on an existing
reading is meta-evidence, not new path evidence).
