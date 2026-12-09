# EC1 batch EA-2 — Tier A prime-pattern shadows (one shared evaluator)

Script: `artifacts/datasets/ec_ea2.py` · Evaluator:
`artifacts/datasets/ec_sieve.py` · Data: `artifacts/datasets/ec-ea2.json`
Postures declared in the script header before any run.

**Evaluator calibration (before any reading):** π(10⁶) = 78,498 ✓,
π(10⁷) = 664,579 ✓, twin pairs ≤ 10⁷ = 58,980 ✓ — all match the
standard tables exactly.

**Evaluator bug caught pre-claim (calibration catch, not a formal
control):** the first Goldbach convolution used FFT size 2²⁴ < 2·10⁷+1,
so circular wrap-around aliased large-sum pair counts into the small-n
range and reported an absurd "minimum 16,358 representations". Caught
by inspection (the Goldbach comet's small-n minimum is 1), fixed to a
linear convolution at 2²⁵, and spot controls r(4)=1, r(10)=3 added as
permanent assertions. The verification below is from the fixed run.

## Readings (all FLAT — finite shadows consistent with the conjectures)

| entry | posture (declared) | result | q |
|---|---|---|---|
| NT-03 Goldbach | conservative (0.250) | every even n ≤ 10⁶ has ≥ 1 ordered prime pair (FFT convolution, exact integer counts after rounding). Literature scale 4·10¹⁸ — re-documentation. | 0.25 |
| NT-04 twin primes | logical (0.300) | 58,980 pairs ≤ 10⁷ vs Hardy–Littlewood prediction 58,755 → **ratio 1.004**. | 0.5 |
| NT-05 Legendre | conservative (0.250) | prime in (n², (n+1)²) for all n ≤ 3162, zero failures. | 0.25 |
| NT-06 Brocard | conservative (0.250) | ≥ 4 primes between p² and q² for all 444 consecutive pairs with p ≥ 3, q² ≤ 10⁷. The (2,3) pair has only {5,7} between 4 and 9 — outside Brocard's standard scope (p ≥ 3), logged as a statement-scope note, not a failure. | 0.25 |
| NT-07 Andrica | conservative (0.250) | max √p′−√p = 0.6709, attained at (7,11); < 1 throughout ≤ 10⁷. | 0.25 |
| NT-08 Oppermann | conservative (0.250) | both half-intervals prime-populated for all 2 ≤ n ≤ 3162, zero failures. | 0.25 |
| NT-09 Polignac | logical (0.300) | gap census ≤ 10⁷: max gap 154; spot first-occurrences match the known table (6@23, 8@89, 10@139, 12@199, 14@113). **Reading:** even gaps 142,144,150,156,…,200 (26 values) do NOT occur below 10⁷ even though gap 154 does — the census reproduces the known late-first-occurrence phenomenon concretely (first-occurrence is not monotone in gap size). | 0.5 |
| NT-10 Dickson | logical (0.300) | six constellation counts vs singular-series predictions: twin 1.004, cousin 0.998, sexy 0.997, triplet(0,2,6) 0.994, triplet(0,4,6) 1.009, quadruplet 1.027 — all inside the pre-registered [0.8, 1.25] band. | 0.5 |
| NT-14 Landau | logical (0.300) | n²+1 prime for 316 values of n ≤ 3162 vs HL-type prediction 269.3 → ratio 1.173, inside the band (slow convergence at this scale is expected). | 0.5 |
| NT-19 Sophie Germain | logical (0.300) | 56,032 primes p ≤ 10⁷ with 2p+1 prime vs HL prediction 58,755 → ratio 0.954. | 0.5 |

Gate ledger: 10/10 on target (conservative calls landed exactly;
logical calls realised 0.5 against declared 0.300, inside the 0.25
band). Evaluator reuse: one sieve served 10 entries (+ NT-09's census
feeds FIN-35/LV-07 in EA-3).
