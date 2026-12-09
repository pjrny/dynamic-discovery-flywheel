# K3-P1 — DRAFT statement: sunflower, quantitative remainder

**Status: DRAFT. NOT fidelity-checked. NOT a Lean statement.**
Produced by B3 (2026-12-08) as the input to the human statement-fidelity
gate. The gate is the deliverable of K3-P1; this draft is only its input.

## Informal statement (draft)

Let f(r, k) denote the largest cardinality of a k-uniform family of finite
sets containing no r-sunflower (r distinct sets whose pairwise
intersections are all equal to a common core).

**Claim Q (quantitative remainder, draft form).** There exists an absolute
constant C, independent of both r and k, such that for all r >= 2 and
k >= 1: f(r, k) <= (C * r)^k.

## Context the reviewer needs

- Erdos-Rado (1960): f(r, k) <= (r-1)^k * k! — base grows with k.
- Alweiss-Lovett-Wu-Zhang (2019) and Rao (2019): f(r, k) <= (O(log k) *
  r)^k up to lower-order factors — a log k factor remains in the base.
- Nov 2026 tensor-price work (Phase 1 report): the qualitative sunflower
  claim is reported resolved and kernel-replayed (Erdos #20). What remains
  open — the target of this problem slot — is the quantitative form: the
  correct base, and in particular whether the log k factor is necessary.
- Small case from our own harness (B2): f(3, 2) = 6 exactly. Claim Q at
  (r, k) = (3, 2) requires (3C)^2 >= 6, i.e. C >= 0.82 — consistent.

## Fidelity questions for the human reviewer (the actual gate)

1. Is Claim Q the right quantitative remainder? Specifically: does the
   Nov 2026 manuscript claim a base of shape (C r)^k, (C r log k)^k, or
   something else — and which part of it is actually unproved?
2. Quantifier range: is k = 1 in scope (f(r, 1) = r - 1 exactly)?
   Is r = 2 in scope (f(2, k) = 1, since any two distinct sets form a
   2-sunflower)?
3. Definition check: "pairwise intersections all equal" is the standard
   sunflower definition — confirm no variant (e.g. distinct petals
   non-empty) is intended by the source.
4. Is the constant required to be effective/computable, or is pure
   existence the claim?

**No K3 path may pass G1 until a named human answers these in a signed
review file in reviews/fidelity/.**
