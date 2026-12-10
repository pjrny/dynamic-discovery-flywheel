# NB-2 — d_H-style dual-evaluator disagreement detector (first precision reading)

Executed 2026-12-09, riding the NB-1 tranche (queue-ec1 positions
43–57). Script: `harness/nb2_disagreement.py` (full run; every number
below is from that run's `state/nb-fragments/nb2-summary.json`). All S
class, $0 external spend. No G3, no Lean beyond lookups, no M6, no
Left to Solve, K3 fidelity queue untouched. No git commit by this
batch (parent merges).

## Deliverable (headline)

- **Detector precision on controls: 1.0000** (14/14 known-answer
  control cases pass; false-disagreement rate 0/14 = 0.0000).
- **Live precision: 1.0** (13 evaluations, 0 disagreements in the
  final full run; live false-flag rate 0/13).
- **AUROC: undefined** — single-class outcomes (every computation
  proved correct; no incorrect outcome exists to rank). Same
  precedent as meta-metric spec §1 (variance 0 → skill undefined).
- The detector DID fire during development (see §"First-run catches"):
  its first full run flagged 2 live disagreements, both traced to
  secondary-side bugs and resolved by exact escalation. That is the
  detector working as designed — the same pattern as the Quick
  Sweep's control catches (SIM Wald-ASN, SDP umbrella, ENUM-A
  fidelity fixes).

## Controls (ran first; live scoring proceeded only after 14/14 passed)

Each control = primary evaluator + independent second implementation
+ known answer; all three must agree.

| # | control | primary | secondary | known |
|---|---|---|---|---|
| C-S1 | unitary perfect <=2e5 | spf sigma* | trial-division factorisation sigma* | {6,60,90,87360} |
| C-S2 | Wilson primes <=5000 | factorial mod p^2 (loop) | math.factorial mod p^2 | {5,13,563} |
| C-S3 | pi(1e6) | bytearray sieve | odd-only sieve | 78498 |
| C-O1 | ex(5,K4^(3)) | bitmask exhaustive | ILP | 7 |
| C-O2 | 487 grid 5x5 max | ILP | DFS 5-set search (no 5-set) + 4-witness | 4 |
| C-O3 | 487 grid 6x6 max | ILP | DFS 5-set search (no 5-set) + 4-witness | 4 |
| C-E1 | distinct subset sums n<=5 | QS DFS exists() | brute-force subset enumeration | 1,2,4,7,13 (Conway–Guy) |
| C-A1 | (I,F6) max overlap | exact Q(zeta_6): \|overlap\|^2 = 1/6 | numpy float | 1/6 |
| C-G1 | ES(4) witness, no convex quad | monotone-chain hull | Jarvis-march hull | False (no convex quad) |
| C-N1 | Lehmer <=1e6 | numpy phi sieve | pure-Python linear sieve phi | [] (none) |
| C-X1 | Euler bricks <=2000 | partner method | QS direct O(n^2) method | (23, 0) |
| C-L1 | Linnik q<=300 | full sieve primes | segmented-sieve primes | max 1.8295 at q=5,a=4,p=19; 27,397 classes |
| C-W1 | Waring n<=20000 | n-outer DP | coin-outer DP | max 37 at n=223 |
| C-M1 | Erdos-Moser m<=500, k=2..20 | incremental sums | direct accumulate | None |

Result: **14/14 PASS. Precision 1.0000, false-flag rate 0.0000.**
One control failed on the first run of the script (C-A1): the exact
function returned |zeta^(ij)|^2 = 1 instead of |overlap|^2 = 1/6 —
the 1/6 factor from the (1/sqrt(6)) normalisation was missing in the
control wrapper (NB-1's own exact check, which asserts the norm is 1,
was correct). Fixed in the script; the control then passed. Controls
did their job before any live number was trusted.

## Live verifications (13 entries)

For the 10 NB-1 second-look entries the primary values come from
`state/nb-fragments/nb1-summary.json` and the secondary is recomputed
here by independent code. For 330 / 348 / 358 (no NB-1 second look)
the QS G0 computation is re-run with a second implementation at QS
scale — a verification of the standing reading, NOT a re-score.

| entry | primary | secondary | agree |
|---|---|---|---|
| 487 | ILP 7x7 max=4, witness (3,2),(3,6),(6,2),(6,6) | DFS 5-set exists=False (524 nodes); witness exactly valid | yes |
| ERD-10 | SA witness (8,4),(0,1),(2,6),(1,10),(9,0),(2,5),(10,10),(8,2) | Jarvis-hull check: no convex pentagon, general position | yes |
| EX-01 | partner-method (69 bricks, 0 perfect) at <=5000 | Euclid-formula triples (69, 0); third-method QS-direct (69, 0) | yes |
| NT-42 | numpy phi sieve, none <=1e7 | pure-Python linear-sieve phi, none | yes |
| NT-60 | integer-test point search den<=120, counts (2,3,5) | Fraction-based search, same point sets as rational values | yes |
| QI-04 | exact Q(zeta_6) unbiased + annealing best 0.4931 | numpy overlap 0.408248290464 (target 0.408248290464); EC1 annealing best 0.4871; both above threshold | yes |
| 325 | spf-sieve sigma* [6,60,90,87360] <=1e6 | linear-sieve spf, same set | yes |
| 326 | incremental sums, None | direct accumulate, None | yes |
| 337 | sieve method max 1.8295 (q=5,a=4,p=19), 304,191 classes | segmented sieve, same max + class count; argmax triple trial-checked | yes |
| 353 | bitmask ex(6)=14 | ILP ex(6)=14 | yes |
| 330 | n-outer DP (37, 223) | coin-outer DP (37, 223); QS anchor (37, 223) | yes |
| 348 | smallest-primitive-root character table | largest-primitive-root table, identical to 3 decimals; values in QS range [0.77,1.33] (max 1.329, min 0.773) | yes |
| 358 | QS DFS table n<=5 | brute-force enumeration, identical table | yes |

Result: **13 evaluations, 0 disagreements, 0 escalations. Live
precision 1.0.** Every NB-1 second-look number and every re-verified
QS G0 number in this tranche is confirmed by an independent
implementation. All readings FLAT; no non-FLAT reading, no PEAKING.

## Not applicable (coverage gap, not a failure)

- **495** (Heesch number) and **335** (Selberg eigenvalue): QS q = 0,
  no S-cost evaluator exists, so the detector has nothing to compare.
  The detector is silent on exactly the entries whose sweeps are not
  executable — a coverage gap to record, not a precision demerit.

## First-run catches (the detector earning its keep)

The script's first full run flagged **2 live disagreements** before
any of its numbers were trusted:

1. **EX-01 (69 vs 32).** The secondary Euclid-formula triple
   generator had its parity condition inverted (it generated n_ with
   the SAME parity as m, so it missed the primitive triples and
   undercounted: 32 bricks vs the primary's 69). The primary was
   right (already anchored by the <=2000 control at 23). Fixed in the
   script; the QS direct method was added as an unconditional
   third-method arbitration at <=5000 and gives (69, 0) — three-way
   agreement in the final run.
2. **NT-60 (counts agreed, comparison failed).** Two artefacts, not
   one computation: NB-1's `raw` serialisation stringified the tuple
   `counts` ("(2, 3, 5)"), so the length check indexed into a string;
   and the first comparison matched fraction strings
   ("383000/1000000" vs "383/1000") instead of rational values. Both
   fixed (tuple added to NB-1's serialisation allow-list; NB-2
   compares Fraction values); NB-1 re-ran identically, NB-2's final
   run agrees on all three curves' point sets.

Both flags were false flags on escalation (0 true computation errors
in 2 flags). The detector's first-pass live disagreement rate was
2/13; after the secondary-side fixes the final full run is 0/13.
The honest headline is the final run's 1.0 with this history
attached — the detector caught real implementation bugs, which is
its job (cf. QS control catches).

## AUROC-style summary vs outcomes

Detector score = disagreement (1) vs agreement (0); outcome =
computation incorrect (1) vs correct (0). Outcomes are single-class
(all 13 computations correct after escalation; 0 incorrect), so
AUROC is undefined — there is no incorrect outcome to rank against.
Reported instead: control precision 1.0000 (14/14), live precision
1.0 (13/13), first-pass flag rate 2/13 with 0/2 true errors. The
detector's discriminating power on this tranche is therefore
unmeasured in AUROC terms (nothing incorrect to catch); its value
shown here is as a bug-catcher on the second implementations, not as
a classifier of wrong computations.

## Governance V2 notes

- Detector precision is the meta-metric §2 veto metric: it held at
  1.0000 on controls and 1.0 live, so no veto fires on any
  yield/reuse reading from NB-1.
- Information-set fairness: the two first-run flags are charged to
  the second implementations (their own artefacts), not to the
  primary computations or to the QS readings they verified.
- No verdict changes result from NB-2 (verification only; the QS
  verdicts stand, now dual-confirmed where an evaluator exists).

## Cost

14 NB-2 ledger rows (`state/nb-fragments/nb2-cost.csv`): 1 controls
row + 13 verification rows, all class S, $0 external.

## Files

- Script: `harness/nb2_disagreement.py`
- Results: `state/nb-fragments/nb2-results.jsonl` (13 rows, gate NB2,
  batch NB-2, agree/escalated/detail fields)
- Cost: `state/nb-fragments/nb2-cost.csv` (14 rows)
- Summary: `state/nb-fragments/nb2-summary.json` (controls table,
  live table, AUROC note)
- `state/results.jsonl`, `state/cost-ledger.csv`,
  `state/signals.jsonl`, `state/beliefs.toml`,
  `state/gate-ledger.csv` NOT edited (fragments only, for the parent
  to merge).
