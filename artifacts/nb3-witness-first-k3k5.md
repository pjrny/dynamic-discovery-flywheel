# NB-3 — Witness-first incumbents: K3 f(3,3) on [10] + K5 rank-22 probes

**Batch:** NB-3 (design: `docs/nb-batch-design.md`). **Date:** 2026-12-09.
**Scripts (committed, all numbers below trace to full runs of these):**
`harness/nb3_k3_witness_first.py` → `artifacts/datasets/nb3-k3.json`;
`harness/nb3_k5_rank22.py` → `artifacts/datasets/nb3-k5.json`.
**Cost:** S class, $0 external spend. **Hard stops honoured:** computation
only; the K3 human fidelity queue (`reviews/fidelity/`) untouched; no G3,
no Lean beyond lookups, no M6, no Left to Solve interaction.

## Headline

- **K3 — NON-FLAT (bound improved, exact value still open).** The
  witness-first re-run found a verified **16-triple 3-sunflower-free
  family on [10]** (heuristic leg, 1.3 s), so **f(3,3) on [10] ≥ 16** —
  up from the W2-B2 lower bound of 14. The exact value is still
  unresolved: both targeted feasibility MILPs (m = 17, 18) and the full
  max-MILP at W2's 25-minute cap timed out, exactly as in W2-B2.
- **K5 — FLAT.** All witness gates passed; 55 ALS rank-22 probes found
  nothing (best rel err 0.0609, random restarts). No exact-verification
  trigger fired. Rank 22 over ℚ remains open (19 ≤ R ≤ 23).

## K3 — f(3,3) on [10], witness-first

Prior state (W2-B2): f(3,3) = 12 on [8], 14 on [9], exact by MILP
(HiGHS via scipy); [10] unresolved at a 25-minute solver cap. The
witness-first order ran cheap disqualifying witnesses before any
expensive escalation; the full MILP ran last, with W2's cap and
formulation, as the timing-comparison leg.

### Timing table vs W2-B2

| Leg | This run (NB-3) | W2-B2 (prior run) |
|---|---|---|
| Leg 0 control, [8] max-MILP | **12, exact, verified, 19.3 s** | 12, exact (time not recorded) |
| Leg 0 control, [9] max-MILP | **14, exact, verified, 229.1 s** | 14, exact (time not recorded) |
| Leg 0, W2 [9] 14-family re-check | sunflower-free ✓, maximal on [9] ✓ | (family as published) |
| Leg 1 heuristic lower-bound witness, [10] | **16-family, verified, 1.3 s** | not run (no heuristic leg on [10]) |
| Leg 2 LP-relaxation upper-bound witness, [10] | 80.0, 0.1 s — **vacuous** (see below) | not run |
| Leg 3 feasibility m = 17, [10] | timeout, status 1, 300.0 s | not run |
| Leg 3 feasibility m = 18, [10] | timeout, status 1, 331.8 s | not run |
| Leg 4 full max-MILP, [10], 1500 s cap | **timeout, status 1, 1500.0 s, no value** | timeout at 25-min cap, no value |
| **Total wall** | **2383.2 s (~39.7 min)** | — |

### The 16-family (lower-bound witness)

Found by the Leg-1 greedy + swap local search (200 trials, seed
20261209); verified sunflower-free by the script's independent checker
and re-verified with a fresh implementation (see cross-check below):

```
{0,4,9} {0,2,4} {0,2,6} {3,5,6} {3,4,6} {4,5,6} {0,6,9} {1,5,8}
{5,7,8} {1,3,8} {3,7,8} {2,4,9} {1,3,7} {1,5,7} {3,4,5} {2,6,9}
```

It is **maximal on [10]** (no triple of [10] can be added staying
sunflower-free). Note the greedy extension of the W2 [9]-optimal family
added nothing — the 16 was found by the randomised search, not by
extending the [9] optimum. The growth [8] → [9] → [10] now reads
12 → 14 → ≥16: it has **not flattened**.

### What did not resolve, and why

- **LP relaxation (Leg 2) is a failed witness, honestly recorded:**
  the LP optimum is 80.0, floor 80 — vacuous against a lower bound of
  16. The conflict constraints (≤ 2 per sunflower triple) barely bind
  the LP. The LP leg cost 0.1 s and bought nothing; a usable
  upper-bound witness for this formulation needs a stronger relaxation
  (e.g. clique/odd-cycle cuts), which is future work, not this batch.
- **Feasibility MILPs (Leg 3):** m = 17 and m = 18 both timed out at
  their 300 s caps with no incumbent and no infeasibility proof. The
  targeted-feasibility escalation did not beat the full MILP's
  difficulty at these caps.
- **Full MILP (Leg 4):** timed out at 1500.0 s (status 1), no value,
  no dual bound reported — a second data point matching W2-B2's capped
  run. The [10] exact value remains open; the standing record is now
  **16 ≤ f(3,3) on [10] ≤ ?** (no non-vacuous upper bound).

### Cross-check (independent implementation, /tmp, not the batch script)

A from-scratch re-implementation (different sunflower test, different
seeds) independently found a **different** 16-family on [10], also
verified sunflower-free and maximal:

```
{0,1,5} {0,1,8} {0,2,5} {0,2,8} {1,2,3} {1,2,9} {1,3,9} {1,5,8}
{2,3,9} {2,5,8} {3,4,6} {3,4,7} {3,6,7} {4,6,9} {4,7,9} {6,7,9}
```

Two distinct maximal 16-families corroborate the lower bound; neither
is claimed maximal-in-size (maximal ≠ maximum — 17 remains open).

### Reading and scoring

**NON-FLAT — bound improved (14 → 16), exact value still open.**
Labelling correction, logged here: the script's `reading` field in
`nb3-k3.json` says FLAT under its pre-registered narrow definition
(exact resolution only). A moved lower bound is movement, so the batch
reading is NON-FLAT; the script's reading logic has been corrected
for future runs (labelling only — no number changed, the JSON stands
as the verbatim run output). No PEAKING trigger applies: this is exact
integer computation, there is no 1e-3-continuous signal, and the
freeze rule was not engaged. Scored event: K3-P2 G0, q = 0.5, w = 2
(verified construction landed, bound moved; exact value still open).

## K5 — rank-22 probes, gated behind flattening/border witnesses

Prior state (EC1): Laderman rank-23 seed verified exact; rank-22 ALS
micro-probes best random x16 = 0.071, best drop-one x23 = 0.192; rank
22 over ℚ open (19 ≤ R ≤ 23); F₂ rank proved exactly 23 (Tomar,
arXiv:2610.11823, Lean-checked), closing rank 22 for
integer-coefficient schemes.

### Gates (all passed, in order, before any ALS time)

| Gate | Result | Time |
|---|---|---|
| Gate 0 — Laderman control, exact integer reconstruction | err **0**, 23 terms, 153 nonzeros ✓ | < 0.1 s |
| Gate 1 — flattening witness, exact sympy rational ranks | mode ranks **[9, 9, 9]**, bound **9**; disqualifies rank 22: **No** (blind to ≥ 10, per K5-P4) | 0.1 s |
| Gate 2 — F₂ / integer-coefficient disqualifier | seed mod 2 reconstructs over GF(2) ✓ → computed F₂ rank ≤ 23; with the cited F₂ = 23 theorem, integer-coefficient rank-22 is pre-disqualified — **no integer/ternary-restricted probe run**; all probes continuous/rational | 0.1 s |
| Gate 3 — ALS calibrations (EC1 gates) | W rank 3: **6.41e-17**; ⟨2,2,2⟩ rank 7 best-of-3: **4.60e-15**; polish from exact seed: **4.69e-15** ✓ | 0.5 s |

### Probes (600 iters each; EC1 used 300)

| Probe | Runs | Best rel err | Median | EC1 comparison |
|---|---|---|---|---|
| P1 merge-two-terms (NEW shape: 24 sampled Laderman pairs merged into one rank-1 term) | 24 | **0.1925** | 0.1925 | new class; does not beat drop-one |
| P2 drop-one, rational noise 0.05 (EC1: noise 0.01) | 23 | **0.1925** | 0.1925 | EC1 best 0.192 — deeper iters / more noise did not move it |
| P3 random restarts, fresh seed 223 | 8 | **0.0609** | 0.1938 | EC1 best 0.071 (16×300) — small improvement, still far from 0 |

**Best overall: 0.0609** (P3 random). No probe below the 1e-3
exact-verification trigger; no exact verification run; no PEAKING
event. Total K5 wall: **29.5 s**.

### Reading

**FLAT.** Two observations worth recording for the next probe design:
(1) the Laderman-derived seeds (P1 + P2, 47 runs) converge to a common
residual floor ≈ 0.1925 — only 2 distinct values across P1's 24 runs
and 3 across P2's 23 — i.e. the missing-term residual, not an optimiser
artefact (the polish calibration proves ALS moves freely from the
exact point). Merging two terms buys nothing over dropping one; the
truncation-shaped seed family is exhausted as a probe class. (2) The
random-restart best improved 0.071 → 0.061 with 600 iters, but the
median (0.194) sits at the same floor — random ALS is sampling the
same basin. The next rank-22 probe needs a genuinely different seed
shape (e.g. a transcribed non-Laderman rank-23 scheme, or a
rational-coefficient perturbation that breaks the ternary structure),
not more iterations of these two classes. Scored event: K5-P1 G1,
q = 0.5, w = 1 (clean negative, EC1 probe-grade scoring).

## Corrections

1. **Script reading-label correction (K3):** `harness/nb3_k3_witness_first.py`
   labelled a bound-only improvement FLAT; corrected post-run to
   NON-FLAT-BOUND-IMPROVED for LB > 14. `nb3-k3.json` stands as the
   verbatim run output (reading FLAT under the old narrow definition);
   the batch reading used in the ledger is NON-FLAT. No number changed.
2. **LP relaxation recorded as a failed witness (K3):** optimum 80.0 is
   vacuous; do not cite it as an upper bound. The standing upper bound
   on f(3,3) on [10] is open.
3. No correction to any prior batch's numbers. W2-B2's [8] = 12 /
   [9] = 14 reproduced exactly (controls passed).

## Blockers / open items

- f(3,3) on [10] exact value still open (16 ≤ f ≤ ?). The MILP
  formulation as-is does not finish in 25 min; resolving it needs a
  stronger method (cuts, symmetry breaking, or a custom
  branch-and-bound) — a future batch's decision, not this one's.
- K5 rank-22 probe classes P1/P2 are exhausted at the 0.1925 floor;
  next probes need a new seed shape (see above).
- Nothing here touches the K3 human fidelity queue; it stays with
  the operator.
