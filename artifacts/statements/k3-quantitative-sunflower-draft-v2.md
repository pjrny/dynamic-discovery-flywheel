# K3-P1 — DRAFT statement v2: sunflower, quantitative remainder

**Status: DRAFT v2. NOT fidelity-checked. NOT a Lean statement.**
**ALL artefacts of K3-P1 inherit the UNREVIEWED flag** — the Week 1
statement draft is still in `reviews/fidelity/` unreviewed by any human.
This v2 was produced by the W2 G1 attempt working *on the problem* (per
the Week 2 authorisation): it sharpens the draft with exact computations
and resolves which of the four fidelity questions are load-bearing. It
does not answer them — only the named human reviewer can.

## Claim Q (unchanged in form)

There exists an absolute constant C, independent of r and k, such that
for all r ≥ 2, k ≥ 1: f(r, k) ≤ (C·r)^k, where f(r, k) is the largest
size of a k-uniform family with no r-sunflower.

## New evidence attached in Week 2 (all exact, all computed in-repo)

| (r, k) | f(r, k) | Source | Constraint on C: C ≥ f^(1/k)/r |
|---|---|---|---|
| (3, 2) | 6 exact | W1-B2 (structural + brute force) | 0.816 |
| (4, 2) | 10 exact | W2-B2 (MILP over K11 and K12, two universes agree; attained by K1,3 ⊎ (K5 minus 3 edges) on 10 vertices; consistent with the Chvátal–Hanson value for the both-odd case) | 0.791 |
| (3, 3) | ≥ 14 (max on [9] = 14 exact; max on [8] = 12) | W2-B2 (MILP) | ≥ 0.803 |
| (r, 1) | r − 1 exact, all r | trivial (any r distinct 1-sets form an r-sunflower, empty core) | **C ≥ (r−1)/r for all r, i.e. C ≥ 1** |
| (2, k) | 1 exact, all k | trivial (any 2 distinct sets form a 2-sunflower) | vacuous (C ≥ 1/2) |

## What the evidence does to the fidelity questions

1. **Is Claim Q the right remainder?** Still open — it is a literature
   question about the Nov 2026 manuscript, and no computation here can
   settle it. UNANSWERED.
2. **Quantifier range — NOW SHOWN LOAD-BEARING.** If k = 1 is in scope,
   the (r, 1) row forces **C ≥ 1**, strictly stronger than every
   computed finite case (best finite floor: 0.816). If the intended
   claim ranges over k ≥ 2 only, the constant's floor drops to ~0.82.
   The draft's silence on k = 1 changes the statement's content, not
   just its edge cases. The reviewer must rule on this.
3. **Definition check** (pairwise intersections all equal, petals
   possibly empty): the computations above use exactly this standard
   definition; the (r, 1) and (2, k) rows depend on the empty-core /
   arbitrary-core conventions, which is one more reason Q3 needs a
   human ruling rather than an assumption.
4. **Effective vs existential constant:** unaffected by the evidence;
   still open. Note the finite floors above are *necessary* conditions
   either way.

## G1 outcome

The G1 attempt's realistic product was never the sign-off (that is the
human's). It is this: the draft is now evidence-backed, and the review
queue item is sharper — the reviewer is no longer asked four abstract
questions but four questions one of which (Q2) is demonstrated to move
the constant's floor by ~20%. The obstruction to K3-P1 completing is
localised and unchanged: **the human gate itself**. Per the design rule
this scores q = 0.5 at G1 (localised obstruction), w = 5.

**Queue action:** this v2 supersedes the Week 1 draft as the item under
review in `reviews/fidelity/`; the original queue file stands until a
human signs.
