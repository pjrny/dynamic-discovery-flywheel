# Quick Sweep Phase 2 — SIEVE cluster artefact

## Protocol (pre-registered, as assigned)
- Scope: all 78 pool/clusters.jsonl entries with family=="SIEVE". Exclusions: incumbents K1–K5/R1–R5 (none present in this cluster); entries already in pool/results.jsonl stand as PRIOR (29 entries) and are not re-scored.
- Evaluator: artifacts/datasets/ec_sieve.py reused for entries 313, 314 and as NT-32 cross-check (18 cluster entries map to it; the other 15 of those were PRIOR). All remaining entries: one shared pure-stdlib evaluator, artifacts/datasets/qs_sieve.py. Second looks: artifacts/datasets/qs_sieve_second.py.
- Controls first (below); scoring only after exact agreement. G0 budget identical per entry: the entry's sweep_mode at small scale, ranges ~1e6 (or the entry's stated small range), first instances only, witness-first.
- Scoring (EC1 format, pool/qs-results/qs-sieve.jsonl): q=0.5 full G0 ran clean; q=0.25 partial/scoped (S-cap truncation or inconclusive by construction); q=0 stated sweep not honestly executable at S cost. prior_mean from pool/beliefs.toml where present, else the (tier,difficulty) prior in harness/pool_updater.py PRIORS.
- EBBI second looks: after pass 1, deeper range (~1e7) or second independent method for entries whose first-pass statistic sat closest to a decision boundary, pruned by Beta-quantile non-overlap at gamma=2.5% on running Beta posteriors, plus >=2 uniformly-random entries (seed 20261209). 7 of 49 newly scored entries received second looks (~14%, under the ~20% cap).
- Cost: $0 external, S-class only; runs logged in pool/qs-results/qs-sieve-cost.csv. No G3/proof work, no Lean, no M6, no Left to Solve.

## Controls (all exact, before any scoring)
qs_sieve.py: pi(1e6) = 78498 (want 78498); twin-prime pairs (p,p+2), p+2<=1e5 = 1224 (want 1224); maximal prime gap below 1e6 = 114 (want 114, at prime 492113).
ec_sieve.py (its own controls): pi(1e6) = 78498, pi(1e7) = 664579, twin pairs <=1e7 = 58980 — all exact.
Internal spot controls inside qs_sieve.py also passed: tau(1..3) = 1, -24, 252 (NT-43); Wilson search recovers exactly the known {5, 13, 563} in range (317); Nagell–Ljunggren recovers exactly the known solutions (3,5,11^2), (7,4,20^2), (18,3,7^3) (NT-64); Goormaghtigh recovers exactly the two known collisions 31 and 8191 (NT-27, after the length-cap fix below); palindromic primes <1e5 = 113 (321); unitary perfect numbers <=2e5 = {6, 60, 90, 87360} (325).

## Summary
- Cluster entries: 78. PRIOR (EC1, untouched): 29. Newly scored at G0: 49.
- q distribution (new): 0.5 x 28, 0.25 x 20, 0 x 1.
- Verdicts (pool/qs-results/qs-sieve-verdicts.jsonl): CONTINUE 5, PARK 43, KILL 1, PRIOR 29.
- All readings FLAT except entry 328 (see Correction). No PEAKING signal: no bound violation or counterexample candidate against any correctly-stated conjecture.

## Non-FLAT reading (in full)
Entry 328 (Redmond–Sun): reading STATEMENT-MISMATCH — see Correction below. Every other newly scored entry: FLAT.

## Correction
Entry 328's pool paraphrase ("no powerful numbers strictly between consecutive powers", with a "stated finite exception list") is not the Redmond–Sun conjecture. The G0 enumeration exactly as described (perfect powers and powerful numbers to 1e8, qs_sieve.py) finds 6947 triples (lower power, upper power, powerful witness) — e.g. (64, 81, 72), (100, 121, 108), (196, 216, 200) — so the paraphrase is trivially false and has no finite exception list. The actual Redmond–Sun conjecture (Redmond & Sun, 2006) is about primes: an interval [x^m, y^n] between consecutive perfect powers contains a prime, with finitely many exceptional intervals. That statement was not what the entry described and was not swept. Scored q=0.25 (enumeration ran; check inconclusive by statement mismatch), verdict PARK pending re-intake with the correct statement. This is a pool statement-fidelity issue, not a counterexample to Redmond–Sun.
Secondary fix during the run: NT-27's first pass capped repunit length at 12 and missed the known 8191 = (2,13) = (90,3) collision; cap raised to 20 and the script rerun — both known collisions then recovered exactly. ERD-17/NT-32's raw max of gap/log^2(p) over all p<1e6 (2.0814) is a small-prime artifact (p=2); the decision-relevant statistic (p>=1000) is in the second-look table.

## EBBI second looks (7)
| entry | second look | result |
|---|---|---|
| ERD-17 | sieve to 1e7, max gap/log^2(p) for p>=1000 | 0.7026 at p=2010733 (gap 148); FLAT |
| NT-32 | same run (Cramer ratio, p>=1000) | 0.7026 < 1; FLAT |
| 350 | Cunningham first-kind chains, starts <=1e7 | no length-7 chain; smallest length-6 start 89; FLAT |
| 317 | Wilson primes extended to p<=2e4 | still {5, 13, 563}; FLAT |
| 389 | Recaman extended to 2e7 terms | smallest unseen positive still 1355; FLAT |
| 316 (random) | independent Pollard-rho factorisation | all 14 first-pass terms verified; next term's smallest prime factor recovered: 52662739 (matches the known 15th Euclid–Mullin term); FLAT |
| 323 (random) | independent method: sigma via factorisation on odd squares <=1e7 (published candidate form) | no quasiperfect odd square; FLAT |

## Per-entry G0 statistics (newly scored; FLAT q=0.5 entries in compact form)
| entry | q | headline statistic from the run |
|---|---|---|
| ERD-17 | 0.5 | max gap <1e6 = 114; ratio stat in second-look table |
| NT-18 | 0.5 | amicable pairs with both members <=1e5: 13 |
| NT-25 | 0.5 | Beal: no coprime counterexample, bases <=200, exponents 3..8 |
| NT-27 | 0.5 | repunit collisions: exactly 31 and 8191 (known) |
| NT-32 | 0.5 | Cramer ratio (p>=1000, 1e7): 0.7026 < 1 |
| NT-35 | 0.25 | F0..F4 prime; factors 641 (F5), 274177 (F6) found; n>=7 Pepin/factor search not S-executable |
| NT-43 | 0.5 | tau(n) != 0 for all n<=2000; tau controls 1, -24, 252 |
| NT-44 | 0.5 | min |x^3-y^2|/sqrt(x) for y<=3e4: 0.7071 (small case x=2,y=3) |
| NT-45 | 0.5 | Jesmanowicz: no extra solutions, m,n<=50, exponents <=6 |
| NT-58 | 0.25 | greedy admissible diameters k<=12: H(12)<=42; EH level itself not computable at S |
| NT-60 | 0.25 | point search only (y^2=x^3-2: point (3,5); y^2=x^3-x: torsion only); rank>=30 records not S-executable |
| NT-64 | 0.5 | Nagell–Ljunggren x<=1e4: exactly the 3 known solutions |
| FIN-34 | 0 | family entry, no conjecture selected — KILL |
| AN-20 | 0.25 | Mobius correlation averages <=1e6: shift1 0.00041, shift2 -0.00038 |
| ERD-32 | 0.25 | greedy distinct-odd-moduli cover over Z/135135 not found (28798 residues uncovered); inconclusive by construction |
| EX-01 | 0.5 | Euler bricks with edges <=2000: 23 (smallest 44,117,240); perfect cuboids: 0 |
| 301 | 0.5 | Artin a=2 density, primes <=1e5: 0.375665 vs constant 0.373956 |
| 302 | 0.5 | Zaremba: every q<=1000 has a numerator with CF quotients <=5 |
| 303 | 0.25 | Littlewood, pair (sqrt2,sqrt3) only: min q||qa|| ||qb|| = 0.00466 at q=10864 |
| 304 | 0.5 | Markov triples with max <=1e6: 40; every Markov number is the max of exactly one triple |
| 310 | 0.25 | cubert(2) CF: 500 terms, max partial quotient 534 |
| 311 | 0.25 | pi CF: 300 terms, max partial quotient 292 |
| 313 | 0.5 | Firoozbakht: 0 violations over 78497 prime steps <=1e6 (long-double screen, min relative margin 6.23e-06) |
| 314 | 0.5 | pi(x+y)<=pi(x)+pi(y): 0 violations on the 1000-step grid to 1e6 (min margin 33) |
| 315 | 0.25 | Mills chain (MR-probable): 2, 11, 1361, 2521008887, 16022236204009818131831320183; A~2.229495 |
| 316 | 0.5 | Euclid–Mullin: 14 terms by trial division (match known prefix), 15th recovered by rho second look |
| 317 | 0.5 | Wilson primes <=5000: {5, 13, 563} (second look to 2e4: unchanged) |
| 318 | 0.5 | Wolstenholme primes <=2000: none (known examples 16843, 2124679 out of range) |
| 319 | 0.5 | Wagstaff prime exponents <=200: [3, 5, 7, 11, 13, 17, 19, 23, 31, 43, 61, 79, 101, 127, 167, 191, 199] |
| 321 | 0.5 | palindromic primes <1e5 = 113, <1e6 = 113 |
| 322 | 0.5 | primorial p<=53: p#+1 prime for p in [2, 3, 5, 7, 11, 31]; p#-1 prime for p in [3, 5, 11, 13, 41] (MR-probable at the top end) |
| 323 | 0.25 | no quasiperfect n<=1e6 (sigma sweep); odd-square second look <=1e7 also clean |
| 324 | 0.5 | odd weird numbers <=2e5: none |
| 325 | 0.25 | unitary perfect <=2e5: {6, 60, 90, 87360} (5th known ~1.5e23 out of range) |
| 326 | 0.25 | Erdos–Moser: no solutions m<=500, k=2..20 (published lower bound on m is far larger) |
| 327 | 0.5 | Brocard problem: n!+1 square only for n in [4, 5, 7], n<=60 |
| 328 | 0.25 | STATEMENT-MISMATCH — see Correction |
| 329 | 0.5 | fraction of even p(n), n<=5000: 0.4918 |
| 330 | 0.25 | Waring shadow: max min-# of 5th powers for n<=20000 is 37 at n=223 (the known g(5)=37 witness); G(5) itself not decided |
| 331 | 0.5 | every even n<=1e6 is a sum of 2 primes; max primes needed <=1e6: 3 |
| 337 | 0.5 | Linnik shadow, q<=300: max log p/log q = 1.8295 (small-modulus case q=5); 27397 classes covered |
| 347 | 0.5 | least nonresidue, primes <=1e5: max n(p) = 31 |
| 348 | 0.25 | Paley shadow, prime moduli <=61: max |S(chi)|/(sqrt(q) loglog q) ranges 0.77–1.33 by q; small moduli only |
| 350 | 0.5 | Cunningham first-kind: smallest length-6 start <=1e6 is 89; second look to 1e7 finds no length-7 |
| 378 | 0.25 | Kolakoski 2e6 terms: density of 1s 0.49998, discrepancy -96 |
| 379 | 0.25 | Gijswijt 1000 terms (naive evaluator): first occurrences 1@1, 2@3, 3@9, 4@220; running mean 1.885 |
| 389 | 0.25 | Recaman 5e6 terms: smallest unseen 1355 (2e7-term second look: unchanged) |
| 390 | 0.25 | Ulam numbers <=1e5: 7584, density 0.07584 |
| 391 | 0.25 | Stanley S(0,n), n=2..20: 1264–1500 terms each to value cap 2e5; no eventual period <=64 detected in difference tails |

## Files
- pool/qs-results/qs-sieve.jsonl (49 scored lines), pool/qs-results/qs-sieve-verdicts.jsonl (78 lines), pool/qs-results/qs-sieve-cost.csv (6 run rows).
- Scripts: artifacts/datasets/qs_sieve.py, artifacts/datasets/qs_sieve_second.py; ec_sieve.py reused unmodified.
