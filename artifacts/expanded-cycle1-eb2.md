# EC1 batch EB-2 — Tier B prime/search family (10 entries)

Script: `artifacts/datasets/ec_eb2.py` · Data: `artifacts/datasets/ec-eb2.json`
Postures declared in the script header before any run.

| entry | posture (declared) | result | q |
|---|---|---|---|
| NT-20 Wieferich | machiavellian (0.350) | all 78,498 primes ≤ 10⁶ tested for 2^(p−1) ≡ 1 (mod p²): found exactly **{1093, 3511}** — the control set, reproduced exactly. | 0.5 |
| NT-21 Wall–Sun–Sun | machiavellian (0.350) | Fibonacci entry-point test (fast doubling mod p²) for all primes ≤ 2·10⁵: **none** — consistent with the empty literature record (searched to ~10¹⁴). | 0.5 |
| NT-15 Mersenne | logical (0.200) | Lucas–Lehmer for all prime exponents ≤ 127 reproduces the classical list {2,3,5,7,13,17,19,31,61,89,107,127} exactly. Re-verification grade. | 0.25 |
| NT-40 aliquot | machiavellian (0.350) | census of all sequences from n ≤ 1000 (cap 10¹⁵ / 300 steps): 960 terminate at 1, 19 reach a perfect number, 3 reach a cycle, **17 open at cap** — the smallest five open are exactly the famous Lehmer five **276, 306, 396, 552, 564**. | 0.5 |
| NT-42 Lehmer totient | machiavellian (0.400) | no composite n ≤ 10⁶ with φ(n) \| n−1 (φ by sieve). None are known at any range. | 0.5 |
| NT-65 untouchable | machiavellian (0.400) | **Definition bug caught by the control:** untouchability is defined by the *aliquot* sum s(m) = σ(m) − m, not σ(m); the σ version flagged nearly every odd n (σ(m) is odd only for squares/twice-squares). Fixed: aliquot image of m ≤ 10⁶ gives 257 untouchables ≤ 2000, and the odd ones in the shadow are exactly **{5}** — the conjecture's shadow holds (spot controls 2, 52, 88 untouchable ✓). | 0.5 |
| NT-17 odd perfect | conservative (0.100) | no odd perfect ≤ 10⁵ (σ sieve); evaluator control = the even perfects {6, 28, 496, 8128} reproduced. Range shadow only (literature bound 10¹⁵⁰⁰). | 0.25 |
| NT-66 Giuga | machiavellian (0.400) | SPF-structured search ≤ 10⁵ finds exactly **{30, 858, 1722, 66198}** — the known list, control match. | 0.5 |
| NT-33 Sierpiński | machiavellian (0.400) | the covering set {3,5,7,13,19,37,73} for k = 78557 **verified in-harness**: every residue mod 36 (lcm of the orders of 2) is covered, i.e. 78557·2ⁿ + 1 always has a factor from the set. The proof ingredient, checked exactly. | 0.5 |
| NT-34 Riesel | machiavellian (0.400) | the recalled covering set {3,5,7,13,37,73} for k = 509203 covers only 33/36 residues — residues ≡ 3 (mod 12) escape. **Completed in-harness**: primes 241 (ord 24; spot check 509203·2³ − 1 = 241 × 16903 exactly) and 17 (ord 8) close the gaps; the completed set {3,5,7,13,17,37,73,241} verified over the full lifted period 72: **72/72 covered**. The recalled set was a memory error; the verification is the proof, and the search only proposed candidates. | 0.5 |

Gate ledger: 10/10 on target — the machiavellian posture, chosen by
true deliverable expectation after the EB-1 calibration note, tracks
realised q far better than logical-at-prior did on Tier B.
